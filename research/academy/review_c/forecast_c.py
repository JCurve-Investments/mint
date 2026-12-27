"""Own rebuild: continuation skill against shuffled days; hourly swing skill on three targets."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from hist import P,swing,c,a,b
import numpy as np,pandas as pd,sys
from scipy.signal import lfilter
END=pd.Timestamp('2025-07-01'); q=pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet'); q=q[q.index<END]; assert q.index.max()<END
mk=[(pd.Timestamp('2015-07-21'),P[:-1][::4])]+[(q[k].dropna().index[0],q[k].dropna().values.astype(float)) for k in q.columns]
rdt=lambda t:(t-pd.Timestamp('2015-07-21')).days
def vol(z): r=(z[1:]/z[:-1]-1)**2; l=.5**(1/20); return np.r_[np.nan,np.sqrt(lfilter([1-l],[1,-l],r,zi=[l*r[0]])[0])]
def rows(z,off,i):
    n=len(z); on=np.zeros(n,bool); on[30:]=z[30:]>z[:-30]; v=vol(z); vm=pd.Series(v).rolling(500,min_periods=100).median().values; vm=np.where(np.isfinite(vm),vm,v); d=np.diff(np.r_[0,on.astype(int)]); out=[]
    for s in np.flatnonzero(d==1):
        e=s
        while e<n and on[e]: e+=1
        if e+1>=n or s<130: continue
        x=e+1; t=np.arange(s,x-1)                       # sold at the close after the switch-off
        st=(z[t]/z[t-30]-1)/(v[t]*30**.5); out.append(np.c_[t+off,np.full(len(t),x+off),z[x]/z[t+1]-1,np.log(t-s+1),np.clip(st,0,4),np.log(v[t]/vm[t]),np.full(len(t),i*10000+s),np.full(len(t),1/len(t)),v[t]])
    return np.concatenate(out)
def fit(X,y,w):
    b=np.zeros(X.shape[1]); R=np.eye(X.shape[1])*5; R[0,0]=.01
    for _ in range(12): m=1/(1+np.exp(-X@b)); b+=np.linalg.solve((X*(w*m*(1-m))[:,None]).T@X+R,X.T@(w*(y-m))-R@b)
    return b
def corr(x,y,w): x=x-np.average(x,weights=w); y=y-np.average(y,weights=w); return (w*x*y).sum()/np.sqrt((w*x*x).sum()*(w*y*y).sum())
def link(M,coef=None):
    A=np.concatenate([rows(z,rdt(d),i) for i,(d,z) in enumerate(M)]); X=np.c_[np.ones(len(A)),(A[:,3]-2.5)/1.2,A[:,4]-1,A[:,5]/.35]; y=(A[:,2]>0)*1.; pr=np.full(len(A),np.nan); ba=pr.copy(); coin=A[:,6]>=10000
    for t in pd.date_range('2021-01-01','2025-01-01',freq='6MS'):
        k=rdt(t); tr=A[:,1]<=k; te=coin&(A[:,0]>=k)&(A[:,0]<rdt(t+pd.DateOffset(months=6))); f=fit(X[tr],y[tr],A[tr,7]); pr[te]=1/(1+np.exp(-X[te]@f)); ba[te]=np.average(y[tr],weights=A[tr,7])
    k=np.isfinite(pr); w=A[k,7]; siz=np.clip(A[k,2]/A[k,8],-60,60); return corr(pr[k]-ba[k],y[k]-ba[k],w),corr(pr[k]-ba[k],siz,w),len(np.unique(A[k,6])),A[k],pr[k]-ba[k],y[k]-ba[k]
R=link(mk); print('real coins: yes-no link %.3f size link %.3f trades %d'%R[:3]); A,x,y=R[3:]
# error with quarters as one unit (coins move together)
u=A[:,0]//91; U=np.unique(u); rng=np.random.default_rng(7); I=[np.flatnonzero(u==k) for k in U]; bs=[corr(x[i],y[i],A[i,7]) for i in (np.concatenate([I[j] for j in rng.integers(0,len(U),len(U))]) for _ in range(1000))]; print('error, whole quarters redrawn %.3f'%np.std(bs))
n=len(mk[0][1])
for nm,keep in(('average move removed',0),('average move kept',1)):
    S=[]
    for _ in range(100):
        o=np.argsort(rng.random(n-1)); M=[]
        for d,z in mk: r=z[1:]/z[:-1]-1; r=r-(0 if keep else r.mean()); f=rdt(d); j=o[(o>=f)&(o<f+len(r))]-f; M.append((d,np.cumprod(np.r_[1,1+np.maximum(r[j],-.9)])))
        S.append(link(M)[:2])
    S=np.array(S); print('shuffled,',nm,': link %.3f sd %.3f; share of shuffles >= real %.2f; size link %.3f sd %.3f'%(S[:,0].mean(),S[:,0].std(),(S[:,0]>=R[0]).mean(),S[:,1].mean(),S[:,1].std()),flush=True)
# ---- hourly swing
h=c.reindex(pd.date_range('2015-07-21',END,freq='h')).ffill().bfill(); lh=np.log(h.values); m=(len(lh)-1)//24; hr=np.r_[np.nan,(np.diff(lh)[:24*m]**2).reshape(m,24).sum(1)]; p=np.exp(lh[::24][:m+1]); r2=np.r_[np.nan,(p[1:]/p[:-1]-1)**2]
def ew(x): o=pd.Series(x).ewm(alpha=1-.5**(1/20),adjust=False).mean(); return o.values
def lev(x): i=pd.Series(r2).expanding(60).mean().shift(1)/pd.Series(x).expanding(60).mean().shift(1); return i.fillna(1).values
V={'today':ew(r2),'hourly':ew(hr)*lev(hr)}; nn=len(p); S0=rdt(pd.Timestamp('2018-01-01')); H=5
ab=np.full(nn,np.nan); ab[:nn-1-H]=np.abs(p[1+H:]/p[1:nn-H]-1); rv=pd.Series(hr).rolling(H).sum().shift(-H-1).values; ix=np.arange(S0,nn-1-H); Q=(.5,.8,.95)
def pin(V):
    s=np.sqrt(V); z=ab/s; o=np.zeros(nn)
    for t in range(S0,nn-1-H):
        if (t-S0)%5==0: e=z[:t-H]; e=e[np.isfinite(e)]; g=np.quantile(e,Q)
        for k,a_ in zip(g,Q): f=k*s[t]; o[t]+=max(a_*(ab[t]-f),(a_-1)*(ab[t]-f))
    return o[ix]
def ql(V): f=5*V[ix]; x=rv[ix]/f; x=x/x.mean(); return x-np.log(x)-1
def lg(V): return (lambda e:(e-e.mean())**2)(np.log(rv[ix])-np.log(V[ix]))
for nm,f in(('size of 5-day move (their target)',pin),('5-day swing itself, QLIKE',ql),('5-day swing itself, log error',lg)):
    A_,B_=f(V['today']),f(V['hourly']); g=1-B_.mean()/A_.mean(); k=len(ix)//60; bb=[]
    for _ in range(1000): i=(rng.integers(0,k,k)[:,None]*60+np.arange(60)).ravel(); bb.append(1-B_[i].mean()/A_[i].mean())
    print(nm,'hourly gain %.1f%% (%.1f)'%(100*g,100*np.std(bb)))
