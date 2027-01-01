import requests,pandas as pd
B="https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
def g(a,m):
    r=requests.get(B,params=dict(assets=a,metrics=m,start_time='2017-01-01',end_time='2025-06-30',page_size=10000),timeout=90).json()
    d=pd.DataFrame(r['data']); assert 'next_page_url' not in r or not r.get('next_page_url')
    d['date']=d.time.str[:10]; d=d.set_index('date'); return d[m.split(',')].astype(float)
b=g('btc','FlowInExNtv,FlowOutExNtv,AdrActCnt,HashRate,SplyCur,SplyExNtv')
t=g('usdt','SplyCur').rename(columns={'SplyCur':'usdt'}); c=g('usdc','SplyCur').rename(columns={'SplyCur':'usdc'})
d=b.join(t).join(c); assert d.index.max()<='2025-06-30'
d.to_csv('/home/user/solve/data/stat_dl/cm.csv'); print(d.tail(3),d.isna().sum())
