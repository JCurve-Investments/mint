"""Monthly files of daily perpetual prices with taker buy volume, Binance archive, to June 2025."""
import io, os, zipfile, requests, pandas as pd, concurrent.futures as cf
R = "/tmp/e8/raw"; p = pd.read_parquet(f"{R}/income/perp.parquet"); p["date"] = pd.to_datetime(p.date); m21 = [f[:-4] + "USDT" for f in os.listdir(f"{R}/early/metrics")]
g = p.sort_values("date").groupby("s"); n = g.size(); f90 = g.head(90).groupby("s").qv.sum(); ok = [s for s in f90.sort_values(ascending=False).index if n[s] >= 900 and s not in m21 and s not in ("BTCDOMUSDT", "DEFIUSDT", "USDCUSDT", "BLUEBIRDUSDT", "FOOTBALLUSDT")][:60]; S = ok + m21; print(len(S), ok)
J = [(s, str(t)) for s in S for t in pd.period_range(max(pd.Period("2020-01"), p[p.s == s].date.min().to_period("M")), min(pd.Period("2025-06"), p[p.s == s].date.max().to_period("M")), freq="M")]; ses = requests.Session()
def one(j):
    s, t = j
    for _ in range(3):
        try:
            r = ses.get(f"https://data.binance.vision/data/futures/um/monthly/klines/{s}/1d/{s}-1d-{t}.zip", timeout=30)
            if r.status_code == 404: return None
            z = zipfile.ZipFile(io.BytesIO(r.content)); a = pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str); a = a[a[0].str.isdigit()]; return pd.DataFrame(dict(s=s, date=pd.to_datetime(a[0].astype("int64"), unit="ms"), o=a[1].astype(float), h=a[2].astype(float), l=a[3].astype(float), c=a[4].astype(float), v=a[5].astype(float), tb=a[9].astype(float)))
        except Exception as e: err = e
    print("failed", j, err); return None
with cf.ThreadPoolExecutor(8) as ex: L = [x for x in ex.map(one, J) if x is not None]
x = pd.concat(L); x = x[x.date < "2025-07-01"].drop_duplicates(["s", "date"]); x.to_parquet(f"{R}/r153_risk/um1d.parquet"); print(len(J), "files asked", len(L), "read", x.s.nunique(), x.date.min(), x.date.max())
