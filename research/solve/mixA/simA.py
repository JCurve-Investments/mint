"""Builder A: joint histories and measures."""
import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/solve/payer'); os.chdir('/home/user/mint/research/solve/payer')
import numpy as np,pandas as pd,importlib.util as iu,warnings; warnings.filterwarnings('ignore')
import world as Wd; from numba import njit,prange; import numba; numba.set_num_threads(4)
J=Wd.J; R_='/home/user/mint/research/'; OUT=R_+'solve/mixA/'; T,D=.04,3650; END='2025-06-30'; N=8000
JW,calib=J.World,J.calib; RAW=J.load()
@njit(parallel=True,fastmath=False)
def ev(E,P,m,c,d):
    N,T_=E.shape; G=np.zeros(N);F=np.zeros(N);Y=np.zeros(N)
    for i in prange(N):
        s=0.;pk=0.;dd=0.;y0=0.;n=0
        for t in range(T_):
            s+=np.log1p(max(.04/365+m*E[i,t]+c*P[i,t]+d/365,-.99))
            if s>pk: pk=s
            if s-pk<dd: dd=s-pk
            if (t+1)%365==0:
                if s<y0: n+=1
                y0=s
        G[i]=s/10;F[i]=1-np.exp(dd);Y[i]=n/10
    return G,F,Y
def month(X): return X[:,:3600].reshape(len(X),120,30).sum(2,dtype=np.float64)
def ysw(X): return float(X.reshape(len(X),10,365).sum(2,dtype=np.float64).std())
def msw(X): return float(month(X).std()*(365/30)**.5)
def me_series():
    s=iu.spec_from_file_location('melib',R_+'solve/monthend/lib.py'); L=iu.module_from_spec(s); s.loader.exec_module(L)
    X=pd.read_pickle('/tmp/me_dl/excess.pkl'); x=X.A30.combine_first(X.A20).combine_first(X.B20).dropna()['1985-12':END]; p=L.pos(x.index); f=x.where(p<3,0.)-.0002*((p==2)|(p==0)); I=pd.date_range('1986-01-01',END); h=(p<3).astype(float).reindex(I).fillna(0).values; f=f.reindex(I).fillna(0).values
    sw=pd.Series(f,I).resample('ME').sum().std()*12**.5; return f,h,sw
MEf,MEh,MEsw=me_series()
def pair_series():
    p=pd.read_csv(R_+'solve/funding/daily_pair.csv',index_col=0,parse_dates=True)['T1_0.4'][:END]/.4; on=(p!=0).astype(float); I=pd.date_range(p.index[0],END); return p.reindex(I).fillna(0).values,on.reindex(I).ffill().values,on
PRf,PRon,PRs=pair_series()
PLANNED=dict(cat=1.2,pair=.53,me=100*.31*.049); SIZE=dict(cat=.15,pair=.25,me=.40)
class Hist:
    def __init__(s,plans=((.14,.06),(.10,.06)),seed=1,record=None,N=N):
        X=RAW if record is None else record; s.N=N; r=np.random.default_rng([seed,2027]); J.N=N; Wd.N=N
        S=J.share(seed=100+seed); w=JW(X,N=N,seed=seed); s.w=w; s.X=X; s.E={}
        s.J=np.argwhere(r.random((N,D),dtype=np.float32)<1/3650); u=[np.argwhere(r.random((N,D),dtype=np.float32)<q/365) for q in(.01,.01,.002,.002)]; keep=[r.random(len(a))<.95 for a in u[:2]]; s.u=u; s.keep=keep; s.info={}
        for pl in plans:
            w.c=calib(X,gold=pl[1],both=pl[0]); m=object.__new__(J.MINT); m.X=X; m.E=(w.run(wb=.5,wg=.5,T=T,full=False,crashes=True,fails=False)-T/365).astype(np.float32); m.lb=(.5*w.level('btc')/365).astype(np.float32); m.mu=m.E.mean(); m.sd=(.5*X.g_btc+.5*X.g_gold).std(); E,_=J.join(m,S,0.)
            ib,ig=X.idle_btc@w.wt,X.idle_gold@w.wt; s.info[pl]=dict(btc_above_bills=100*(w.c['mb']+(ib-1)*T),gold_above_bills=100*(w.c['mg']+(ig-1)*T)); s.E[pl]=E; del m
        s.held=(.5*X.held_btc.clip(0,1).values+.5*X.held_gold.clip(0,1).values).astype(np.float32)[w.idx]     # money in assets, MINT at full size
        # disaster bonds, own money, mean zero with tail inside
        A,sc,i=Wd.cats(S,None,S['f'],seed=1000+seed); s.cat=A; s.catinfo=i
        # pair: 91-day pieces, mean zero with failure inside
        st=r.integers(0,len(PRf)-91+1,(N,D//91+1)); ix=(st[:,:,None]+np.arange(91)).reshape(N,-1)[:,:D]; s.on=PRon[ix].astype(np.float32); P=PRf[ix].astype(np.float32); P-=s.on*np.float32(P.mean()/s.on.mean()); q=r.random((N,D),dtype=np.float32)<.005/365; P-=.25*q; P+=np.float32(.25*q.mean()); s.pair=P
        # month end: long run of real days, mean zero with jump inside
        k=(r.integers(0,len(MEf),N)[:,None]+np.arange(D))%len(MEf); s.hold=MEh[k].astype(np.float32); f=MEf[k].astype(np.float32); hd=s.hold.mean(); q=(r.random((N,D),dtype=np.float32)<.1/365/hd)*s.hold; f-=.06*q; f-=s.hold*np.float32(f.sum(dtype=np.float64)/s.hold.sum(dtype=np.float64)); s.me=f; s.hd=float(hd)
        s.sy=dict(cat=ysw(s.cat),pair=ysw(s.pair),me=ysw(s.me)); s.sm=dict(cat=msw(s.cat),pair=msw(s.pair),me=msw(s.me))
        s.g=(r.standard_normal((N,D),dtype=np.float32)/np.float32(365**.5)); s.z={k:r.standard_normal(N) for k in s.sy}; s.cache={}
    def mint(s,pl,fail='fixed',day=.03,inside=False):
        """E above bills at full size with failures and the shared day"""
        E=s.E[pl].copy()
        def hit(a,l): E[a[:,0],a[:,1]]-=l
        if fail=='old':
            for a,l in zip(s.u,(.17,.17,.22,.22)): hit(a,l)
        else:
            for a,k in zip(s.u[:2],s.keep): hit(a[k],dict(fixed=.17,light=.085,heavy=.25,none=0.)[fail])
        hit(s.J,day)
        if inside: E+=np.float32(day/3650)
        return E
    def money(s,size,use,reserve=False):
        """month-end money on each day, known the day before"""
        idle=1-size*s.held-(SIZE['cat'] if 'cat' in use else 0)-(SIZE['pair']*(1 if reserve else s.on) if 'pair' in use else 0); w=np.minimum(.40,np.maximum(idle,0)); w=np.c_[w[:,:1],w[:,:-1]]; return (w*s.hold).astype(np.float32),float((w*s.hold).sum(dtype=np.float64)/s.hold.sum(dtype=np.float64))
    def payers(s,E,size=.5,use=('cat','pair','me'),plan={},link=.1,lm=None,day=True,inside=False,doubt=True,reserve=False,split=False):
        pl=PLANNED|plan; lm=link if lm is None else lm; b=max(link-lm**2,0)**.5; o=(1-link)**.5; P=np.zeros((s.N,D),np.float32); lk=0.; mu=0.; parts={}
        W,wb=s.money(size,use,reserve)
        for k in use:
            z=(s.z[k] if doubt else 0*s.z[k]); err=dict(cat=.015,pair=.003,me=.15*MEsw)[k]
            if k=='me': Q=W*(s.me*np.float32(o))+W*((pl[k]/100+err*z)/365/s.hd).astype(np.float32)[:,None]; c=wb
            else: c=SIZE[k]; Q=getattr(s,k)*np.float32(c*o); Q+=(c*(pl[k]/100+err*z)/365).astype(np.float32)[:,None]
            parts[k]=c; lk+=c*s.sm[k]; mu+=c*pl[k]
            if split: s.cache[k]=Q.copy(); 
            P+=Q
        M=E-E.mean(); sM=msw(E); P+=np.float32(lk*lm/sM)*M; P+=np.float32(lk*b)*s.g
        if split:
            for k in use: s.cache[k]+=np.float32(parts[k]*s.sm[k])*(np.float32(lm/sM)*M+np.float32(b)*s.g)
        if day:
            l=sum(parts[k]*s.sy[k]/3 for k in use); P[s.J[:,0],s.J[:,1]]-=l
            if inside: P+=np.float32(l/3650)
            if split:
                for k in use: s.cache[k][s.J[:,0],s.J[:,1]]-=parts[k]*s.sy[k]/3
        else: l=0
        s.last=dict(me_size=wb,planned=mu,dayloss=100*l); return P
ZERO=np.zeros((1,1),np.float32)
def crit(G): return np.median(G),G.mean()
def rivals(E,Z,a,lo=0.,hi=1.6):
    """smaller MINT + bills with the same median / mean log growth; a = (median, mean)"""
    o=[]
    for j in(0,1):
        l,h=lo,hi
        for _ in range(13):
            m=(l+h)/2; v=crit(ev(E,Z,m,0.,0.)[0])[j]; l,h=(m,h) if v<a[j] else (l,m)
        m=(l+h)/2; G,F,Y=ev(E,Z,m,0.,0.); o.append((m,G,F,Y))
    return o
def compare(E,P,size=.5,d=0.,c=1.,full=False):
    G,F,Y=ev(E,P,size,c,d); a=crit(G); out=[]
    for m,g,f,y in rivals(E,P,a): out+=[100*(np.median(F)/np.median(f)-1),100*(Y.mean()-y.mean()),m,100*np.median(f),100*y.mean(),100*(np.quantile(F,.95)/np.quantile(f,.95)-1)]
    return np.array(out+[100*(np.exp(a[0])-1),100*(np.exp(a[1])-1),100*np.median(F),100*Y.mean()])
