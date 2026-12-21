#!/usr/bin/env python3
"""BRK-1 data: Binance Vision 1h klines (BTCUSDT, PAXGUSDT) and Yahoo GC=F daily 2000-2019.
Hard cut: nothing dated 2025-07-01 or later is kept. Output to $BDATA (default /home/user/bdata, outside the repo)."""
import io, json, os, sys, time, urllib.request, zipfile
import pandas as pd

BDATA = os.environ.get("BDATA", "/home/user/bdata")
CUT = pd.Timestamp("2025-07-01", tz="UTC")
URL = "https://data.binance.vision/data/spot/monthly/klines/{s}/1h/{s}-1h-{m}.zip"


def klines(sym, a, b):
    parts = []
    p = pd.Period(a, "M")
    while p <= pd.Period(b, "M"):
        for k in range(4):
            try:
                raw = urllib.request.urlopen(URL.format(s=sym, m=str(p)), timeout=60).read()
                break
            except Exception as e:  # noqa: BLE001
                print("retry", sym, p, e, file=sys.stderr); time.sleep(2 ** k)
        z = zipfile.ZipFile(io.BytesIO(raw))
        df = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 5])
        df.columns = ["t", "o", "h", "l", "c", "v"]
        df["t"] = df["t"].where(df["t"] < 1e14, df["t"] // 1000)
        parts.append(df); p += 1
    df = pd.concat(parts)
    df["t"] = pd.to_datetime(df["t"], unit="ms", utc=True)
    df = df[df.t < CUT].drop_duplicates("t").sort_values("t").reset_index(drop=True)
    df.to_parquet(f"{BDATA}/{sym}_1h.parquet", index=False)
    print(sym, len(df), df.t.min(), df.t.max())


def yahoo_gc():
    u = ("https://query1.finance.yahoo.com/v8/finance/chart/GC=F?period1=946684800&period2=1577836800"
         "&interval=1d")
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    j = json.load(urllib.request.urlopen(req, timeout=60))["chart"]["result"][0]
    df = pd.DataFrame({"t": pd.to_datetime(j["timestamp"], unit="s", utc=True),
                       "c": j["indicators"]["quote"][0]["close"]}).dropna()
    df = df[df.t < pd.Timestamp("2020-01-01", tz="UTC")]
    df.to_parquet(f"{BDATA}/GC_1d.parquet", index=False)
    print("GC", len(df), df.t.min(), df.t.max())


if __name__ == "__main__":
    os.makedirs(BDATA, exist_ok=True)
    yahoo_gc()
    klines("BTCUSDT", "2017-09", "2025-06")
    klines("PAXGUSDT", "2020-09", "2025-06")
