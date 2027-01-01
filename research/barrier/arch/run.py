"""Driver: builds each design's path for any set of markets and scores it."""
from des import *
ALLD=['a POLICY','b BAYES','c SELECT','d SPECIALISTS','e STATE','f META']
def wts(TR,K):
    n={}
    for m,D in TR.items(): n[K[m]]=n.get(K[m],0)+len(D)
    return {m:1e5/n[K[m]] for m in TR}
def net(D,H):
    h=D.E1.values; c=D.c.values; return D.xE.values+c*np.abs(np.diff(h,prepend=0))+(H-h)*D.u.values-c*np.abs(np.diff(H,prepend=0))
def Y_(D): 
    """state facts: own and driven part of the last 30 days, each alone, breadth"""
    return np.c_[np.ones(len(D)),D[['own','drv','brd','x4']].values]
class Learner:
    """one design. SET = frozen choices. fit on TRAIN; path(D,m,split,learn): holding path with yearly relearning (learn=True) or frozen at split"""
    def __init__(s,name,TR,K,SET): s.n=name[0]; s.TR=TR; s.K=K; s.S=SET; s.w=wts(TR,K); s.cache={}; s.ann={}
    def at(s,end):
        if end in s.cache: return s.cache[end]
        L={m:D[:end] for m,D in s.TR.items()}; L={m:D for m,D in L.items() if len(D)>100}; n=s.n
        if n in 'ae':
            mode=0 if n=='a' else 1; w=s.w; lam=rprice([(D,w[m]) for m,D in L.items()]); f=X_ if n=='a' else Y_; k=8 if n=='a' else 5; pr=np.zeros(k); pr[0]=1.
            o=(*fitpol([(f(D),D.u.values,D.c.values,D.h0.values,w[m]) for m,D in L.items()],s.S.get('pull0',1.),mode,lam,pr),lam,mode,f)
        elif n=='b': Z=pd.DataFrame({m:monthly(D) for m,D in L.items()}).sort_index(); o=Bayes().fit(Z,None); s.Z=getattr(s,'Z',None)
        elif n=='c': o=celltab([(D,s.w[m]) for m,D in L.items()],s.S['z'])
        elif n=='f':
            G=[]; 
            for m,D in L.items(): X=s.fx(D); G.append((X[60:],s.w[m]))
            A=sum(w*(X.T@X) for X,w in G); b=sum(w*X.sum(0) for X,w in G); lam=max(b[0]/A[0,0],.005); best=None
            r=minimize(lambda t:(-(b@t-lam/2*t@A@t)/A[0,0]+.0*t.sum()),np.array([1.,0,0]),jac=lambda t:-(b-lam*A@t)/A[0,0],bounds=[(0,1.5)]*3); o=(r.x,lam)
        elif n=='d': o=None
        s.cache[end]=o; return o
    def fx(s,D):
        X,H=specs(D); X=X[:,[0,2,4]]; sd=pd.Series(X[:,0]).ewm(halflife=250,min_periods=60).std().shift(1).values; z=np.nan_to_num(X/sd[:,None],nan=0.,posinf=0.,neginf=0.); return np.clip(z,-6,6)
    def crowd(s,stop):
        k=('crowd',stop)
        if k not in s.cache:
            A={}; 
            for m,D in s.TR.items(): X,_=specs(D); A[m]=pd.DataFrame(X,D.index)
            g=[pd.concat([A[m] for m in A if s.K[m]==kd]).groupby(level=0).mean() for kd in sorted(set(s.K[m] for m in A))]; X=sum(q.reindex(g[0].index.union(g[-1].index)).fillna(0) for q in g)/len(g)
            st=len(X) if stop is None else int((X.index<=stop).sum()); s.cache[k]=pd.DataFrame(dprod(X.values,s.S['etac'],.5,st,0),X.index)
        return s.cache[k]
    def common(s):
        if 'com' not in s.cache: Z=pd.DataFrame({m:monthly(D) for m,D in s.TR.items()}).sort_index(); c=Z.mean(axis=1).where(Z.notna().sum(axis=1)>=5); s.cache['com']=c
        return s.cache['com']
    def path(s,D,split,learn=True):
        n=s.n; yrs=range(max(split.year+1,1),D.index[-1].year+1); H=D.E1.values.copy(); idx=D.index
        if n in 'aec':
            for i,y in enumerate(yrs):
                end=T(f'{y-1}-12-31') if learn else split; r=(idx.year==y); 
                if not r.any(): continue
                o=s.at(end)
                if n=='c': H[r]=cellact(D[r],o); continue
                th,sc,lam,mode,f=o; P0=D[:end]
                if s.S.get('pull',np.inf)<1e9 and len(P0)>250: th=fitown((f(P0),P0.u.values,P0.c.values,P0.h0.values,1.),th,sc,s.S['pull'],mode,lam)
                q=act(th,f(D[r]),mode); H[r]=q if n=='a' else np.clip(q*D.E1.values[r],0,1.5)
        elif n=='b':
            o=s.at(split); M,V=o.post(monthly(D),s.common(),None if learn else pd.Period(split,'M')); m=bsize(M,V).reindex(idx.to_period('M')).ffill().fillna(1.).values; H=D.E1.values*m
        elif n=='d':
            X,HH=specs(D); cw=s.crowd(None if learn else split).reindex(idx,method='ffill').shift(1).fillna(0).values; X=np.c_[X,(cw*X).sum(1)]; HH=np.c_[HH,(cw*HH).sum(1)]; st=len(D) if learn else int((idx<=split).sum()); W=dprod(X,s.S['eta'],.7,st,0); s.W=W; H=(W*HH).sum(1)
        elif n=='f':
            th,lam=s.at(split); X=s.fx(D); _,HH=specs(D); st=len(D) if learn else int((idx<=split).sum()); W=online(X,1.,th,s.S['a'],s.S['b'],st,lam); s.W=W; H=(W*HH[:,[0,2,4]]).sum(1)
        return H
def dd(x): e=np.cumsum(x); return float((np.maximum.accumulate(np.maximum(e,0))-e).max())
def score(D,H,a,b,ppy,dbl=1.,k=None):
    """per half-year: gain at equal swing v E1, v static mix; worst-fall rival; lowest wealth ratio. points a year at E1 swing 10% (k: account scale instead)"""
    i=(D.index>=a)&(D.index<b)
    if i.sum()<250: return None
    c=(dbl-1)*D.c.values; x=(net(D,H)-c*np.abs(np.diff(H,prepend=0)))[i]; e=(D.xE.values-c*np.abs(np.diff(D.E1.values,prepend=0)))[i]; s0=e.std()
    if s0<1e-5: return None
    sc=min(s0/max(x.std(),1e-12),4.)          # a book that is nearly always out may be scaled up 4 times at most; always out = T-bills
    f=.10/(s0*ppy**.5) if k is None else k; y=x*sc; hh=D.hold.values*D.u.values; B=np.c_[D.E1.values,D.w0.values][i]; be=np.linalg.lstsq(B,H[i],rcond=None)[0]; z=be[0]*e+be[1]*D.w0.values[i]*D.u.values[i]; z=z*s0/max(z.std(),1e-9)
    fy,fe=dd(x*f),dd(e*f); sm=x*f-e*f*fy/max(fe,1e-9); q=D.index[i].year*2+(D.index[i].month>6); n=pd.Series(q).value_counts()
    G=pd.DataFrame(dict(q=q,gain=(y-e)*f,still=(y-z)*f,small=sm)).groupby('q').sum()*100; G['n']=n; G=G[G.n>=.5*n.median()]
    r=np.cumsum((y-e)*f); ra=np.cumsum((x-e)*f); return G,dict(low=float(np.exp(r.min())),lowraw=float(np.exp(ra.min())),fall=dd(y*f)/max(fe,1e-9),corr=np.corrcoef(x+1e-15*np.arange(len(x)),e)[0,1],size=x.std()/s0)
def panel(Ln,X,K,split,a,b,ppy=252,learn=True,dbl=1.,H0=None):
    R=[];I=[]; HS={}
    for m,D in X.items():
        H=Ln.path(D,split,learn) if H0 is None else H0[m]; HS[m]=H; r=score(D,H,a,b,ppy,dbl)
        if r is None: continue
        g=r[0].reset_index(); g['m']=m; g['k']=K[m]; R.append(g); I.append(dict(m=m,k=K[m],**r[1]))
    return pd.concat(R),pd.DataFrame(I),HS
def summ(R,col='gain'):
    """mean of kinds by half-year, then over half-years (x2 = a year)"""
    z=R.groupby(['q','k'])[col].mean().unstack(); s=2*z.mean(axis=1); return s.mean(),s.std()/len(s)**.5,s,2*z.mean()

def book(X,K,HS,a,b,ppy=252,only=None):
    """one book of all markets, kinds equal, raw sizes of the design: gain at equal swing v the same book of E1, half-years, points at 10% swing. Here sharing between markets counts"""
    R={}
    for nm,f in(('d',lambda D,m:net(D,HS[m])),('e',lambda D,m:D.xE.values)):
        g={}
        for m,D in X.items():
            if m in HS and only in(None,K[m]): g.setdefault(K[m],[]).append(pd.Series(f(D,m),D.index)[a:b])
        R[nm]=sum(pd.concat(v,axis=1).mean(axis=1).reindex(pd.bdate_range(a,b)).fillna(0) for v in g.values())/len(g)
    x,e=R['d'],R['e']; y=x*e.std()/x.std(); k=.10/(e.std()*ppy**.5); q=x.index.year*2+(x.index.month>6); s=2*100*k*(y-e).groupby(q).sum(); cs=np.cumsum((y-e)*k); return s,float(np.exp(cs.min())),e.mean()/e.std()*ppy**.5
