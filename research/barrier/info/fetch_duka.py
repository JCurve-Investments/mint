"""Dukascopy gold ticks (Hugging Face copy), UTC; keeps only the last mid at or before 13:30:00 New York, and its spread, per day; 2016 to June 2025."""
import subprocess,json,os,time,pandas as pd,pyarrow.parquet as q
B='https://huggingface.co/datasets/Henrik404/dukascopy-ticks/resolve/main/data/XAUUSD/XAUUSD_'; O=[]; os.makedirs('/tmp/binfo/dk',exist_ok=True)
for m in pd.period_range('2016-01','2025-06',freq='M').astype(str):
    t='/tmp/binfo/dk/x.parquet'; 
    for k in range(5):
        if subprocess.run(['curl','-sfL','-m','90','-o',t,B+m+'.parquet']).returncode==0: break
        time.sleep(4)
    else: print('FAIL',m,flush=True); continue
    d=q.read_table(t).to_pandas(); d=d[d.timestamp<'2025-07-01']; ts=pd.DatetimeIndex(d.timestamp); ts=ts.tz_localize('UTC') if ts.tz is None else ts; n=ts.tz_convert('America/New_York').tz_localize(None); mid=(d.ask+d.bid).values/2000; d=pd.DataFrame(dict(n=n,mid=mid,sp=(d.ask-d.bid).values/mid*10)); mi=d.n.dt.hour*60+d.n.dt.minute; d=d[(mi>=805)&(mi<810)]; g=d.groupby(d.n.dt.normalize()).last(); O.append(g[['mid','sp']]); pd.concat(O).to_parquet('/tmp/binfo/duka_part.parquet')
x=pd.concat(O); x.to_parquet('/tmp/binfo/duka_gold.parquet'); print(len(x),x.index[0],x.index[-1],x.sp.median())
