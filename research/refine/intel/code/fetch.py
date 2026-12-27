"""Downloads: hourly contracts and funding (Binance archive), DVOL (Deribit), depth samples. Nothing after 30 June 2025 is requested."""
import sys,os,io,zipfile,urllib.request,json,time,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
D="/tmp/e8/raw/refine_intel/"; os.makedirs(D,exist_ok=True); B="https://data.binance.vision/data/futures/um/"
def get(u,tries=4):
    for i in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"curl/8"}),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
        except Exception: pass
        time.sleep(1+i)
    raise RuntimeError(u)
def csv(b,**k):
    z=zipfile.ZipFile(io.BytesIO(b)); return pd.read_csv(z.open(z.namelist()[0]),**k)
OLD="BTC ETH BNB XRP ADA LTC LINK DOGE SOL".split(); NEW="BCH TRX ETC XLM EOS ATOM NEO ALGO DOT AVAX UNI AAVE FIL XMR DASH ZEC".split()
MO=[str(x) for x in pd.period_range("2019-09","2025-06",freq="M")]
def kl(a):
    s,m=a; b=get(f"{B}monthly/klines/{s}USDT/1h/{s}USDT-1h-{m}.zip")
    if b is None: return None
    d=csv(b,header=None,low_memory=False); d=d[pd.to_numeric(d[0],errors="coerce").notna()].iloc[:,[0,1,2,3,4,7]].astype(float); d.columns=list("tohlcq"); d["s"]=s; return d
def mk(a):
    s,m=a; b=get(f"{B}monthly/markPriceKlines/{s}USDT/1h/{s}USDT-1h-{m}.zip")
    if b is None: return None
    d=csv(b,header=None,low_memory=False); d=d[pd.to_numeric(d[0],errors="coerce").notna()].iloc[:,[0,2]].astype(float); d.columns=["t","mh"]; d["s"]=s; return d
def fu(a):
    s,m=a; b=get(f"{B}monthly/fundingRate/{s}USDT/{s}USDT-fundingRate-{m}.zip")
    if b is None: return None
    d=csv(b); return pd.DataFrame(dict(t=d.iloc[:,0].astype("int64"),f=d.iloc[:,-1].astype(float),s=s))
def dep(a):
    s,d=a; b=get(f"{B}daily/bookDepth/{s}USDT/{s}USDT-bookDepth-{d}.zip")
    if b is None: return None
    x=csv(b); x=x[x.percentage.abs()==1]; x["t"]=pd.to_datetime(x.timestamp).astype("datetime64[s]").astype("int64")//60; g=x.pivot_table(index="t",columns="percentage",values="notional",aggfunc="mean"); g.columns=["bid","ask"]; g=g.reset_index(); g["s"]=s; return g
if __name__=="__main__":
    k=sys.argv[1]
    if k=="kl":
        for nm,f in (("h1",kl),("fund",fu)):
            with ThreadPoolExecutor(8) as p: r=[x for x in p.map(f,[(s,m) for s in OLD+NEW for m in MO]) if x is not None]
            r=pd.concat(r); assert r.t.max()<1751328000000; r.to_parquet(D+nm+".parquet"); print(nm,r.groupby("s").t.agg(["min","size"]).to_string())
    if k=="mark":
        with ThreadPoolExecutor(8) as p: r=[x for x in p.map(mk,[(s,m) for s in OLD+NEW for m in MO]) if x is not None]
        r=pd.concat(r); assert r.t.max()<1751328000000; r.to_parquet(D+"mark.parquet"); print("mark",r.groupby("s").t.agg(["min","size"]).to_string())
    if k=="dvol":
        for c in ("BTC","ETH"):
            R=[]; e=1751324400000
            while True:
                j=json.loads(get(f"https://www.deribit.com/api/v2/public/get_volatility_index_data?currency={c}&start_timestamp=1609459200000&end_timestamp={e}&resolution=3600"))["result"]; x=j["data"]
                if not x: break
                R+=x; e=min(y[0] for y in x)-3600000
                if len(x)<2: break
            d=pd.DataFrame(R,columns=list("tohlc")).drop_duplicates("t").sort_values("t"); assert d.t.max()<1751328000000; d.to_parquet(D+f"dvol_{c}.parquet"); print(c,len(d),pd.to_datetime(d.t.min(),unit="ms"),d.c.describe())
    if k=="depth":
        import re
        days=[str(x.date()) for x in pd.date_range("2023-01-01","2025-06-30",freq="3D")]; rd=[x for x in open("/tmp/e8/raw/refine_cost/rel10.txt").read().split() if re.fullmatch(r"\d{4}-\d\d-\d\d",x)]; fo=[f"{x[:4]}-{x[4:6]}-{x[6:]}" for x in set(re.findall(r"monetary(20\d{6})a",open("/tmp/e8/raw/refine_cost/fomc.html").read()))]
        days=sorted(set(days)|{x for x in rd+fo if "2023-01-01"<=x<="2025-06-30"})
        for s in "BTC ETH SOL LINK LTC AVAX".split():
            with ThreadPoolExecutor(8) as p: r=[x for x in p.map(dep,[(s,d) for d in days]) if x is not None]
            r=pd.concat(r); r.to_parquet(D+f"depth_{s}.parquet"); print(s,len(r),r.t.nunique(),flush=True)
