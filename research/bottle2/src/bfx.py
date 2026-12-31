import requests,time,pandas as pd,sys
S=requests.Session(); END=1751328000000-1
def get(key,start,out):
    D=[]; t=start
    while t<END:
        r=S.get(f'https://api-pub.bitfinex.com/v2/candles/{key}/hist',params=dict(limit=10000,sort=1,start=t,end=END),timeout=60)
        if r.status_code==429: time.sleep(20); continue
        j=r.json()
        if not isinstance(j,list) or not j: print(key,str(j)[:150]); break
        D+=j; n=j[-1][0]+1
        if len(j)<2 or n<=t: break
        t=n; time.sleep(2.5)
        if len(j)<10000: break
    x=pd.DataFrame(D,columns=['t','o','c','h','l','v']); x['t']=pd.to_datetime(x.t,unit='ms'); x=x[x.t<'2025-07-01'].drop_duplicates('t'); x.to_parquet(f'/tmp/bk/bfx/{out}.parquet'); print(out,len(x),x.t.min(),x.t.max())
get('trade:1h:tXAUT:USD',1569888000000,'xaut'); get('trade:1D:fUSD:p2',1356998400000,'fusd_p2'); get('trade:1h:tPAXG:USD',1569888000000,'paxg_bfx')
