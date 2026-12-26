"""Best bid and offer (bookTicker, May 2023 to March 2024) around a random sample of orders at contracts 1 to 100."""
from base import *
import pyarrow.csv as pc,pyarrow as pa
pa.set_cpu_count(1);R=pd.read_parquet(R3+'fs_o.parquet');e=R[(R.model=='E')&(R['size']==1000)].drop_duplicates(['sym','ts']);e=e[(e.m>='2023-06')&(e.m<='2024-03')&(e.frac>.99)];e['d']=pd.to_datetime(e.ts,unit='ms').dt.strftime('%Y-%m-%d');J=[g.iloc[0] for _,g in e.sample(frac=1,random_state=4).groupby(['d'])][:60];J=[x for x in J][:22];O=[]
for ev in J:
    b=fetch(f"{BASE}futures/um/daily/bookTicker/{ev.sym}/{ev.sym}-bookTicker-{ev.d}.zip")
    if b is None or len(b)>150e6: continue
    t=pc.read_csv(pa.BufferReader(rows(b)),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False),convert_options=pc.ConvertOptions(include_columns=['f1','f2','f3','f4','f5']));bp,bq,ap,aq,ms=[t[f'f{i}'].to_numpy() for i in(1,2,3,4,5)];o=np.argsort(ms,kind='stable');bp,bq,ap,aq,ms=[x[o] for x in(bp,bq,ap,aq,ms)];sp=ap/bp-1
    def at(x): return max(np.searchsorted(ms,x)-1,0)
    i=at(ev.ts-60000);a,z=np.searchsorted(ms,[ev.tf-500,ev.tf+30000]);k=at(ev.tx_x+1000 if 'tx_x' in ev else ev.tx+1000);O.append(dict(sym=ev.sym,d=ev.d,spread_before=1e4*np.median(sp[max(i-200,0):i+1]),spread_crash=1e4*np.median(sp[a:z]) if z>a else np.nan,spread_crash_max=1e4*sp[a:z].max() if z>a else np.nan,bid_size_crash=np.median((bp*bq)[a:z]) if z>a else np.nan,bid_size_before=np.median((bp*bq)[max(i-200,0):i+1]),spread_exit=1e4*sp[k],bid_vs_sale=1e4*(bp[k]/ev.px_x-1) if 'px_x' in ev else np.nan,below_bid_first_s=float((np.searchsorted(-0-bp[a:z],0)*0) if z>a else 0)))
o=pd.DataFrame(O).drop(columns='below_bid_first_s');print(o.round(1).to_string());print(o.select_dtypes('number').median().round(1).to_dict());json.dump(dict(n=len(o),median=o.select_dtypes('number').median().to_dict()),open(O3+'ticker.json','w'),indent=1)
