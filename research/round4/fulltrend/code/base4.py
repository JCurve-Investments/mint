"""ROUND4 fulltrend: world, own hourly ledger with a separate place for crash dollars. Paper research; everything cut at 30 June 2025."""
import os,sys,json,warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode=True; os.environ.setdefault('E8_RAW','/tmp/e8/raw')
R0='/home/user/mint/research/refine/'; sys.path[:0]=[R0+'bench',R0+'falls/code']
import base as FB; FB.F_='/tmp/e8/raw/r4_fulltrend/'                      # my own copy of the derived folder
sys.path[:0]=[R0+'alloc/code',R0+'safe/code',R0+'final/code']
from dd import *
ND='/tmp/e8/raw/r4_fulltrend/'; OUT4='/home/user/mint/research/round4/fulltrend/out/'; A,Z,LG='2020-01-01','2025-06-26','2015-10-01'
def _pl(o): return {str(k):_pl(v) for k,v in o.items()} if isinstance(o,dict) else [_pl(v) for v in o] if isinstance(o,(list,tuple,np.ndarray)) else o
def save4(n,o): json.dump(clean(_pl(o)),open(OUT4+n+'.json','w'),indent=1)
hh=FB.hourly(); assert hh.index.max()<END
_X=FB.old()[0]; _g=_X.gld(); _g=_g*np.exp(.004/365*(_g.index-_g.index[0]).days.values)      # gold fund closes, its .40% fee put back; each form charges its own

def world(fund=.03):

    M=real(fund); M.pg=_g.reindex(M.days,method='ffill').values; M.dec=np.asarray(M.days.isin(_g.index)); assert M.t6.max()<=END
    M.wg=_X.gold_hold().reindex(M.days).fillna(0).values
    n=24*M.n; ix=pd.date_range(M.days[0],periods=n,freq='h'); c=hh.c.reindex(ix).ffill().bfill().values; p=np.r_[c[0],c]; p[::6]=M.p6; h=np.fmax(hh.h.reindex(ix).values,np.maximum(p[1:],p[:-1])); l=np.fmin(hh.l.reindex(ix).values,np.minimum(p[1:],p[:-1])); M.h1=(p,h,l); M.vb=np.nan_to_num(btc_vol(M),nan=.04); M.vg=np.nan_to_num(gold_vol(M),nan=.01); return M
dly=FB.daily(); TB=dly['T-bills']; KC=dly['crash orders cautious']
_raw=pd.read_csv('/home/user/mint/research/grand3/crash/out/daily_bo.csv',index_col=0,parse_dates=True).b_C; assert _raw.index.max()<END
CAUT=float(KC['2020':].sum()/_raw['2020':].sum())                          # reviewers' level as a share of the record of form C
P0=dict(S=.375,X=.24,zc=.0375,zn=.02,zg=.02,zd=.05,zx=.30,hair=.95,mm=.01,delay=24,cf=.0005,slip=.0003,sv=.02,coinx=.0010,coinf=.0005,both=.0002,ffee=.0025,gfee=.001,gcost=.0005,gvs=0.,bor=.05,mult=1.,crash=.10,force=0,res=.01,kint=0.,idlemg=0.); KEYS=list(P0)
@njit(cache=True)
def _run(p,H,L,wb,vb,wg,vg,pg,dec,ir,fund,kd,a,hr):
    (aS,aX,zc,zn,zg,zd,zx,hair,mm,delay,cf,slip,sv,coinx,coinf,both,ffee,gfee,gcost,gvs,bor,mult,crash,force,res,kint,idlemg)=a
    n=len(pg); R=np.zeros((n+1,20)); T=1.; D=cx=ck=q=g=K=0.; due=-1; kdue=-1; cost=turnb=turng=mv=cl=neg=inc=0.; low=9.
    for i in range(24*n+1):
        d=i//24; h=i%24; P=p[i]
        if h==0 and d>0:                                          # crash income of the finished day, then gold of the finished session
            x=K*kd[d-1]; K+=x; inc+=x
            E=T+D+K+(cx+ck)*P+g*pg[d-1]; cur=g*pg[d-1]; t=.5*wg[d-1]*E
            if dec[d-1] and (wg[d-1]!=(wg[d-2] if d>1 else 0.) or abs(cur-t)>zg*E): c=abs(t-cur)*(gcost+gvs*vg[d-1])*mult; T-=t-cur+c; g=t/pg[d-1]; cost+=c; turng+=abs(t-cur)/E
        G=g*pg[d-1] if d>0 else 0.
        if i<24*n:
            if i==0: E=1.; c=aS*coinf; ck=aS/P; T-=aS+c; cost+=c; due=0
            E=T+D+K+(cx+ck)*P+G
            if h%6==0:
                j=i//6; S=(cx+ck)*P; tc=0.
                if h==0 and abs(S-aS*E)>zc*E:
                    tc=aS*E-S; c=abs(tc)*(coinx+both)*mult; cost+=c; D-=c
                    if tc<0:
                        y=min(-tc,cx*P); cx-=y/P; D+=y; y=-tc-y
                        if y>0: ck-=y/P; T+=y
                    else: y=min(tc,max(D,0.)); cx+=y/P; D-=y; y=tc-y; ck+=y/P; T-=y
                    S=(cx+ck)*P
                X=.5*wb[j]*E; new=wb[j]!=(wb[j-1] if j else 0.); off=S+q*P-tc-X
                if new or tc!=0. or (h==0 and abs(off)>zn*E):
                    if tc!=0. and not new and abs(off)<=zn*E: X=S+q*P-tc
                    t=X-S-q*P; c=(abs(t)*cf+abs(t+tc)*(slip+sv*vb[j]))*mult; D-=c; cost+=c; q+=t/P; turnb+=abs(t+tc)/E
                if abs(q)*P<1e-9*E: q=0.
            if h==0 and due<0 and (abs(D)>zd*E or abs(cx*P-aX*E)>zx*aX*E): due=i+int(delay)
            if due>=0 and i>=due:
                due=-1
                if abs(D)>zd*E: T+=D; D=0.; mv+=1
                if abs(cx*P-aX*E)>zx*aX*E: t=min(aX*E/P-cx,ck); c=abs(t)*P*(coinx+coinf)*mult; cx+=t; ck-=t; T-=c; cost+=c; mv+=1
            if h==0 and crash>0.:                                 # crash dollars: last in line for money
                E=T+D+K+(cx+ck)*P+G
                if force>0: T+=K-crash*E; K=crash*E
                else:
                    buy=max(.5*wg[d]*E-G,0.) if (d==0 or wg[d]!=wg[d-1]) else 0.
                    free=T+K+min(D,0.)-buy; tg=max(min(crash*E,free-res*E),0.)
                    if kdue>=0 and i>=kdue:
                        kdue=-1
                        if tg>K: T-=tg-K; K=tg; mv+=1
                    elif tg<K-.01*E or (tg<K and T<0): T+=K-tg; K=tg; mv+=1
                    elif tg>K+.01*E and kdue<0: kdue=i+24
            E=T+D+K+(cx+ck)*P+G
            hr[i,0]=E; hr[i,1]=T/E; hr[i,2]=K/E; hr[i,3]=D/E; hr[i,4]=cx*P/E; hr[i,5]=ck*P/E; hr[i,6]=q*P/E; hr[i,7]=G/E; neg+=T<0
        if h==0:
            E=T+D+K+(cx+ck)*P+G; v=(E,T,K,D,cx*P,ck*P,q*P,G,cost,turnb,turng,mv,cl,neg,low,inc,P)
            for m in range(17): R[d,m]=v[m]
            low=9.
            if i==24*n: break
        x=H[i] if q<0 else L[i]
        if q!=0.:
            eq=hair*cx*x+D+q*(x-P); low=min(low,eq/(abs(q)*x))
            if eq<mm*abs(q)*x: cl+=1; D+=q*(x-P); q=0.
            else: D+=q*(p[i+1]-P)
        r=max(ir[d],0.); D-=q*P*fund[d]/8760; T+=(T-idlemg*E)*r/24 if T>0 else T*(r+bor/365)/24
        T-=ck*P*ffee/8760+G*gfee/8760; K+=K*r*kint/24
        if D<0: D+=D*(r/24+bor/8760)
    return R
COL='E tbills crash dollars coins_ex coins_keep contract gold cost turn_btc turn_gold moves closed hours_neg cover crash_income P x y z'.split()
kd0=(KC/.10)
def kday(M,s=None): return (kd0 if s is None else s).reindex(M.days).fillna(0).values
def go(M,wb,wg=None,k=None,hours=False,**kw):
    assert set(kw)<=set(KEYS),kw; a=P0|kw; hr=np.zeros((24*M.n,8)); R=pd.DataFrame(_run(*M.h1,np.nan_to_num(np.asarray(wb,float)),M.vb,M.wg if wg is None else np.asarray(wg,float),M.vg,M.pg,M.dec,M.ir,M.fund,kday(M,k),tuple(float(a[x]) for x in KEYS),hr),columns=COL,index=pd.date_range(M.days[0],periods=M.n+1))
    return (R,pd.DataFrame(hr,pd.date_range(M.days[0],periods=24*M.n,freq='h'),'E tbills crash dollars coins_ex coins_keep contract gold'.split())) if hours else R
def ret(R): return pd.Series(R.E.values[1:]/R.E.values[:-1]-1,R.index[:-1])
def W(M,**k): return FB.books(M.p6,**k)[0].mean(0)                          # four books; 200-day rule on by default
def rate(M): return pd.Series(np.maximum(M.ir,0),M.days)
def rf2(x,M,a=A,z=Z): return 100*float(cagr(x[a:z])),100*float(mdd(x[a:z]))
def cb(n,B=2000,L=91,seed=11): g=np.random.default_rng(seed); return ((g.integers(0,n,(B,n//L+1))[...,None]+np.arange(L))%n).reshape(B,-1)[:,:n]
def pair(d,ppy=365): d=np.asarray(d,float); return 100*ppy*float(d.mean()),100*ppy*float(d[cb(len(d),1000)].mean(1).std())
def per(d,L=91): d=np.asarray(d,float); m=len(d)//L; z=d[len(d)-m*L:].reshape(m,L).mean(1); return float(z.mean()/z.std(ddof=1)*m**.5),m
