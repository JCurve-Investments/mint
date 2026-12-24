import json,urllib.request,time,datetime as dt,sys,os,threading,pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
END=1751328000; W='/tmp/w/d'; os.makedirs(W,exist_ok=True)
lock=threading.Lock(); nxt=[0.]
def g(u,gap=.0):
    for k in range(7):
        with lock:
            t=max(time.time(),nxt[0]); nxt[0]=t+gap
        time.sleep(max(0,t-time.time()))
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"research"}),timeout=30).read())
        except Exception as e:
            er=e; time.sleep(1.5*(k+1))
    print("FAIL",u,er,flush=True); return None
def book(s,a0):
    def one(a):
        r=g(f"https://futures.kraken.com/api/charts/v1/analytics/{s}/orderbook?interval=60&since={a}&to={min(a+86400,END)-60}",.12)
        if not r or not r["result"]["timestamp"]: return None
        r=r["result"]; d=r["data"]; return pd.DataFrame(dict(t=r["timestamp"],bid=d["bid"]["bestPrice"],ask=d["ask"]["bestPrice"],bl=d["bid"]["liquidity005"],al=d["ask"]["liquidity005"],b1=d["bid"]["slippage1k"],a1=d["ask"]["slippage1k"],more=r["more"]))
    with ThreadPoolExecutor(6) as ex: L=[x for x in ex.map(one,range(a0,END,86400)) if x is not None]
    x=pd.concat(L); print(s,"book",len(x),x.more.sum(),x.t.min(),x.t.max()); x.drop(columns="more").apply(pd.to_numeric,errors="coerce").to_parquet(f"{W}/book_{s}.parquet")
def cand(s,a0,b0,tt="trade"):
    def one(a):
        O=[]; b=min(a+86400,END); c=a
        while c<b:
            r=g(f"https://futures.kraken.com/api/charts/v1/{tt}/{s}/1m?from={c}&to={b-60}",.12)
            if not r or not r["candles"]: break
            q=[(x["time"]//1000,x["open"],x["high"],x["low"],x["close"],x["volume"]) for x in r["candles"]]; O+=q
            if not r.get("more_candles"): break
            c=q[-1][0]+60
        return O
    with ThreadPoolExecutor(6) as ex: L=sum(ex.map(one,range(a0,b0,86400)),[])
    x=pd.DataFrame(L,columns="t o h l c v".split()).apply(pd.to_numeric,errors="coerce").drop_duplicates("t"); assert x.t.max()<END; print(s,tt,len(x),x.t.min(),x.t.max(),flush=True); x.to_parquet(f"{W}/{tt}_{s}.parquet")
def cb(p):
    # 5 hours after 00:00 each day plus 2 minutes before
    def one(a):
        r=g(f"https://api.exchange.coinbase.com/products/{p}/candles?granularity=60&start={a-300}&end={a+294*60}",.13); return [(x[0],x[3],x[2],x[1],x[4],x[5]) for x in r] if isinstance(r,list) else []
    a0=int(dt.datetime(2020,7,1,tzinfo=dt.timezone.utc).timestamp())
    with ThreadPoolExecutor(6) as ex: L=sum(ex.map(one,range(a0,END,86400)),[])
    x=pd.DataFrame(L,columns="t o h l c v".split()).drop_duplicates("t").sort_values("t"); assert x.t.max()<END; print("cb",len(x)); x.to_parquet(f"{W}/cb_{p}.parquet")
U=lambda y,m,d=1:int(dt.datetime(y,m,d,tzinfo=dt.timezone.utc).timestamp())
if len(sys.argv)<3 and os.path.exists({"bookb":W+"/book_PF_XBTUSD.parquet","booke":W+"/book_PF_ETHUSD.parquet","pf":W+"/trade_PF_XBTUSD.parquet","pfe":W+"/trade_PF_ETHUSD.parquet","pi":W+"/trade_PI_XBTUSD.parquet","ix":W+"/spot_PF_XBTUSD.parquet","cb":W+"/x"}[sys.argv[1]]): sys.exit()
{"bookb":lambda:book("PF_XBTUSD",U(2023,1)),"booke":lambda:book("PF_ETHUSD",U(2023,1)),"pf":lambda:cand("PF_XBTUSD",U(2022,4),END),"pfe":lambda:cand("PF_ETHUSD",U(2023,1),END),"pi":lambda:cand("PI_XBTUSD",U(2020,7),U(2022,5)),"ix":lambda:cand("PF_XBTUSD",U(2022,4),END,"spot"),"cb":lambda:cb("BTC-USD")}[sys.argv[1]]()
