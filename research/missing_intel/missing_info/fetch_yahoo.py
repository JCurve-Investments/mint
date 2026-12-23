import json,urllib.request,time,sys,datetime as dt,pandas as pd
T="SPY QQQ IWM EFA EEM EWJ TLT IEF LQD HYG TIP UUP FXE FXY FXB FXA FXC USO UNG SLV DBA DBB DBE VNQ GLD ^GVZ ^VIX ^IRX ^OVX".split()
p1=int(dt.datetime(2002,1,1).timestamp()); p2=int(dt.datetime(2025,7,1,0,tzinfo=dt.timezone.utc).timestamp())
L={}
for s in T:
    r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{s.replace('^','%5E')}?period1={p1}&period2={p2}&interval=1d&events=div",headers={"User-Agent":"Mozilla/5.0"}),timeout=60))["chart"]["result"][0]
    d=pd.to_datetime(r["timestamp"],unit="s").normalize()
    for f,v in (("adj",r["indicators"]["adjclose"][0]["adjclose"]),("close",r["indicators"]["quote"][0]["close"])): L[(f,s)]=pd.Series(v,index=d).groupby(level=0).last()
    print(s,d[0].date(),d[-1].date(),len(d)); time.sleep(.5)
P=pd.DataFrame(L); P=P[P.index<"2025-07-01"]; P.to_pickle(sys.argv[1])
