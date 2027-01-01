import json,numpy as np,pandas as pd
d=pd.read_json('/tmp/g7/old/x.jsonl',lines=True,convert_dates=False,chunksize=1000000); L=[]
for c in d:
    c=c[c.Date<'2013']; L.append(c)
    if len(c)<1000: break
d=pd.concat(L); d.index=pd.to_datetime(d.Date,format='%Y.%m.%d %H:%M'); d=d[['Open','High','Low','Close']]; d.columns=list('ohlc'); d=d[~d.index.duplicated()].sort_index(); d.to_parquet('/tmp/g7/old/raw.parquet'); print(len(d),d.index[0],d.index[-1])
