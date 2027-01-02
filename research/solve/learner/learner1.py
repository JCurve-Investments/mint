"""Design 1: online, pooled, starts as the twin. x = logs of candidate variances less log long-run variance; log F = w.x + b"""
from score import *
HC=(3,5,10,20,40,80); HR=(3,5,10,20,40); HD=(5,20)
NAMES=[f'c{h}' for h in HC]+[f'r{h}' for h in HR]+[f'down{h}' for h in HD]+['trend','one']
TW=np.array([1. if n=='c20' else 0. for n in NAMES])
def feats(M):
    """known at the close of day t. Returns n x K and the long-run variance"""
    r=M['r']; r2=np.r_[np.nan,r[1:]**2]; lr=(M['tg']/.7)**2/M['ppy']; rg=pd.Series(M['rg']); ra=(pd.Series(r2).expanding(60).mean()/rg.expanding(60).mean()).clip(.3,5).values
    E=lambda x,h:pd.Series(x).ewm(halflife=h,ignore_na=True,adjust=True).mean().values
    X=[ew(r,.5**(1/h))**2 for h in HC]+[E(M['rg'],h)*ra for h in HR]; X=[np.log(np.fmax(x,lr*1e-3)/lr) for x in X]
    dn=np.where(r<0,2*r2,0.); X+=[E(dn,h)/np.fmax(E(r2,h),1e-12)-1 for h in HD]                    # share of bad days in the swing, 0 = even
    X+=[np.tanh(pd.Series(M['p']).pct_change(20).values/(np.fmax(M['v'],1e-5)*20**.5))]
    X=np.array(X+[np.ones(len(r))]).T; X[~np.isfinite(X).all(1)]=np.nan; return X,lr
def stack(Ms,hz):
    """calendar x market arrays. y = mean squared close move of the next hz days / long-run variance (nan if not complete)"""
    cal=pd.DatetimeIndex(sorted(set().union(*[set(M['ix']) for M in Ms]))); T,N=len(cal),len(Ms); X=np.full((T,N,len(NAMES)),np.nan,np.float32); Y=np.full((T,N),np.nan,np.float32); DN=np.full((T,N),-1,np.int32)
    for j,M in enumerate(Ms):
        x,lr=feats(M); q=cal.get_indexer(M['ix']); f=pd.Series(np.r_[M['r'][1:]**2,np.nan]).rolling(hz).mean().shift(-hz+1).values/lr; ok=(np.arange(len(q))>=60)&~M['still']
        X[q[ok],j]=x[ok]; X[q,j]=np.where(ok[:,None],x,np.nan); Y[q,j]=np.where(ok,f,np.nan)
        e=np.r_[q[hz:],np.full(hz,T+9)]; DN[q,j]=e           # calendar row at which y is known
    return cal,X,Y,DN
@njit(cache=True)
def learn(X,Y,DN,w0,mem,prior,clip,hz,use):
    """one weight vector for the pool. Daily: every market-day whose 5-day result has just become known gives one Newton step, averaged over the markets"""
    T,N,K=X.shape; w=w0.copy(); A=np.eye(K)*prior; G=np.zeros(K); Ws=np.zeros((T,K)); F=np.full((T,N),np.nan); 
    FF=np.full((T,N),np.nan)
    for t in range(T):
        g=np.zeros(K); H=np.zeros((K,K)); c=0
        for j in range(N):
            for b in range(1,hz*3+4):                                   # rows whose result closes today
                s=t-b
                if s<0: break
                if DN[s,j]==t:
                    y=Y[s,j]
                    if y==y and FF[s,j]==FF[s,j]:
                        e=min(y/np.exp(FF[s,j]),clip)-1
                        for k in range(K): g[k]+=e*X[s,j,k]
                        for k in range(K):
                            for l in range(K): H[k,l]+=X[s,j,k]*X[s,j,l]
                        c+=1
                    break
        if c>0:
            A=mem*A+H/c; 
            for k in range(K): A[k,k]+=(1-mem)*prior
            st=np.linalg.solve(A,g/c+(1-mem)*prior*(w0-w)); w=w+st*use
        Ws[t]=w
        for j in range(N):
            if X[t,j,0]==X[t,j,0]:
                z=0.
                for k in range(K): z+=w[k]*X[t,j,k]
                FF[t,j]=min(max(z,-4.),5.)
    return Ws,FF
def swing(M,cal,FF,j):
    """learner's daily swing for market j on its own days; twin's measure where it has none"""
    q=cal.get_indexer(M['ix']); lr=(M['tg']/.7)**2/M['ppy']; z=np.exp(FF[q,j])*lr; return np.where(np.isfinite(z),z,M['v']**2)**.5
def ql(M,v,hz=5):
    f=pd.Series(np.r_[M['r'][1:]**2,np.nan]).rolling(hz).mean().shift(-hz+1).values; a=M['v']; ok=np.isfinite(f)&(f>0)&np.isfinite(a)&np.isfinite(v)&(a>0)&~M['still']; ok[:M['s0']]=False
    x,y=f[ok]/a[ok]**2,f[ok]/v[ok]**2; return np.log(a[ok]**2*x.mean()).mean()-np.log(v[ok]**2*y.mean()).mean()
