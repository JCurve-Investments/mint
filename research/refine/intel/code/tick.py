"""Best bid and ask by minute on sample days (Binance bookTicker, May 2023 to March 2024)."""
import sys,os,zipfile,urllib.request,numpy as np,pandas as pd
D="/tmp/e8/raw/refine_intel/"; R=[]
J=[("BTC","2023-06-14"),("BTC","2023-08-17"),("BTC","2024-01-10")]+[(s,d) for s in ("LINK","LTC") for d in ("2023-06-14","2023-08-17","2024-01-10","2024-03-05","2024-02-13")]
for s,d in J:
    f=D+"tmp.zip"
    try: urllib.request.urlretrieve(f"https://data.binance.vision/data/futures/um/daily/bookTicker/{s}USDT/{s}USDT-bookTicker-{d}.zip",f)
    except Exception as e: print(s,d,e); continue
    z=zipfile.ZipFile(f); A=[]
    for q in pd.read_csv(z.open(z.namelist()[0]),usecols=["best_bid_price","best_bid_qty","best_ask_price","best_ask_qty","transaction_time"],chunksize=2_000_000):
        m=(q.best_ask_price+q.best_bid_price)/2; g=pd.DataFrame(dict(t=q.transaction_time//60000,sp=1e4*(q.best_ask_price-q.best_bid_price)/m,usd=m*np.minimum(q.best_bid_qty,q.best_ask_qty),n=1.)); A.append(g.groupby("t").agg(sp=("sp","sum"),mx=("sp","max"),usd=("usd","sum"),n=("n","sum")))
    A=pd.concat(A).groupby(level=0).agg(dict(sp="sum",mx="max",usd="sum",n="sum")); A["sp"]/=A.n; A["usd"]/=A.n; A["s"]=s; A["d"]=d; R.append(A.reset_index()); print(s,d,A.sp.mean().round(3),A.sp.max().round(2),A.usd.median().round(0),flush=True); os.remove(f); pd.concat(R).to_parquet(D+"tick.parquet")
