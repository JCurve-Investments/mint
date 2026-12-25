import pandas as pd,numpy as np,json,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
O="/tmp/e8/raw/f109_deriv/"
f=pd.read_parquet(O+"deribit_usdc.parquet");f["y"]=pd.to_datetime(f.t,unit="s").dt.year
print((f.groupby(["s","y"]).f.mean().unstack()*24*36500).round(1));print(f.f.describe(percentiles=[.001,.01,.5,.99,.999]))
g=f.groupby("s").f;print("share of |funding| from top 1% hours",(g.apply(lambda x:x.abs().nlargest(len(x)//100).sum()/x.abs().sum())).round(2).to_dict())
W=pd.date_range("2022-03-01","2025-07-01",freq="150D");END=pd.Timestamp("2025-07-01")
def k(j):
    a=int(j[1].timestamp()*1000);z=int(min(j[1]+pd.Timedelta(days=150),END).timestamp()*1000)-1
    for _ in range(4):
        try:r=json.loads(urllib.request.urlopen(f"https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name={j[0]}_USDC-PERPETUAL&start_timestamp={a}&end_timestamp={z}&resolution=60",timeout=40).read())["result"];break
        except Exception as e:r=None;time.sleep(1)
    if not r or not r.get("ticks"):return None
    return pd.DataFrame(dict(s=j[0],t=[q//1000 for q in r["ticks"]],c=r["close"],h=r["high"],l=r["low"],v=r["cost"]))
with ThreadPoolExecutor(6) as ex:R=[x for x in ex.map(k,[(s,w) for s in f.s.unique() for w in W]) if x is not None]
c=pd.concat(R);c.to_parquet(O+"deribit_px.parquet");c["d"]=pd.to_datetime(c.t,unit="s").dt.normalize();q=c.groupby(["s","d"]).v.sum().unstack(0);print("median traded a day, $",q.groupby(q.index.year).median().round(0).T);print("rows",c.groupby("s").size().to_dict(),c.t.max())
