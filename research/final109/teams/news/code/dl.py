import io,zipfile,urllib.request,urllib.error,numpy as np,pandas as pd,os,time
from concurrent.futures import ThreadPoolExecutor
from panel import *
O,C,F=prices();x=pd.read_parquet(D+"scored.parquet");cnt=x.s.value_counts();U=[sym(c,O.columns) for c in cnt.index];U=[u for u in U if u][:72]+["BTCUSDT"]
J=[]
for u in U:
    i=O[u].dropna().index
    for p in pd.period_range(max(i[0],pd.Timestamp("2020-01-01")),min(i[-1],pd.Timestamp("2025-02-28")),freq="M"): J.append((u,str(p)))
def g(a):
    u,p=a
    for k in range(4):
        try: b=urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/monthly/klines/{u}/1h/{u}-1h-{p}.zip",timeout=40).read();break
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            time.sleep(2)
        except Exception: time.sleep(2)
    else: return None
    z=zipfile.ZipFile(io.BytesIO(b));d=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,1,4],dtype=str);d=d[d[0].str.isdigit()].astype(float);return pd.DataFrame(dict(s=u,t=d[0].values//1000,o=d[1].values,c=d[4].values))
print(len(J));t0=time.time()
with ThreadPoolExecutor(8) as ex_: L=list(ex_.map(g,J))
print("missing",sum(l is None for l in L),time.time()-t0);pd.concat([l for l in L if l is not None]).to_parquet(D+"h1.parquet")
