"""T4 parts: disaster-bond histories, insured shares, bond rule, MINT, comparisons."""
import sys; sys.dont_write_bytecode=True
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/user/mint/research/doors/options'); import sim2 as O; J=O.J; import joint2 as B2
HERE='/home/user/mint/research/solve/payer/'; T,D=.04,3650; N=4000; CAL=O.CAL
DOY=np.array([(pd.Timestamp('2001-01-01')+pd.Timedelta(days=i)).dayofyear for i in range(365)]); SEAS=np.arange(227,304)
def cats(S,ev,f1,seed=5,el=.03,lam=.53,floor=.012,cap=.6,noise=.02,panic=.04,force=None,mark=1.,ontop=False):
    """excess return of disaster bonds, mean zero before panic losses; returns matrix and yearly swing"""
    from scipy.optimize import brentq
    a=brentq(lambda a:lam*(floor*a/(a-1)*(1-(floor/cap)**(a-1))+cap*(floor/cap)**a)-el,.3001,.999) if el/lam>floor*(1+np.log(cap/floor)) else brentq(lambda a:lam*(floor*a/(a-1)*(1-(floor/cap)**(a-1))+cap*(floor/cap)**a)-el,1.001,8)
    g=np.random.default_rng(seed); X=(noise/365**.5*g.standard_normal((N,D),dtype=np.float32))
    def drop(h,d,l,back,days):
        X[h,d]-=l
        if back>0: e=min(D,d+1+days); X[h,d+1:e]+=back/days
    n=g.poisson(lam*10,N); LY=[]
    for h in range(N):
        for _ in range(n[h]):
            y=g.integers(10); d=int(y*365+(g.choice(SEAS) if g.random()<.8 else g.integers(365))); l=min(floor*g.random()**(-1/a),cap); k=min(mark*l,.08); drop(h,d,l+min(k,.95-l),min(k,.95-l),365); LY.append(l)
        for _ in range(g.poisson(3)): drop(h,int(g.integers(10)*365+g.choice(SEAS)),.05,.05,60)
    m0=X.mean(); X-=m0
    # panic: on the worst share-engine day inside each bear stretch of the drawn history
    b=S['b']; st=np.flatnonzero(np.diff(np.r_[0,b.astype(int),0])==1); en=np.flatnonzero(np.diff(np.r_[0,b.astype(int),0])==-1); wd=[s+int(np.argmin(f1[s:e])) for s,e in zip(st,en)]; L=len(b); i0=S['i'][:,0]
    for w in wd:
        d=(w-i0)%L; 
        for h in np.flatnonzero(d<D): drop(h,int(d[h]),panic,panic/2,180)
    if not ontop: X-=X.mean()
    if ev is not None: X[ev[:,0],ev[:,1]]-=panic
    if force: X[:,4*365+260]-=force
    yr=X.reshape(N,10,365).sum(2); return X,yr.std(),dict(alpha=a,mean_event=np.mean(LY),events=len(LY)/N/10,yearly_mean=yr.mean(),q=np.quantile(yr,[.01,.02,.05,.1,.5]))
med=lambda r:np.median(np.log1p(r).sum(1,dtype=np.float64)/10)
mlog=lambda r:(np.log1p(np.maximum(r,-.99)).sum(1,dtype=np.float64)/10).mean()
def meas(r):
    w=np.cumprod(1+r,1,dtype=np.float64); Y=w[:,364::365]; y=Y/np.c_[np.ones(len(Y)),Y[:,:-1]]-1; f=(1-w/np.maximum(np.maximum.accumulate(w,1),1)).max(1); return dict(ret=100*(np.exp(med(r))-1),fall=100*np.median(f),fall20=100*np.quantile(f,.95),lose=100*(y<0).mean())
def solve(E,F,target,crit):
    q=lambda m:crit(T/365+m*E+F); lo,hi=0.,1.3
    if q(lo)>target: return None
    for _ in range(10): m=(lo+hi)/2; lo,hi=(m,hi) if q(m)<target else (lo,m)
    return (lo+hi)/2
def size(Sm,R,link,sm=.127,ss=.1): a,b=Sm-link*R,R-link*Sm; return max(b/a,0)*sm/ss
class World:
    def __init__(s,plan,joint=True):
        J.N=N; s.S=J.share(); s.ev=np.argwhere(np.random.default_rng(77).random((N,D),dtype=np.float32)<1/3650) if joint else None
        M=J.MINT(plan); s.E,_=J.join(M,s.S,0.); del M
        if joint: s.E[s.ev[:,0],s.ev[:,1]]-=.10
        s.base=T/365+.52*s.E; s.b=meas(s.base); s.tg={c:f(s.base) for c,f in(('median',med),('mean',mlog))}; s.Sm=.85 if plan==.14 else .657
    def cmp(s,F,tag,**k):
        out=[]
        for c,f in(('median',med),('mean',mlog)):
            m=solve(s.E,F,s.tg[c],f)
            if m is None: out.append(dict(tag=tag,by=c,mint=np.nan)|k); continue
            x=meas(T/365+m*s.E+F); out.append(dict(tag=tag,by=c,mint=round(m,3),fall=round(100*(x['fall']/s.b['fall']-1),1),fall20=round(100*(x['fall20']/s.b['fall20']-1),1),lose=round(x['lose']-s.b['lose'],2),fall_pts='%.1f>%.1f'%(s.b['fall'],x['fall']),lose_pts='%.1f>%.1f'%(s.b['lose'],x['lose']))|k)
        return out
def shares(R=.26,put=True):
    ex,sw,_=O.base(R); 
    if put: M=O.pickle.load(open('/tmp/optfull/surf_2008.pkl','rb')); e,l=O.eng(M,ex,'PUT0',365,X=O.sf.state(ex))
    else: e,l=O.eng(None,ex,'F1',0)
    return e,l[.2],O.stats(e,sw)
def bonds(): return B2.g
