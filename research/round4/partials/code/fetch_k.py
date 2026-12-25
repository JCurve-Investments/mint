"""Kraken futures' own hourly order-book history for its Bitcoin contract: average price paid by orders of 1k to 1m dollars, money resting near the price. To 30 June 2025."""
import json,time,urllib.request,pandas as pd
END=pd.Timestamp("2025-07-01"); R={}
for a in("slippage","liquidity","spreads"):
    t=pd.Timestamp("2022-07-01"); F=[]
    while t<END:
        e=min(t+pd.Timedelta(days=60),END); u=f"https://futures.kraken.com/api/charts/v1/analytics/PF_XBTUSD/{a}?since={int(t.timestamp())}&to={int(e.timestamp())-1}&interval=3600"
        for i in range(4):
            try: j=json.loads(urllib.request.urlopen(u,timeout=40).read())["result"]; break
            except Exception as x: j=None; time.sleep(2+i)
        if j and j["timestamp"]:
            d=pd.DataFrame({f"{a}_{s}_{k}":pd.to_numeric(pd.Series(v),errors="coerce") for s in("bid","ask") for k,v in j["data"].get(s,{}).items()}); d.index=pd.to_datetime(j["timestamp"],unit="s"); F.append(d)
        t=e; time.sleep(.3)
    if F: R[a]=pd.concat(F); print(a,R[a].shape,R[a].index[0],R[a].index[-1],list(R[a].columns)); print(R[a].tail(1).T.to_string())
d=pd.concat([x[~x.index.duplicated()] for x in R.values()],axis=1); d=d[d.index<END]; assert d.index.max()<END; d.to_parquet("/tmp/e8/raw/r4_partials/kraken_book.parquet")
