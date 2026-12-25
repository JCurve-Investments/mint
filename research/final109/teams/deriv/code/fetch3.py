import io,os,re,sys,time,zipfile,json,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd
RAW="/tmp/e8/raw";O=RAW+"/f109_deriv";V="https://data.binance.vision/data/";L_="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=";END=pd.Timestamp("2025-07-01")
def get(u):
    for k in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"curl/8"}),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code in(404,400):return None
            time.sleep(1+k)
        except Exception:time.sleep(1)
def raw(u):
    x=get(u)
    if x is None:return None
    z=zipfile.ZipFile(io.BytesIO(x));return z.open(z.namelist()[0])
def run(f,J,name):
    t=time.time()
    with ThreadPoolExecutor(8) as ex:r=[x for x in ex.map(f,J) if x is not None and len(x)]
    d=pd.concat(r,ignore_index=True);d.to_parquet(f"{O}/{name}.parquet",index=False);print(name,len(J),len(d),round(time.time()-t),"s",flush=True)
def names(p):return [x.split('/')[-2] for x in re.findall(r"<CommonPrefixes><Prefix>([^<]*)</Prefix>",get(L_+p).decode())]
def fund():
    S=[s for s in names("data/futures/um/monthly/fundingRate/") if s.endswith("BUSD") or s.endswith("USDC")];M=[str(p) for p in pd.period_range("2020-12","2025-06",freq="M")]
    def f(j):
        a=raw(f"{V}futures/um/monthly/fundingRate/{j[0]}/{j[0]}-fundingRate-{j[1]}.zip")
        if a is None:return None
        a=pd.read_csv(a);return pd.DataFrame(dict(s=j[0],t=a.iloc[:,0]//1000,f=a.iloc[:,-1]))
    run(f,[(s,m) for s in S for m in M],"fund_other")
def deri():
    S="ADA ALGO AVAX BCH BNB BTC DOGE DOT ETH LINK LTC NEAR SOL TRX UNI XRP".split();W=pd.date_range("2022-03-01","2025-07-01",freq="25D")
    def f(j):
        a=int(j[1].timestamp()*1000);z=int(min(j[1]+pd.Timedelta(days=25),END).timestamp()*1000)-1;x=get(f"https://www.deribit.com/api/v2/public/get_funding_rate_history?instrument_name={j[0]}_USDC-PERPETUAL&start_timestamp={a}&end_timestamp={z}")
        if x is None:return None
        r=json.loads(x).get("result");return pd.DataFrame(dict(s=j[0],t=[q["timestamp"]//1000 for q in r],f=[q["interest_1h"] for q in r])) if r else None
    run(f,[(s,w) for s in S for w in W],"deribit_usdc")
def cb():
    J=[]
    for s,a in(("BTC","2015-07-20"),("ETH","2016-05-18"),("LTC","2016-08-17")):
        J+=[(s,t) for t in pd.date_range(a,"2017-11-01",freq="3D")]
    def f(j):
        z=min(j[1]+pd.Timedelta(days=3),pd.Timestamp("2017-11-02"))-pd.Timedelta(seconds=1);x=get(f"https://api.exchange.coinbase.com/products/{j[0]}-USD/candles?granularity=900&start={j[1].isoformat()}Z&end={z.isoformat()}Z");time.sleep(.6)
        r=json.loads(x) if x else None;return pd.DataFrame(r,columns=["t","l","h","o","c","v"]).assign(s=j[0]) if r else None
    run(f,J,"coinbase15")
def eoh():
    D=[str(d)[:10] for d in pd.date_range("2023-05-01","2023-10-31")]
    def f(j):
        a=raw(f"{V}option/daily/EOHSummary/{j[0]}/{j[0]}-EOHSummary-{j[1]}.zip")
        return None if a is None else pd.read_csv(a,usecols=["date","hour","symbol","best_bid_price","best_ask_price","best_bid_qty","best_ask_qty","mark_price","mark_iv","delta"],na_values=["","0E-8"])
    run(f,[(s,d) for s in("BTCUSDT","ETHUSDT") for d in D],"eoh")
DC="BTC ETH SOL XRP DOGE ADA LINK AVAX LTC DOT BNB BCH ETC FIL".split()
def depth():
    D=[str(d)[:10] for d in pd.date_range("2023-01-01","2025-06-30")]
    def f(j):
        a=raw(f"{V}futures/um/daily/bookDepth/{j[0]}USDT/{j[0]}USDT-bookDepth-{j[1]}.zip")
        if a is None:return None
        a=pd.read_csv(a);a["m"]=a.timestamp.str[:15];g=a[a.percentage.abs().isin([1,5])].groupby(["m","percentage"]).notional.mean().unstack();g.columns=[f"p{int(c)}" for c in g];return g.astype("float32").reset_index().assign(s=j[0])
    run(f,[(s,d) for s in DC for d in D],"depth")
def oi():
    old=set();[old.update(pd.read_parquet(f,columns=["s"]).s.unique()) for f in(RAW+"/income/oi.parquet",RAW+"/r153_micro/oi_new.parquet")]
    P=pd.read_parquet(RAW+"/income/perp.parquet",columns=["s","date","qv"]);bad=r"^(?:USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI|USD1|XAUT|USTC|SUSD|USDE|DEFI|BTCDOM|BLUEBIRD|FOOTBALL)";P=P[(P.date>="2021-12-01")&~P.s.str.contains(bad)&~P.s.isin(old)&P.s.str.endswith("USDT")];g=P.groupby("s").agg(a=("date","min"),z=("date","max"),q=("qv","median"),n=("date","nunique"));g=g[g.n>=700].sort_values("q",ascending=False)[:60];print(len(old),len(g),list(g.index)[:60])
    def f(j):
        a=raw(f"{V}futures/um/daily/metrics/{j[0]}/{j[0]}-metrics-{j[1]}.zip")
        if a is None:return None
        a=pd.read_csv(a);a=a.iloc[-1:];return pd.DataFrame(dict(s=j[0],d=j[1],oi=pd.to_numeric(a.sum_open_interest,errors="coerce")))
    run(f,[(s,str(d)[:10]) for s in g.index for d in pd.date_range(g.a[s],min(g.z[s],END-pd.Timedelta(days=1)),freq="4D")],"oi60")
for a in sys.argv[1:]:globals()[a]()
