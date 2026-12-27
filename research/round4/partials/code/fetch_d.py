"""Binance bookDepth, BTCUSDT perpetual: every 5th day Jan 2023 to Jun 2025 plus the 25 widest days. Keeps one row a minute with cumulated dollars at every listed distance."""
import io,os,zipfile,time,urllib.request,pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
D="/tmp/e8/raw/r4_partials/"; os.makedirs(D,exist_ok=True); U="https://data.binance.vision/data/futures/um/daily/bookDepth/BTCUSDT/BTCUSDT-bookDepth-%s.zip"
def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(u,timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
        except Exception: pass
        time.sleep(1+i)
m=pd.read_parquet("/tmp/e8/raw/trend/m_BTCUSDT.parquet",columns=["t","h","l"]); m=m[(m.t*60>=pd.Timestamp("2023-01-01").timestamp())&(m.t*60<pd.Timestamp("2025-07-01").timestamp())]; g=m.groupby(m.t//1440); w=np.log(g.h.max()/g.l.min()).nlargest(25).index
wide=[str(pd.Timestamp(int(x)*86400,unit="s").date()) for x in w]; days=sorted(set(str(x.date()) for x in pd.date_range("2023-01-01","2025-06-30",freq="5D"))|set(wide)); open(D+"wide.txt","w").write("\n".join(wide))
def one(d):
    b=get(U%d)
    if b is None: return None
    z=zipfile.ZipFile(io.BytesIO(b)); x=pd.read_csv(z.open(z.namelist()[0])); x["t"]=pd.to_datetime(x.timestamp).astype("datetime64[s]").astype("int64")//60; return x.pivot_table(index="t",columns="percentage",values="notional",aggfunc="mean")
with ThreadPoolExecutor(3) as p: r=[x for x in p.map(one,days) if x is not None]
r=pd.concat(r).sort_index(); r.columns=[f"p{c:g}" for c in r.columns]; assert r.index.max()*60<pd.Timestamp("2025-07-01").timestamp(); r.to_parquet(D+"depth.parquet"); print(len(days),"days",r.shape,list(r.columns)); print(r.describe().T)
