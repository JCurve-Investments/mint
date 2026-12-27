"""Trade-by-trade check of simulated fills (aggTrades). For resting orders: money that traded beyond the order in the fill minute, leaving out the first 2 seconds. For takers: price really paid 1 to 10 seconds after the simulated moment by market buys (entry) and market sells (exit), against the minute open used."""
import io,zipfile,urllib.request,urllib.error;from final import *;import pyarrow.csv as pc,pyarrow as pa,pyarrow.compute as pcm
from concurrent.futures import ThreadPoolExecutor
pa.set_cpu_count(1);TD=RUN+'tr/';os.makedirs(TD,exist_ok=True)
def one(r):
    d=pd.to_datetime(r.ts,unit='ms').strftime('%Y-%m-%d')
    if pd.to_datetime(r.tx,unit='ms').strftime('%Y-%m-%d')!=d: return None
    try:
        u=urllib.request.urlopen(f'https://data.binance.vision/data/futures/um/daily/aggTrades/{r.name}/{r.name}-aggTrades-{d}.zip',timeout=60)
        if int(u.headers['content-length'])>60e6: return None
        z=zipfile.ZipFile(io.BytesIO(u.read()))
    except Exception: return None
    raw=z.read(z.namelist()[0]);raw=raw if raw[:1].isdigit() else raw[raw.index(b'\n')+1:]
    t=pc.read_csv(pa.BufferReader(raw),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False),convert_options=pc.ConvertOptions(include_columns=['f1','f2','f5','f6']));del raw
    p=t['f1'].to_numpy();q=t['f2'].to_numpy();ms=t['f5'].to_numpy();bm=t['f6'].to_numpy(zero_copy_only=False).astype(bool)   # bm: buyer was the maker = market sell
    L=r.e;k=(ms>=r.ts+2000)&(ms<r.ts+60000)&(p<=L*.999);k0=(ms>=r.ts)&(ms<r.ts+60000)&(p<L)
    def px(t0,sell,usd=2000):
        k=np.flatnonzero((ms>=t0+1000)&(ms<t0+20000)&(bm==sell))
        if not len(k): return np.nan
        v=np.cumsum(p[k]*q[k]);n=np.searchsorted(v,usd)+1;return np.average(p[k][:n],weights=q[k][:n])
    a=px(r.ts+60000,False);b=px(r.tx,True);o=r.px/((1+r.late));   # minute open used at entry
    return dict(name=r.name,d=d,g=r.g,usd_beyond=float((p[k]*q[k]).sum()),usd_below=float((p[k0]*q[k0]).sum()),entry_slip=1e4*(a/o-1),exit_slip=1e4*(1-b/r.px),late=1e4*r.late,rest=1e4*r.raw)
O={}
for v,n in(('A0.08|br25live',45),('A0.05|br25live',45)):
    for lab,a,b in(('2021-23','2021-01','2023-12'),('final','2024-01','2025-06')):
        g=get(v,'half4h',a=a,b=b);g=g[g.rk>2];g['day']=g.ts//86400000;g=g.sample(frac=1,random_state=8).groupby('day').head(3).head(n)
        with ThreadPoolExecutor(3) as ex: x=pd.DataFrame([i for i in ex.map(one,[z for z in g.rename(columns={'name':'nm'}).assign(name=g.name)[['name','ts','tx','e','g','px','late','raw']].itertuples()]) if i])
        x.to_csv(TD+f'{v[:5]}_{lab}.csv',index=False);z=x[x.g==0]
        O[f'{v} {lab}']=dict(n=len(x),beyond_under_500=float((z.usd_beyond<500).mean()),beyond_under_5000=float((z.usd_beyond<5000).mean()),beyond_median=float(z.usd_beyond.median()),beyond_p10=float(z.usd_beyond.quantile(.1)),entry_slip_mean=float(x.entry_slip.mean()),entry_se=float(x.entry_slip.std()/len(x)**.5),entry_med=float(x.entry_slip.median()),exit_slip_mean=float(x.exit_slip.mean()),exit_med=float(x.exit_slip.median()),late_mean=float(x.late.mean()));print(v,lab,json.dumps(O[f'{v} {lab}'],default=float),flush=True)
json.dump(O,open(OUT+'trades_check.json','w'),indent=1)
