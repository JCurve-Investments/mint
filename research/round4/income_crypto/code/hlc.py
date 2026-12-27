import json,os,time,pandas as pd
from hlp import post
from concurrent.futures import ThreadPoolExecutor
O='/tmp/e8/raw/r4_income_crypto/'
U=[u['name'] for u in post(dict(type='meta'))['universe']];print(len(U))
def g(s):
    for k in range(8):
        try:
            j=post(dict(type='candleSnapshot',req=dict(coin=s,interval='1d',startTime=1682899200000,endTime=1751327999000)));return [(s,x['t'],float(x['o']),float(x['h']),float(x['l']),float(x['c']),float(x['v']),x['n']) for x in j if x['t']<1751328000000]
        except Exception as e: time.sleep(5+5*k)
    return []
R=[]
for s in U: R+=g(s);time.sleep(1.1)
d=pd.DataFrame(R,columns='s t o h l c v n'.split());assert d.t.max()<1751328000000;d.to_parquet(O+'hl_candles.parquet');print(d.s.nunique(),len(d))
x=(d.v*d.c).groupby(pd.to_datetime(d.t,unit='ms').dt.to_period('Q')).sum()/1e9;print(x.round(1).to_dict())
