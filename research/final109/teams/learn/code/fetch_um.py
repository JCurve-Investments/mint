"""Perpetual contracts never used for POKER-TRUE: Binance archive, daily bars with the buyers' share, months to June 2025 only."""
import io,zipfile,requests,pandas as pd,concurrent.futures as cf,os,time
R="/tmp/e8/raw/"; p=pd.read_parquet(R+"income/perp.parquet",columns=["s","date","qv"]); p=p[p.date<"2025-07-01"]
seen=set(pd.read_parquet(R+"r153_risk/um1d.parquet",columns=["s"]).s)|{f[:-4]+"USDT" for f in os.listdir(R+"early/metrics")}|{"BTCUSDT"}
g=p[~p.s.isin(seen)].groupby("s").agg(a=("date","min"),z=("date","max"),n=("date","size"),q=("qv","median")); g=g[(g.n>=300)&(g.q>2e6)]; print(len(seen),len(g),g.n.sum()/30)
J=[(s,str(m)) for s,r in g.iterrows() for m in pd.period_range(r.a,min(r.z,pd.Timestamp("2025-06-30")),freq="M")]
S=requests.Session(); S.mount("https://",requests.adapters.HTTPAdapter(pool_maxsize=8))
def one(a):
    s,m=a
    for k in range(3):
        try:
            r=S.get(f"https://data.binance.vision/data/futures/um/monthly/klines/{s}/1d/{s}-1d-{m}.zip",timeout=25)
            if r.status_code==404: return None
            t=zipfile.ZipFile(io.BytesIO(r.content)); d=pd.read_csv(t.open(t.namelist()[0]),header=None); d=d[pd.to_numeric(d[0],errors="coerce").notna()].astype(float); return pd.DataFrame(dict(s=s,date=pd.to_datetime(d[0],unit="ms"),o=d[1],h=d[2],l=d[3],c=d[4],v=d[5],q=d[7],tb=d[9]))
        except Exception: time.sleep(1+k)
if __name__=="__main__":
    print(len(J),"files"); t=time.time()
    with cf.ThreadPoolExecutor(8) as ex: D=[d for d in ex.map(one,J) if d is not None]
    A=pd.concat(D).drop_duplicates(["s","date"]); A=A[A.date<"2025-07-01"]; A.to_parquet(R+"f109_learn/um_new.parquet"); print(A.s.nunique(),len(A),A.date.min(),A.date.max(),time.time()-t)
