"""Trade-by-trade check of a sample of fills: money that really traded .1% beyond the order in the fill minute (first 2 seconds left out), and price really got when selling $1,000 one second after the exit minute opens."""
from report import *
from concurrent.futures import ThreadPoolExecutor
import pyarrow.csv as pc,pyarrow as pa
pa.set_cpu_count(1)
def one(a):
    k,r=a;d=str(pd.to_datetime(r.ts,unit='ms').date())
    if str(pd.to_datetime(r.tx,unit='ms').date())!=d: return None
    b=fetch(f"{BASE}{'futures/um' if k=='a' else 'spot'}/daily/aggTrades/{r.sym}/{r.sym}-aggTrades-{d}.zip")
    if b is None: return None
    t=pc.read_csv(pa.BufferReader(rows(b)),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False),convert_options=pc.ConvertOptions(include_columns=['f1','f2','f5','f6']));p,q,ms=[t[c].to_numpy() for c in('f1','f2','f5')];bm=t['f6'].to_numpy(zero_copy_only=False);bm=bm if bm.dtype==bool else np.array([str(x).lower()=='true' for x in bm])
    if ms[0]>10**14: ms=ms//1000
    w=(ms>=r.ts)&(ms<r.ts+60000);x=w&(ms>=r.ts+2000)&(p<=r.e*.999);j=np.flatnonzero((ms>=r.tx+1000)&(ms<r.tx+30000)&bm);v=np.cumsum(p[j]*q[j]) if len(j) else np.array([]);n=np.searchsorted(v,1000)+1
    return dict(set=k,sym=r.sym,ts=str(pd.to_datetime(r.ts,unit='ms')),taker=r.g,net=r.net,usd_beyond=float((p[x]*q[x]).sum()),trades_beyond=int(x.sum()),usd_minute=float((p[w]*q[w]).sum()),exit_slip_pct=100*(1-np.average(p[j][:n],weights=q[j][:n])/r.px) if len(j) else np.nan)
X=[]
for k in 'ab':
    r=get(k);r=r[r.lag==1].reset_index(drop=True);r['net']=net(r,k);rs=r.sample(frac=1,random_state=2)
    P=[rs.groupby('d').head(3).head(60),r.nlargest(15,'net')]+([rs[rs.m<'2020-02'].groupby('d').head(3).head(50)] if k=='b' else [])
    for lab,q in zip(('sample','best','before Feb 2020'),P):
        with ThreadPoolExecutor(4) as ex: z=pd.DataFrame([i for i in ex.map(one,[(k,u) for u in q.itertuples()]) if i])
        z['part']=lab;X.append(z)
z=pd.concat(X);z.to_csv(OUT+'trades_check.csv',index=False,float_format='%.5g');z=z[z.taker==0]
print(z.groupby(['set','part']).apply(lambda q:pd.Series(dict(n=len(q),under100=(q.usd_beyond<100).mean(),under1000=(q.usd_beyond<1000).mean(),median_beyond=q.usd_beyond.median(),exit_slip=q.exit_slip_pct.mean(),exit_slip_med=q.exit_slip_pct.median(),exit_none=q.exit_slip_pct.isna().mean()))).round(3).to_string())
