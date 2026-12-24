"""Fetch ETH option trades 21 Nov 2024 to 30 June 2025 from history.deribit.com, one parquet a day. Never asks for a time after 30 June 2025."""
import json,os,time,urllib.request,pandas as pd,sys
from concurrent.futures import ThreadPoolExecutor
D='/home/user/w/data/r2/runaway2/eth/'
def get(a,b):
    u=f'https://history.deribit.com/api/v2/public/get_last_trades_by_currency_and_time?currency=ETH&kind=option&count=1000&start_timestamp={a}&end_timestamp={b}&sorting=asc'
    for k in range(8):
        try: return json.loads(urllib.request.urlopen(u,timeout=30).read())['result']
        except Exception as e: time.sleep(1+k)
    raise RuntimeError(u)
def day(d):
    f=D+f'{d.date()}.parquet'
    if os.path.exists(f): return
    a=d.value//10**6;b=a+86400000-1;R={}
    while True:
        r=get(a,b)
        for t in r['trades']: R[t['trade_id']]=t
        if not r['has_more'] or not r['trades']: break
        a=max(t['timestamp'] for t in r['trades'])
        if len(r['trades'])>=1000 and r['trades'][0]['timestamp']==a: a+=1
    pd.DataFrame(list(R.values())).to_parquet(f)
days=list(pd.date_range('2024-11-21','2025-06-30'))
t=time.time()
with ThreadPoolExecutor(5) as ex: list(ex.map(day,days))
print('done',time.time()-t)
