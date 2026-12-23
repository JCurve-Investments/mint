#!/usr/bin/env python3
"""MI-1 Track C raw data. Binance Vision only. Nothing dated 2025-07-01 or later is requested.
Output parquet in $WM (default /tmp/mi1/why_moved): spot_BTCUSDT, perp_BTCUSDT, spot_PAXGUSDT (1m) and metrics (5m)."""
import os, io, sys, time, zipfile, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
WM = os.environ.get("WM", "/tmp/mi1/why_moved")
CUT = pd.Timestamp("2025-07-01", tz="UTC")
B = "https://data.binance.vision/data/"

def grab(url):
    f = os.path.join(WM, "raw", url.rsplit("/", 1)[1] if "futures" not in url else "um_" + url.rsplit("/", 1)[1])
    if not os.path.exists(f):
        for k in range(5):
            try:
                b = urllib.request.urlopen(url, timeout=120).read(); break
            except urllib.error.HTTPError as e:
                if e.code == 404: return None
                time.sleep(2 ** k)
            except Exception: time.sleep(2 ** k)
        else: raise RuntimeError(url)
        open(f + ".part", "wb").write(b); os.replace(f + ".part", f)
    with zipfile.ZipFile(f) as z: return z.read(z.namelist()[0])

def kl(url):
    b = grab(url)
    if b is None: print("404", url); return None
    skip = 1 if b[:4] == b"open" else 0
    d = pd.read_csv(io.BytesIO(b), header=None, skiprows=skip, usecols=[0, 1, 2, 3, 4, 5, 9])
    d.columns = ["t", "o", "h", "l", "c", "v", "tb"]
    if d.t.iloc[0] > 1e14: d.t = d.t // 1000
    d.t = pd.to_datetime(d.t, unit="ms", utc=True)
    return d

def met(url):
    b = grab(url)
    if b is None: return None
    d = pd.read_csv(io.BytesIO(b)); d["t"] = pd.to_datetime(d.create_time, utc=True)
    return d[["t"] + [c for c in d.columns if c.startswith(("sum_open", "count_long", "sum_taker"))]]

def main():
    os.makedirs(os.path.join(WM, "raw"), exist_ok=True)
    M = lambda a: [str(p) for p in pd.period_range(a, "2025-06", freq="M")]
    jobs = {"spot_BTCUSDT": (kl, [B + f"spot/monthly/klines/BTCUSDT/1m/BTCUSDT-1m-{m}.zip" for m in M("2019-06")]),
            "perp_BTCUSDT": (kl, [B + f"futures/um/monthly/klines/BTCUSDT/1m/BTCUSDT-1m-{m}.zip" for m in M("2020-01")]),
            "spot_PAXGUSDT": (kl, [B + f"spot/monthly/klines/PAXGUSDT/1m/PAXGUSDT-1m-{m}.zip" for m in M("2020-08")]),
            "spot_EURUSDT": (kl, [B + f"spot/monthly/klines/EURUSDT/1m/EURUSDT-1m-{m}.zip" for m in M("2020-01")]),
            "metrics": (met, [B + f"futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-{d.date()}.zip" for d in pd.date_range("2020-09-01", "2025-06-30")])}
    for n, (f, urls) in jobs.items():
        if os.path.exists(os.path.join(WM, n + ".parquet")): continue
        with ThreadPoolExecutor(8) as ex: P = [x for x in ex.map(f, urls) if x is not None]
        d = pd.concat(P).drop_duplicates("t").sort_values("t"); d = d[d.t < CUT].reset_index(drop=True)
        d.to_parquet(os.path.join(WM, n + ".parquet"), index=False); print(n, len(d), d.t.min(), d.t.max(), flush=True)

if __name__ == "__main__": main()
