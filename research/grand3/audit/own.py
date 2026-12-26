"""Own BAYES / FROZEN and rivals, from PLAN.md. Library + main table."""
import numpy as np,pandas as pd,json
Y=365.
def load(lag=0,c=.0003):
    z=np.load(f'/home/user/w/run/r3/audit/experts_lag{lag}.npz'); g=z['gross'];t=z['turn']; d=pd.to_datetime(z['day'])
    e=np.concatenate([g-c*t,-g-c*t],1); return d,e
def swing(e,d,a='2020-07-01',b='2022-12-31'):
    i=(d>=a)&(d<=b); return e/e[i].std(0)
def kalman(x,p0=3.,q=2.):
    """x days x k, unit variance; returns mean and sd of belief for day t from days < t"""
    T,k=x.shape;m=np.zeros(k);P=p0**2/Y;Q=q**2/Y/Y;M=np.zeros((T+1,k));S=np.zeros(T+1)
    for t in range(T):
        M[t]=m;S[t]=np.sqrt(P); K=P/(P+1); m=m+K*(x[t]-m); P=P*(1-K)+Q
    M[T]=m;S[T]=np.sqrt(P); return M,S
from scipy.stats import norm
def bayes(x,bel=.95,p0=3.,q=2.,shift=0):
    M,S=kalman(x,p0,q); T=len(x); W=np.where(M/S[:,None]>norm.ppf(bel),M,0)
    if shift==-1: return W[1:T+1]          # cheat: uses the day itself
    if shift==1: return np.vstack([np.zeros((1,x.shape[1])),W[:T-1]])
    return W[:T]
def frozen(x,d,end='2022-12-31',p0=3.):
    i=d<=end; M,S=kalman(x[i],p0,0.); return np.tile(np.maximum(M[-1],0),(len(x),1))
def riskscale(W,x,L=90,target=.10):
    """target yearly swing from covariance of last L days to yesterday"""
    T=len(x);out=np.zeros(T)
    for t in range(L,T):
        w=W[t]
        if (w!=0).any():
            v=(x[t-L:t]@w).std()
            out[t]=target/np.sqrt(Y)/max(v,1e-9)
    return out
def ser(W,x): return (W*x).sum(1)
def book(W,x,d,how='a',a='2024-01-01',b='2025-06-30'):
    r=ser(W,x)
    if how=='a': return riskscale(W,x)*r
    i=((d>='2023-01-01')&(d<='2023-12-31')) if how=='b' else ((d>=a)&(d<=b))
    return r*(.10/np.sqrt(Y)/max(r[i].std(),1e-9))
def stat(x,B=30,n=4000,seed=1):
    x=np.asarray(x);T=len(x);R=np.random.default_rng(seed);k=int(np.ceil(T/B)); s0=R.integers(0,T,(n,k))
    c=np.concatenate([x,x]);cs=np.concatenate([[0],np.cumsum(c)]);bl=cs[s0+B]-cs[s0]; m=bl.sum(1)/(k*B)
    mu=x.mean();se=m.std();return dict(pts=round(mu*Y*100,1),se=round(se*Y*100,1),p=round(float(norm.sf(mu/se)) if se>0 else 1.,4),sr=round(float(mu/x.std()*np.sqrt(Y)) if x.std()>0 else 0.,2))
def fall(x): w=np.cumsum(x); return round(100*float((np.maximum.accumulate(np.r_[0,w])-np.r_[0,w]).max()),1)
if __name__=='__main__':
    out={}
    for lag,c in [(0,.0003),(0,.0006),(1,.0003),(24,.0003)]:
        d,e=load(lag,c);x=swing(e,d);te=(d>='2024-01-01');y3=(d>='2023-01-01')&(d<='2023-12-31'); WB=bayes(x);WF=frozen(x,d)
        for how in 'abc':
            B=book(WB,x,d,how);F=book(WF,x,d,how); k=f'lag{lag} cost{c} swing {how}'
            out[k]=dict(BAYES=stat(B[te]),FROZEN=stat(F[te]),diff=stat(B[te]-F[te]),CASH_minus_FROZEN=stat(-F[te]),swing_realised=[round(float(q[te].std()*np.sqrt(Y)*100),1) for q in (B,F)],days_in=round(float((WB[te]!=0).any(1).mean()),2),y2023=[stat(B[y3])['sr'],stat(F[y3])['sr']])
            print(k,json.dumps(out[k]),flush=True)
    json.dump(out,open('/home/user/w/r/research/grand3/audit/out/own_main.json','w'),indent=1)
