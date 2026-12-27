"""Part 1: made-up worlds. usage: worlds.py main|need shrink"""
import sys,json,numpy as np; sys.path.insert(0,'/home/user/w/r/research/grand/learn'); from lib import *
WORLDS=['constant','fades','reverses','switches','noise','costs']
COST=.0005; SD=.015; D=21; K=5; PHI=.5**(1/42)
def ar(g,T,N):
    """persistent clue, unit variance, correlated .3 across markets, sampled daily."""
    from scipy.signal import lfilter
    e=.3**.5*g.standard_normal((T,1))+.7**.5*g.standard_normal((T,N)); e[0]/=(1-PHI**2)**.5
    return lfilter([(1-PHI**2)**.5],[1,-PHI],e,axis=0)
def world(g,kind,link,N,years):
    P=years*12; T=P*D; yr=np.arange(T)/252; b=np.ones(T); rho=np.full(T,.3); cost=np.full(P,COST)
    if kind=='fades': b=np.clip((16-yr)/8,0,1)
    if kind=='reverses': b=np.where(yr<14,1.,-1.)
    if kind=='noise': b=b*0
    if kind=='switches':
        s=np.empty(P); s[0]=g.random()<.5; f=g.random(P)<1/36
        for t in range(1,P): s[t]=1-s[t-1] if f[t] else s[t-1]
        b=np.repeat(s,D)
    if kind=='costs': rho=np.where(yr<14,.3,.7); cost=np.where(np.arange(P)/12<14,COST,2*COST)
    X=np.stack([ar(g,T,N) for _ in range(K)],2).astype('float32')
    e=rho[:,None]**.5*g.standard_t(4,(T,1))/2**.5+(1-rho[:,None])**.5*g.standard_t(4,(T,N))/2**.5
    l=link*b[:,None]; r=np.zeros((T,N)); r[1:]=l[1:]*X[:-1,:,0]+(1-l[1:]**2)**.5*e[1:]
    y=r.reshape(P,D,N).sum(1)/D**.5                     # period p, days pD..pD+20
    x=np.zeros((P,N,K)); x[1:]=X[np.arange(1,P)*D-1]     # clue known the day before the period begins
    a=(PHI**np.arange(D)).sum()/D**.5                    # true period slope of the clue
    W=np.zeros((P,K)); W[:,0]=link*b[::D]*a
    return x,np.clip(y,-6,6),W,cost[:,None]
def run(g,kind,link,N,years,t0,shrink):
    X,y,W,c=world(g,kind,link,N,years); v=SD*D**.5; H=all_holds(X,y,v,c,t0,shrink=shrink); H['truth']=hold(predict(X,W),v,c); o={}
    for k,h in H.items(): m=money(h,y,v,c)[t0:]; o[k]=(sharpe(m),float(np.abs(h[t0:]).mean()),float(m.mean()*12*v*100))
    return o
if __name__=='__main__':
    mode=sys.argv[1]; sh=float(sys.argv[2]); R={}
    if mode=='main': jobs=[(w,l,40,25,96) for w in WORLDS for l in ((.0,) if w=='noise' else (.02,.03,.05,.10))]; reps=60
    else: jobs=[('constant',l,N,H+5,H*12) for l in (.02,.03,.05,.10) for N in (5,20,80) for H in (5,10,20)]; reps=40
    part=int(sys.argv[3]) if len(sys.argv)>3 else 0
    for i,j in enumerate(jobs):
        if len(sys.argv)>3 and i%2!=part: continue
        g=np.random.default_rng([777,i]); o=[run(g,*j,sh) for _ in range(reps)]
        a={k:np.array([q[k] for q in o]) for k in o[0]}
        R['|'.join(map(str,j))]={k:dict(sharpe=round(x[:,0].mean(),3),se=round(x[:,0].std()/reps**.5,3),active=round(x[:,1].mean(),4),pts=round(x[:,2].mean(),2)) for k,x in a.items()}
    json.dump(R,open(f"/home/user/w/run/learn/worlds_{mode}_{int(sh)}_{part}.json",'w'),indent=1)
