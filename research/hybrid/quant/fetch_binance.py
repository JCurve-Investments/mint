#!/usr/bin/env python3
"""HYB-D data: Binance Vision spot 1-minute klines (official bulk files, free), BTCUSDT 2019-01..2025-06 and
PAXGUSDT 2020-08..2025-06. Hard cut: nothing dated 2025-07-01 or later is ever kept (holdout locked).

Raw zips go to $QDATA/raw (default /home/user/qdata/raw, outside the repo). Output (outside the repo too, large):
  $QDATA/<SYM>_1m.parquet  columns: t (open time, UTC), o, h, l, c, v (base volume), tb (taker-buy base volume), n (trades)
Kline open time is the start of the minute; a bar is known at t + 1 minute.
"""
import os, io, sys, zipfile, time, urllib.request
import pandas as pd

QDATA = os.environ.get("QDATA", "/home/user/qdata")
RAW = os.path.join(QDATA, "raw")
BASE = "https://data.binance.vision/data/spot/monthly/klines/{s}/1m/{s}-1m-{m}.zip"
CUT = pd.Timestamp("2025-07-01", tz="UTC")


def months(a, b):
    p = pd.Period(a, "M")
    while p <= pd.Period(b, "M"):
        yield str(p)
        p += 1


def get(sym, m):
    os.makedirs(RAW, exist_ok=True)
    f = os.path.join(RAW, f"{sym}-1m-{m}.zip")
    if not os.path.exists(f):
        for k in range(4):
            try:
                urllib.request.urlretrieve(BASE.format(s=sym, m=m), f + ".part")
                os.replace(f + ".part", f)
                break
            except Exception as e:  # noqa: BLE001
                print("retry", sym, m, e, file=sys.stderr)
                time.sleep(2 ** k)
    with zipfile.ZipFile(f) as z:
        raw = z.read(z.namelist()[0])
    df = pd.read_csv(io.BytesIO(raw), header=None, usecols=[0, 1, 2, 3, 4, 5, 8, 9])
    df.columns = ["t", "o", "h", "l", "c", "v", "n", "tb"]
    if df["t"].iloc[0] > 1e14:  # files from 2025 are in microseconds
        df["t"] = df["t"] // 1000
    df["t"] = pd.to_datetime(df["t"], unit="ms", utc=True)
    return df


def build(sym, a, b):
    parts = [get(sym, m) for m in months(a, b)]
    df = pd.concat(parts).drop_duplicates("t").sort_values("t")
    df = df[df["t"] < CUT].reset_index(drop=True)
    for c in ("o", "h", "l", "c", "v", "tb"):
        df[c] = df[c].astype("float64")
    out = os.path.join(QDATA, f"{sym}_1m.parquet")
    df.to_parquet(out, index=False)
    print(sym, len(df), df["t"].min(), df["t"].max(), out)


if __name__ == "__main__":
    build("BTCUSDT", "2019-01", "2025-06")
    build("PAXGUSDT", "2020-08", "2025-06")
