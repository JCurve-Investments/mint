"""THREE-1 downloads, all months to June 2025 only. usage: fetch.py <raw folder> minutes|funding|perp"""
import io, os, sys, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
RAW = sys.argv[1]; OUT = f"{RAW}/t3"; os.makedirs(OUT, exist_ok=True); V = "https://data.binance.vision/data/"
MONTHS = [f"{y}-{m:02d}" for y in range(2019, 2026) for m in range(1, 13) if f"{y}-{m:02d}" <= "2025-06"]
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(u, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: pass
    return None
def table(u):
    b = get(u)
    if b is None: return None
    z = zipfile.ZipFile(io.BytesIO(b)); return pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str)
def minutes():
    def one(m):
        a = table(f"{V}spot/monthly/klines/BTCUSDT/1m/BTCUSDT-1m-{m}.zip"); a = a[a[0].str.isdigit()]; t = a[0].astype("int64"); t = t.where(t < 10 ** 14, t // 1000); return pd.DataFrame(dict(t=t // 60000, c=a[4].astype("float64")))
    with ThreadPoolExecutor(12) as ex: d = pd.concat(ex.map(one, MONTHS[9:])).drop_duplicates("t").sort_values("t"); d.to_parquet(f"{OUT}/btc1m.parquet", index=False); print(len(d))
def coins(): return sorted(pd.read_parquet(f"{RAW}/allcoins/coins.parquet", columns=["s"]).s.unique())
def funding():
    J = [(s, m) for s in coins() + ["BTCUSDT"] for m in MONTHS[12:]]
    def one(j):
        a = table(f"{V}futures/um/monthly/fundingRate/{j[0]}/{j[0]}-fundingRate-{j[1]}.zip")
        if a is None: return None
        a = a[a[0].str.isdigit()]; return pd.DataFrame(dict(s=j[0], t=a[0].astype("int64") // 1000, f=a[2].astype(float)))
    with ThreadPoolExecutor(64) as ex: r = [x for x in ex.map(one, J) if x is not None]
    d = pd.concat(r); d.to_parquet(f"{OUT}/funding.parquet", index=False); print(len(d), d.s.nunique())
def perp():
    J = [(s, m) for s in coins() + ["BTCUSDT"] for m in MONTHS[12:]]
    def one(j):
        a = table(f"{V}futures/um/monthly/klines/{j[0]}/1d/{j[0]}-1d-{j[1]}.zip")
        if a is None: return None
        a = a[a[0].str.isdigit()]; return pd.DataFrame(dict(s=j[0], date=pd.to_datetime(a[0].astype("int64"), unit="ms"), c=a[4].astype(float), qv=a[7].astype(float)))
    with ThreadPoolExecutor(64) as ex: r = [x for x in ex.map(one, J) if x is not None]
    d = pd.concat(r); d.to_parquet(f"{OUT}/perp.parquet", index=False); print(len(d), d.s.nunique())
globals()[sys.argv[2]]()
