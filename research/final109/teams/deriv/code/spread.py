import json,urllib.request,time,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
S="ADA AVAX BNB BTC DOGE ETH LTC SOL XRP BCH".split();D=pd.to_datetime(["2024-12-11","2025-01-15","2025-02-12","2025-03-12","2025-04-16","2025-05-14","2025-06-11"])
def g(j):
    a=int((j[1]+pd.Timedelta(hours=12)).timestamp()*1000);o=[];z=a+12*3600*1000-1
    for _ in range(6):
        u=f"https://history.deribit.com/api/v2/public/get_last_trades_by_instrument_and_time?instrument_name={j[0]}_USDC-PERPETUAL&start_timestamp={a}&end_timestamp={z}&count=1000&sorting=asc"
        try:r=json.loads(urllib.request.urlopen(u,timeout=30).read())["result"]
        except Exception:break
        o+=r["trades"]
        if not r.get("has_more") or not r["trades"]:break
        a=r["trades"][-1]["timestamp"]+1
    return pd.DataFrame(dict(s=j[0],t=[x["timestamp"] for x in o],p=[x["price"] for x in o],d=[x["direction"] for x in o],a=[x["amount"] for x in o])) if o else None
with ThreadPoolExecutor(4) as ex:T=pd.concat([x for x in ex.map(g,[(s,d) for s in S for d in D]) if x is not None])
R=[]
for s,q in T.groupby("s"):
    q=q.sort_values("t",kind="stable");k=(q.d.values[1:]!=q.d.values[:-1])&(np.diff(q.t.values)<60000);b=np.where(q.d.values[1:]=="buy",1,-1);sp=(b*(q.p.values[1:]-q.p.values[:-1])/q.p.values[1:]*1e4/2)[k];R.append((s,len(q),k.sum(),np.mean(sp),np.median(sp),float((q.p*q.a).median())))
print("half spread, hundredths of a percent; fee .05% comes on top");print(pd.DataFrame(R,columns="coin trades pairs mean_bp median_bp median_trade_usd".split()).round(2))
