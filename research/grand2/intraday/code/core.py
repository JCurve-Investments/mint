"""Month loader with one month of context, guards, betas, signals. Rows = 5m bars, columns = contracts in the universe of the month."""
import warnings;warnings.filterwarnings("ignore")
import json,os,subprocess,numpy as np,pandas as pd,pyarrow.parquet as pq
D='/home/user/w/data/r2/intraday/';OUT='/home/user/w/r/research/grand2/intraday/out/';RUN='/home/user/w/run/r2/intraday/'
U=json.load(open(D+'universe.json'))
MARK='/home/user/w/r/research/grand2/intraday/'
def guard(m):
    if m>='2025-07': raise SystemExit('closed for good')
    if m>='2024-01':
        r=subprocess.run(['git','log','--oneline','--','research/grand2/intraday/FROZEN.md'],cwd='/home/user/w/r',capture_output=True,text=True).stdout
        if not r.strip(): raise SystemExit('final block is closed: FROZEN.md not committed')
F=['close','high','low','qvol','tbshare','trades','prem']
def wide(m,syms):
    t=pq.read_table(D+f'panel/{m}.parquet',columns=['sym']+F).to_pandas()
    cat=list(t.sym.cat.categories);T=len(t)//len(cat);o={}
    ix=[cat.index(s) if s in cat else -1 for s in syms]
    for f in F:
        a=t[f].to_numpy('f4').reshape(len(cat),T);b=np.full((T,len(syms)),np.nan,'f4')
        for j,i in enumerate(ix):
            if i>=0:b[:,j]=a[i]
        o[f]=b
    return o,T
_f=None
def funding(m0,T,syms,t0):
    global _f
    if _f is None: _f=pd.read_parquet(D+'fund/funding.parquet')
    x=_f[_f.sym.isin(syms)];b=((x.ms/1000-t0)/300).round().astype(int);ok=(b>=0)&(b<T)
    F=np.zeros((T,len(syms)));pos={s:i for i,s in enumerate(syms)}
    np.add.at(F,(b[ok].to_numpy(),x.sym[ok].map(pos).to_numpy()),x.rate[ok].to_numpy());return F
def fill(a):
    a=a.copy();i=np.where(np.isnan(a),0,np.arange(len(a))[:,None]);np.maximum.accumulate(i,axis=0,out=i);return np.take_along_axis(a,i,0)
class Month: pass
def load(m,plant=None,rng=None):
    guard(m);S=Month();S.m=m;S.syms=[s for s,_,_ in U[m]];S.rank=np.array([r for _,_,r in U[m]]);S.adv=np.array([q for _,q,_ in U[m]])
    p=str(pd.Period(m)-1);syms=S.syms+[x for x in['BTCUSDT'] if x not in S.syms]
    a,Tc=wide(p,syms);b,T=wide(m,syms);S.Tc=Tc;S.T=T
    o={f:np.concatenate([a[f],b[f]]) for f in F}
    S.t0=int(pd.Timestamp(p+'-01',tz='UTC').timestamp());S.ts=S.t0+300*np.arange(Tc+T)
    c0=o['close'];C=fill(c0).astype('f8');r=np.zeros_like(C);r[1:]=C[1:]/C[:-1]-1;r[~np.isfinite(r)]=0
    # redenomination guard: jump over 30% right after an hour or more without any bar
    miss=np.isnan(c0);run=np.zeros(miss.shape[1]);S.fix=[]
    for j in range(C.shape[1]):
        q=np.where((np.abs(r[:,j])>.3))[0]
        for t in q:
            if t>=12 and np.isnan(c0[t-12:t,j]).all(): S.fix.append((syms[j],int(t),float(r[t,j])));r[t,j]=0
    S.btc=r[:,syms.index('BTCUSDT')].copy();n=len(S.syms);S.n=n
    if plant is not None: r=plant(r,rng)
    S.r=r[:,:n];S.fund=funding(p,Tc+T,S.syms,S.t0)
    S.C=C[:,:n];S.H=o['high'][:,:n];S.L=o['low'][:,:n];S.q=np.nan_to_num(o['qvol'][:,:n]).astype('f8');S.tr=np.nan_to_num(o['trades'][:,:n])
    S.tb=np.nan_to_num(o['tbshare'][:,:n],nan=.5).astype('f8');S.prem=fill(o['prem'][:,:n]).astype('f8');S.prem_ok=np.isfinite(o['prem'][:,:n])
    S.live=S.q>0
    S.mk=np.where(S.live,S.r,np.nan);k=S.live.sum(1);S.mkt=np.where(k>=5,np.nansum(np.nan_to_num(S.mk),1)/np.maximum(k,1),0)
    # betas and vol from the previous month only
    h=lambda x:np.add.reduceat(x,np.arange(0,Tc,12),axis=0)
    rh=h(S.r[:Tc]);mh=h(S.mkt[:Tc]);mm=mh-mh.mean();be=(rh-rh.mean(0)).T@mm/(mm@mm);S.beta=.5+.5*np.clip(be,0,3)
    S.res=S.r-S.mkt[:,None]*S.beta;reh=h(S.res[:Tc]);S.reh=reh
    S.sig=np.sqrt(np.mean(np.clip(S.res[:Tc],-.1,.1)**2,0))+1e-5   # per 5m bar
    S.enough=S.live[:Tc].mean(0)>.6
    S.tot=S.r-S.fund                       # what a long earns, funding included
    S.cr=np.cumsum(S.res,0);S.cq=np.cumsum(S.q,0);S.cs=np.cumsum(S.q*(2*S.tb-1),0);S.cb=np.cumsum(S.btc)
    S.ok=S.live&S.enough
    S.PX=np.cumprod(1+S.r,0);S.cf=np.cumsum(S.fund,0)   # price path; buy-and-hold returns come from ratios, never from sums of 5m returns
    return S
def lag(c,L):
    x=np.full_like(c,np.nan);x[L:]=c[L:]-c[:-L];return x
def xrank(x,ok):
    """rank across contracts to [-.5,.5], nan where not usable"""
    y=np.where(ok&np.isfinite(x),x,np.inf);o=np.argsort(y,1,kind='stable');rk=np.empty_like(o);np.put_along_axis(rk,o,np.arange(x.shape[1])[None,:],1)
    g=np.isfinite(y);k=g.sum(1,keepdims=True);z=(rk+.5)/np.maximum(k,1)-.5;z[~g]=np.nan;z[k[:,0]<10]=np.nan;return z
def neutral(z,beta):
    """dollar and beta neutral, gross 1"""
    g=np.isfinite(z);w=np.where(g,z,0.);n=np.maximum(g.sum(1),1);b=np.where(g,beta,0.)
    bm=b.sum(1)/n;bd=np.where(g,beta-bm[:,None],0.);w-=np.where(g,(w.sum(1)/n)[:,None],0)
    w-=bd*((w*bd).sum(1)/np.maximum((bd*bd).sum(1),1e-9))[:,None]
    s=np.abs(w).sum(1,keepdims=True);return np.where(s>1e-9,w/np.maximum(s,1e-9),0.)
def signals(S):
    """dict name -> raw score (long high). Uses bars up to and including t."""
    o={};sg=S.sig*np.sqrt(1.);LS=[1,3,6,12,24,48,96];Tc=S.Tc
    adv=np.full_like(S.q,np.nan);adv[288:]=(S.cq[288:]-S.cq[:-288])/288
    # peers and lagged BTC response from the previous month
    z=np.nan_to_num((S.reh-S.reh.mean(0))/(S.reh.std(0)+1e-9));cc=z.T@z/len(z);np.fill_diagonal(cc,-9);cc[:,~S.enough]=-9
    P=np.zeros((S.n,S.n))
    if S.n>=20:
        ix=np.argsort(-cc,1)[:,:10];P[np.arange(S.n)[:,None],ix]=.1
    S.P=P
    for L in LS:
        rl=lag(S.cr,L);zz=rl/(sg*np.sqrt(L));v=lag(S.cq,L)/L/np.maximum(adv,1);fl=lag(S.cs,L)/np.maximum(lag(S.cq,L),1)
        o[f'REV{L}']=-zz;o[f'REVraw{L}']=-rl
        o[f'FLOW{L}']=fl
        hv=v>np.nanmedian(np.where(S.ok,v,np.nan),1,keepdims=True)if L>0 else 0
        o[f'REV{L}|hiVol']=np.where(hv,-zz,np.nan);o[f'REV{L}|loVol']=np.where(~hv,-zz,np.nan)
        zr=xrank(rl/sg,S.ok);zf=xrank(fl,S.ok);ag=np.sign(zr)==np.sign(zf)
        o[f'REV{L}|flowAgree']=np.where(ag,-zz,np.nan);o[f'REV{L}|flowAgainst']=np.where(~ag,-zz,np.nan)
        o[f'REVunexpl{L}']=-(zr-.5*zf)            # move not explained by taker flow
        o[f'ILLIQ{L}']=v*(np.abs(zz)<1)
        if S.n>=20: o[f'PEER{L}']=(zz@P.T)-zz
        x=S.cb[L:Tc]-S.cb[:Tc-L];x=x[::L][:-1];y=S.cr[L:Tc]-S.cr[:Tc-L];y=y[::L][1:]
        k=min(len(x),len(y));x=x[:k]-x[:k].mean();lb=(x@(y[:k]-y[:k].mean(0)))/(x@x);S.__dict__.setdefault('lb',{})[L]=lb
        o[f'LEAD{L}']=(lag(S.cb,L)[:,None]*lb/S.sig)
        pc=np.cumsum(np.nan_to_num(S.prem),0);pm=lag(pc,L)/L
        o[f'PREM{L}']=np.where(S.prem_ok,-pm,np.nan)
        o[f'PREMdm{L}']=np.where(S.prem_ok,-(pm-lag(pc,864)/864),np.nan)
    v2=np.cumsum(np.clip(S.res,-.1,.1)**2,0);o['LOWVOL']=-np.sqrt(np.maximum(lag(v2,288),0))
    # same coming half hour in the last D days: residual returns over bars t+2..t+7 seen on earlier days
    f=np.zeros_like(S.cr);f[:-7]=S.cr[7:]-S.cr[1:-6]
    for DD in(5,20):
        a=np.full_like(f,0);k=0
        a=sum(np.concatenate([np.full((288*d,S.n),np.nan),f[:-288*d]]) for d in range(1,DD+1))/DD
        o[f'TOD{DD}']=a/S.sig
    return o
