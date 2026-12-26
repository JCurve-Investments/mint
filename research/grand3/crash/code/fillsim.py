"""Second-by-second fill models on public trades. usage: fillsim.py b|a|o -> run/fs_<k>.parquet (one row per touched order and model)"""
from base import *
import glob
from concurrent.futures import ThreadPoolExecutor
MU=.08
def sec(ms,p,P,lo,hi):
    """seconds in [lo,hi) with the last trade at or below P"""
    i,j=np.searchsorted(ms,[lo,hi]);
    if j<=i: return 0.
    t=np.r_[ms[i:j],hi];d=np.diff(t);return float((d*(p[i:j]<=P)).sum()/1000)
def queue(dp,t0,d0):
    """dollars displayed between the price and d0 (fraction) below it, last snapshot before t0 (not older than 5 min)"""
    if dp is None: return np.nan,np.nan,np.nan
    x=dp[(dp.ms<=t0)&(dp.ms>t0-300000)]
    if not len(x): return np.nan,np.nan,np.nan
    x=x[x.ms==x.ms.max()].set_index('pc').usd
    try: b=np.array([0]+[x[-i] for i in(1,2,3,4,5)],float)
    except KeyError: return np.nan,np.nan,np.nan
    z=100*max(d0,0);q=np.interp(z,range(6),b) if z<=5 else b[5]+(z-5)*(b[5]-b[4]);return q,b[5],b[1]
def sim(ms,p,q,sell,ev,size,delay,qk,Q0,scale):
    """returns dict(frac, avg entry, taker, fill ms, exit ms, exit price) or frac 0"""
    usd=p*q;t=int(ev.ts);PP=np.asarray(ev.Ppath,float);seg=[];st=max(t-((t//60000-1)%5)*60000,t-max(int(ev.age)-1,0)*60000);cur=PP[0];s0=st
    for i in range(1,31):
        n=PP[i];gr=((t//60000+i-1)%5==0)
        if gr or not(n==cur):
            if np.isfinite(cur): seg.append((s0,t+i*60000,cur))
            cur=n;s0=t+i*60000
    if np.isfinite(cur): seg.append((s0,t+31*60000,cur))
    for a,b,P in seg:
        i,j=np.searchsorted(ms,[a+delay*1000,b])
        if j<=i: continue
        last=p[i-1] if i>0 else p[i]
        if last<P:       # already below on arrival: buy from sellers' offers
            k=np.flatnonzero(~sell[i:j])[:400]+i
            if not len(k): continue
            c=np.cumsum(usd[k]);n=np.searchsorted(c,size)+1;k=k[:n];f=min(1.,c[min(n,len(c))-1]/size)
            pr=np.average(p[k],weights=usd[k]);
            if pr>=P: pr=P       # limit order: never above P
            e,tk,tf=pr,1,ms[k[0]]
        else:
            w=np.arange(i,j)
            if qk==0: h=w[p[i:j]<P]
            else:
                if not np.isfinite(Q0): return None
                cs=np.cumsum(usd[i:j]*sell[i:j]);h=w[(p[i:j]<=P)&sell[i:j]&(cs>qk*Q0*scale)]
            if not len(h): continue
            c=np.cumsum(usd[h]);f=min(1.,c[-1]/size);e,tk,tf=P,0,ms[h[0]]
        ref=P/(1-MU);tm=(tf//60000+1)*60000;goal=e+.5*(ref-e);x=None
        # minute closes after the fill minute
        ed=min(tm+241*60000,ms[-1]);G=np.arange(tm+60000,ed+1,60000)
        if len(G):
            ix=np.searchsorted(ms,G)-1;ok=np.flatnonzero(p[ix]>=goal);x=G[ok[0]] if len(ok) and G[ok[0]]<=tm+240*60000 else min(tm+240*60000,ms[-1])
        else: x=ms[-1]
        u=np.searchsorted(ms,x+1000);v=np.searchsorted(ms,x+61000);k=np.flatnonzero(sell[u:v])[:3000]+u
        if len(k): c=np.cumsum(usd[k]);k=k[:np.searchsorted(c,size)+1];px=np.average(p[k],weights=usd[k])
        else: px=p[min(u,len(p)-1)]
        return dict(frac=f,e=e,taker=tk,tf=tf,tx=x,px=px,seg=a)
    return dict(frac=0.,e=np.nan,taker=0,tf=0,tx=0,px=np.nan,seg=0)
MODELS=[('E',100,0,0),('E',1000,0,0),('E',10000,0,0),('E d1',1000,1,0),('E d5',1000,5,0),('E d60',1000,60,0),('Q1',1000,0,1),('Q2',1000,0,2),('Q5',1000,0,5),('Q1 d1',1000,1,1),('Q1 d5',1000,5,1),('Q1 big',10000,0,1)]
def job(a):
    k,s,d,g,sc=a;f=D3+f'tk/{k}_{s}_{d}.npz'
    if not os.path.exists(f): return []
    z=np.load(f);ms,p,q,sell=z['ms'],z['p'],z['q'].astype('f8'),z['sell'];o=np.argsort(ms,kind='stable') if (np.diff(ms)<0).any() else slice(None);ms,p,q,sell=ms[o],p[o],q[o],sell[o]
    fd=D3+f'dp/{k}_{s}_{d}.parquet';dp=pd.read_parquet(fd) if os.path.exists(fd) else None;R=[]
    if len(ms)<5: return []
    for ev in g.itertuples():
        t=int(ev.ts);P=ev.P;i,j=np.searchsorted(ms,[t,t+60000]);pl=max(t-((t//60000-1)%5)*60000,t-max(int(ev.age)-1,0)*60000);i0=max(np.searchsorted(ms,pl)-1,0);d0=1-P/p[i0];Q0,b5,b1=queue(dp,pl,d0)
        w=slice(i,j);us=p[w]*q[w];bl=p[w]<P;h=np.flatnonzero(bl);t1=ms[w][h[0]] if len(h) else np.nan;W=slice(j,np.searchsorted(ms,t+240000));
        # displayed book while filling: last snapshot inside or just after the minute
        Q1=queue(dp,t+60000,.05)[1:] if dp is not None else(np.nan,np.nan)
        y=np.searchsorted(ms,t-900000);sv=(p[y:i]*q[y:i]*sell[y:i]).sum();av=(p[y:i]*q[y:i]).sum()
        base=dict(k=k,sym=s,ts=t,sec_first=(t1-t)/1000 if len(h) else np.nan,usd_below=float(us[bl].sum()),usd_min=float(us.sum()),sec60=sec(ms,p,P,t,t+60000),sec300=sec(ms,p,P,t,t+300000),Q0=Q0,sc=sc,b5=b5,b1=b1,b5in=Q1[0],b1in=Q1[1],sell15=sv/av if av>0 else np.nan,usd15=av,sellmin=float((us*sell[w]).sum()/us.sum()) if us.sum()>0 else np.nan,d0=d0,wait=(t-pl)/1000)
        for n,sz,dl,qk in MODELS:
            r=sim(ms,p,q,sell,ev,sz,dl,qk,Q0,sc)
            if r is None: continue
            R.append(dict(base,model=n,size=sz,**r))
        if qk and k=='b' and np.isfinite(Q0):
            r=sim(ms,p,q,sell,ev,1000,0,1,Q0,1.)
            if r: R.append(dict(base,model='Q1 unscaled',size=1000,**r))
    return R
if __name__=='__main__':
    k=sys.argv[1];E=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(R3+f'evt/{k}_*'))],ignore_index=True);E['d']=pd.to_datetime(E.ts,unit='ms').dt.strftime('%Y-%m-%d')
    c=pd.read_csv('/home/user/w/data/r2/intraday/d1/all.csv',header=None,usecols=[0,1,8]);c.columns=['sym','ts','qv'];c['qv']=pd.to_numeric(c.qv,errors='coerce');c['m']=pd.to_datetime(c.ts,unit='ms').dt.strftime('%Y-%m');cv=c.groupby(['m','sym']).qv.sum().to_dict()
    sq={(m,u[0]):u[1] for m in UB['b'] for u in UB['b'][m]}
    def scale(s,m):
        if k!='b': return 1.
        pv_=pm(m,-1);v=next((cv[(pv_,n)] for n in(s,'1000'+s,'1000000'+s,'1M'+s) if cv.get((pv_,n),0)>0),None);return min(1.,sq.get((m,s),0)/v) if v else 1.
    J=[(k,s,d,g,scale(s,g.m.iloc[0])) for (s,d),g in E.groupby(['sym','d'])]
    if len(sys.argv)>2: J=J[::int(sys.argv[2])]
    from multiprocessing import Pool
    with Pool(2) as P: R=[y for x in P.imap_unordered(job,J,chunksize=20) for y in x]
    R=pd.DataFrame(R);R=R.merge(E.drop(columns=['Ppath','e','px','tx','d']),on=['sym','ts'],how='left');R.to_parquet(R3+f'fs_{k}.parquet');print(k,'orders',R.ts.size/max(R.model.nunique(),1),R.groupby('model').frac.agg(['size','mean']),time.strftime('%X'))
