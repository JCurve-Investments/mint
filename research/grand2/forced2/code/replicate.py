"""Attack on the old study with own code. usage: replicate.py full FROM TO (stored bars, all months) | raw (daily raw files, biggest event days) | report"""
from eng2 import *
from concurrent.futures import ThreadPoolExecutor
import heapq
U=json.load(open('/home/user/w/data/r2/intraday/universe.json'));RK={(m,u[0]):u[2] for m in U for u in U[m]}
os.makedirs(RUN+'rep',exist_ok=True)
def oldZ(m):
    J=json.load(open(OLD+m+'.json'));A=np.load(OLD+m+'.npy',mmap_mode='r');n=len(U[m]);S=J['syms'];T=A.shape[1];Z=np.full((len(S),PRE+T+POST,6),np.nan,'f4');Z[:,PRE:PRE+T,:5]=A[:,:,:5];Z[:,:,5]=1
    for d in(-1,1):
        f=OLD+pm(m,d)
        if not os.path.exists(f+'.npy') or pm(m,d)>'2025-06': continue
        B=np.load(f+'.npy',mmap_mode='r');ix={s:i for i,s in enumerate(json.load(open(f+'.json'))['syms'])}
        for i,s in enumerate(S):
            if s in ix:
                if d<0: Z[i,:PRE,:5]=B[ix[s],-PRE:,:5]
                else: Z[i,PRE+T:,:5]=B[ix[s],:POST,:5]
    return S,n,Z,J['t0']-PRE*60000,PRE,PRE+T
def both(S,n,Z,t0,a,b,m):
    j=S.index('BTCUSDT');bo=ff(Z[j,:,0]);br=breadth(Z[:n,:,3]);R=[]
    for dep in(.05,.08):
        for lag in(0,1):
            r=fills(S[:n],Z[:n],t0,a,b,br,lag,depth=dep)
            if r is None: continue
            T=Z.shape[1]-1;t=np.minimum(r.t.values+1,T);r['btc']=bo[r.x.values]/bo[t]-1;r['depth']=dep;r['lag']=lag;r['rk']=[RK.get((m,s),999) for s in r.sym];R.append(r)
    return pd.concat(R,ignore_index=True) if R else None
def deep(r,mu=1): return r.raw-r.btc-mu*(np.where(r.g>0,.002,.0002)+.002+.0012)
def F(r,mu=1): return r.late-r.btc-mu*.0052
def book(r,n,w=.005,cap=.10):
    r=r.assign(net=n).sort_values(['ts','rk']);op=[];tot=0;keep=[]
    for ts,tx in zip(r.ts,r.tx):
        while op and op[0][0]<=ts: tot-=heapq.heappop(op)[1]
        k=tot+w<=cap+1e-9;keep.append(k)
        if k: heapq.heappush(op,(tx,w));tot+=w
    return r[np.array(keep)]
def day(ts): return pd.to_datetime(ts,unit='ms').dt.floor('D')
if __name__=='__main__':
    if sys.argv[1]=='full':
        for m in sorted(U):
            f=RUN+f'rep/{m}.parquet'
            if not sys.argv[2]<=m<=sys.argv[3] or m>'2025-06' or os.path.exists(f): continue
            S,n,Z,t0,a,b=oldZ(m);a+=1440*(not os.path.exists(OLD+pm(m,-1)+'.npy'));r=both(S,n,Z,t0,a,b,m)
            if r is not None: r.to_parquet(f)
            print(m,0 if r is None else len(r),flush=True)
    if sys.argv[1]=='raw':
        g=pd.concat([pd.read_parquet(RUN+f'rep/{m}.parquet') for m in sorted(U) if os.path.exists(RUN+f'rep/{m}.parquet')],ignore_index=True);g=g[g.lag==0];g['d']=day(g.ts).dt.strftime('%Y-%m-%d')
        q8=g[g.depth==.08];q5=g[(g.depth==.05)&(g.d>='2024')];b5=book(q5,F(q5));imp=(.005*b5.net).groupby(b5.d).sum().abs().nlargest(14).index;dp=(.001*deep(q8)).groupby(q8.d).sum()
        D=sorted(set(imp)|set(dp.abs().nlargest(20).index)|{'2021-05-19','2024-08-05','2025-02-03'});print(len(D),'event days',D,flush=True);R=[];Q=[]
        def one(a):
            s,d=a;b=fetch(f'{BASE}futures/um/daily/klines/{s}/1m/{s}-1m-{d}.zip')
            if b is None: return None
            x=pd.read_csv(io.BytesIO(rows(b)),header=None,usecols=[0,1,2,3,4,7,8]).values;return x
        for d in D:
            m=d[:7];S=[u[0] for u in U[m]];S+=[] if 'BTCUSDT' in S else ['BTCUSDT'];n=len(U[m]);d0=pd.Timestamp(d);t0=int((d0-pd.Timedelta('1D')).value//10**6);Z=np.full((len(S),4320,6),np.nan,'f4');ds=[str((d0+pd.Timedelta(k,'D')).date()) for k in(-1,0,1)];ds=[x for x in ds if x<='2025-06-30']
            with ThreadPoolExecutor(12) as ex: X=list(ex.map(one,[(s,x) for s in S for x in ds]))
            for (s,x),y in zip([(i,x) for i in range(len(S)) for x in ds],X):
                if y is not None: k=((y[:,0]-t0)//60000).astype(int);o=(k>=0)&(k<4320);Z[s,k[o]]=y[o,1:]
            c=Z[:n,1440:2880];Q.append(dict(day=d,coins=n,minutes_missing_pct=100*np.isnan(c[:,:,3]).mean(),minutes_without_trade_pct=100*(c[:,:,5]==0).mean(),btc_trades=float(np.nansum(Z[S.index('BTCUSDT'),1440:2880,5])),btc_max_gap=int(max(np.diff(np.r_[-1,np.flatnonzero(np.nan_to_num(Z[S.index('BTCUSDT'),1440:2880,5])>0),1440]))-1)))
            r=both(S,n,Z,t0,1441,2880,m)
            if r is not None: r['d']=d;R.append(r)
            print(d,Q[-1],flush=True)
        pd.concat(R).to_parquet(RUN+'rep_raw.parquet');pd.DataFrame(Q).to_csv(OUT+'event_day_quality.csv',index=False,float_format='%.4g')
