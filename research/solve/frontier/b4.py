"""B4R: size = multiplier x (wealth less a floor under the highest value) / wealth, at most 1. With costs and a band. Simulation."""
import sys,io,contextlib
import numpy as np,pandas as pd
def paths(M,d,k,tb,cost=.001,band=.2,lag=0,cap=1.):
    """M: matrix n x days, full MINT above bills. returns returns, average size, turnover a year"""
    n,m=M.shape; W=np.ones(n); Mx=W.copy(); X=np.zeros((n,m),np.float32); e=np.clip(k*d,0,cap)*np.ones(n); Q=[e.copy()]; tot=np.zeros(n); se=0.
    for t in range(m):
        w=np.clip(k*(1-(1-d)*Mx/W),0,cap); Q.append(w); w=Q[-1] if lag<0 else Q[max(0,len(Q)-2-lag)]; Q=Q[-(max(lag,0)+3):]
        ch=np.abs(w-e)>band*np.maximum(e,1e-9); new=np.where(ch,w,e); c=cost*np.abs(new-e); tot+=np.abs(new-e); e=new; se+=e.mean(); X[:,t]=e*M[:,t]+tb-c; W=W*(1+X[:,t]); Mx=np.maximum(Mx,W)
    return X,se/m,tot.mean()/(m/365)
def meas(X):
    W=np.cumprod(1+X,1,dtype=np.float64); dd=(1-W/np.maximum(np.maximum.accumulate(W,1),1)).max(1); yr=W[:,364::365]/np.c_[np.ones(len(W)),W[:,364:-365:365]]-1; lg=np.log(W[:,-1])/10; return dict(med=100*(np.exp(np.median(lg))-1),avg=100*(np.exp(lg.mean())-1),low10=100*(np.exp(np.quantile(lg,.1))-1),fall=100*np.median(dd),fall95=100*np.quantile(dd,.95),lose=100*(yr<0).mean(),worst=100*np.quantile(yr,.01))
def fixed(M,a,tb): return tb+np.float32(a)*M
def solve(f,L,hi,key='fall'):
    lo=0.
    for _ in range(10):
        a=(lo+hi)/2; z=meas(f(a)); lo,hi=(a,hi) if z[key]<L else (lo,a)
    return lo,meas(f(lo))
def world(name,plan,n=3000):
    if name=='payer':
        sys.path.insert(0,'/home/user/mint/research/solve/payer'); import d3; W=d3.W3(plan); M=(.5*W.H[0]+.5*W.H[1])[:n]; return M
    with contextlib.redirect_stdout(io.StringIO()): import roads as R
    O,G=R.prep(plan); f=.5*(O['MINT']+G); rng=np.random.default_rng(8); k=dict(blocks=60,days=1,long=180)[name]; m=3650; s=rng.integers(0,len(f)-k,(n,m//k+1)); I=np.concatenate([(s+j)[:,:,None] for j in range(k)],2).reshape(n,-1)[:,:m]; return (f[I]-.06*(rng.random((n,m))<.019/365)).astype(np.float32)
tb=.04/365
if __name__=='__main__':
    R=[]
    def put(w,plan,nm,L,a,z,**k): d=dict(world=w,plan=plan,form=nm,target=L,size=round(a,3),**{q:round(float(v),2) for q,v in z.items()},**k); R.append(d); print(' '.join(f'{x}={y}' for x,y in d.items()),flush=True)
    for wn in sys.argv[1].split(','):
        for plan in(.14,.10):
            M=world(wn,plan)
            for L in(1,2,3,5,7.5,10) if wn in('blocks','payer') else (5,):
                a,z=solve(lambda a:fixed(M,a,tb),L,1.); put(wn,plan,'fixed size',L,a,z); a95=z['fall95']
                a,z=solve(lambda d:paths(M,d,4,tb)[0],L,.35); _,e,to=paths(M[:800],a,4,tb); put(wn,plan,'B4R x4',L,a,z,avg_size=round(e,3),turn=round(to,2))
                if L==5:
                    d5=a
                    for nm,kw in {'x2':dict(k=2),'x8':dict(k=8),'x4 cost doubled':dict(k=4,cost=.002),'x4 two days late':dict(k=4,lag=2)}.items(): a,z=solve(lambda d:paths(M,d,tb=tb,**kw)[0],L,.5); put(wn,plan,nm,L,a,z)
                    a,z=solve(lambda a:fixed(M,a,tb),meas(paths(M,d5,4,tb)[0])['fall95'],1.,'fall95'); put(wn,plan,'fixed size at B4R\'s own 1-in-20 fall',L,a,z)
                    M0=M-M.mean(); af=solve(lambda a:fixed(M,a,tb),5,1.)[0]; put(wn,plan,'MINT earns nothing: fixed',L,af,meas(fixed(M0,af,tb))); put(wn,plan,'MINT earns nothing: B4R',L,d5,meas(paths(M0,d5,4,tb)[0]))
            del M
    pd.DataFrame(R).to_csv(f'b4_{sys.argv[1].replace(",","_")}.csv',index=False)
