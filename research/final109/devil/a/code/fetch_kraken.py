"""Kraken Futures candles, each request ends before 1 July 2025. mark and spot (index) 5m; trade 1h."""
import json,time,sys,urllib.request,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
O="/tmp/e8/raw/f109_devil_a/";A=int(pd.Timestamp("2022-03-22").timestamp());END=int(pd.Timestamp("2025-07-01").timestamp())
C="ADA ALGO AVAX BCH BNB XBT DOGE DOT ETH LINK LTC NEAR SOL TRX UNI XRP".split()
def g(j):
    k,c,r,a,z=j
    for i in range(5):
        try:
            x=json.loads(urllib.request.urlopen(f"https://futures.kraken.com/api/charts/v1/{k}/PF_{c}USD/{r}?from={a}&to={z}",timeout=40).read())
            q=x["candles"];return pd.DataFrame(dict(k=k,s=c,t=[y["time"]//1000 for y in q],o=[float(y["open"]) for y in q],c=[float(y["close"]) for y in q],v=[float(y["volume"]) for y in q],more=x.get("more_candles")))
        except urllib.error.HTTPError as e:
            if e.code in(400,404):return None
            time.sleep(2*(i+1))
        except Exception:time.sleep(1+i)
    return pd.DataFrame(dict(k=[k],s=[c],t=[-a],o=0.,c=0.,v=0.,more=None))
J=[]
for c in C:
    for k,r,n in(("mark","5m",300*1500),("spot","5m",300*1500),("trade","1h",3600*1500)):J+=[(k,c,r,a,min(a+n,END)-1) for a in range(A,END,n)]
t=time.time()
with ThreadPoolExecutor(8) as ex:R=[x for x in ex.map(g,J) if x is not None and len(x)]
d=pd.concat(R);print("failed",(d.t<0).sum(),"more",d.more.astype(str).value_counts().to_dict(),d.t.max(),END);d=d[d.t>0].drop(columns="more");assert d.t.max()<END
d.to_parquet(O+"kraken.parquet");print(len(J),len(d),time.time()-t);print(d.groupby(["s","k"]).size().unstack())
