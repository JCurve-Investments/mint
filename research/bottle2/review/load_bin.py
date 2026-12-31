"""Binance aggregated trades -> one parquet. Columns after 2025 are in microseconds; m=True means the buyer was resting (aggressor SOLD)."""
import zipfile,glob,pandas as pd
o=[]
for f in sorted(glob.glob('/tmp/bk/review/bz/*.zip')):
    z=zipfile.ZipFile(f); d=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[1,2,5,6],names=['id','p','q','a','b','t','m','x'],low_memory=False)
    if str(d.p.iloc[0]).startswith('p'): d=d.iloc[1:]
    d=d.astype({'p':float,'q':float,'t':'int64'}); d['m']=d.m.astype(str).str.lower().eq('true')
    k=1000 if d.t.iloc[0]>1e14 else 1; d['t']=d.t//k; o.append(d)
d=pd.concat(o); d=d[d.t<pd.Timestamp('2025-07-01').value//10**6]; d['t']=pd.to_datetime(d.t,unit='ms').astype('datetime64[ms]'); d=d.sort_values('t',kind='stable').reset_index(drop=True); d.to_parquet('/tmp/bk/review/bin.parquet')
print(len(d),d.t.min(),d.t.max()); print((d.p*d.q).groupby(d.t.dt.year).agg(['sum','count']))
