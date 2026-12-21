"""HYB-2 options: BTC price inputs from Binance Vision BTCUSDT spot 1-minute klines (RAW/binance/*.zip).
Output out/prices_daily.csv, one row per UTC day:
  o00          open at 00:00 (daily return r_t = o00[t+1]/o00[t] - 1, decided at 00:00 of t)
  rv5          sum of squared 5-minute log returns over the day (00:00-24:00)
  pk           Parkinson variance from the day's high/low
  o0730,o0800,o0805,o0900 and the same shifted -3h / +3h (placebo clocks): minute opens
  rvh05, rvh08, rvh11   realised variance (1-minute) of hours 05,08,11 UTC
"""
import os, glob, zipfile, io, math
import numpy as np, pandas as pd

RAW = os.environ.get("HYB2_RAW", "/tmp/hyb2/raw")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def load_1m():
    parts = []
    for fn in sorted(glob.glob(os.path.join(RAW, "binance", "BTCUSDT-1m-*.zip"))):
        with zipfile.ZipFile(fn) as z:
            x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4])
        x.columns = ["t", "o", "h", "l", "c"]
        if not np.issubdtype(x.t.dtype, np.number):  # header row in some files
            x = x[pd.to_numeric(x.t, errors="coerce").notna()].astype(float)
        t = x.t.astype("int64")
        t = np.where(t > 10**14, t // 1000, t)  # 2025+ files are in microseconds
        x.index = pd.to_datetime(t, unit="ms", utc=True)
        parts.append(x[["o", "h", "l", "c"]].astype(float))
    m = pd.concat(parts).sort_index()
    return m[~m.index.duplicated()]


def build():
    m = load_1m()
    day = m.index.floor("D")
    g = m.groupby(day)
    D = pd.DataFrame({"o00": g.o.first(), "hi": g.h.max(), "lo": g.l.min(), "n": g.o.size()})
    D["pk"] = (np.log(D.hi / D.lo) ** 2) / (4 * math.log(2))
    c5 = m.c.resample("5min").last().dropna()
    r5 = np.log(c5).diff()
    D["rv5"] = (r5 ** 2).groupby(r5.index.floor("D")).sum()
    o = m.o
    for sh, tag in ((0, ""), (-3, "_m3"), (3, "_p3")):
        for hhmm in ("07:30", "08:00", "08:05", "09:00"):
            off = pd.Timedelta(hours=int(hhmm[:2]) + sh, minutes=int(hhmm[3:]))
            D[f"o{hhmm.replace(':', '')}{tag}"] = o.reindex(D.index + off).values
    r1 = np.log(m.c).diff()
    for h in (5, 8, 11):
        sel = r1[r1.index.hour == h]
        D[f"rvh{h:02d}"] = (sel ** 2).groupby(sel.index.floor("D")).sum()
    D.index = D.index.strftime("%Y-%m-%d")
    D.index.name = "date"
    return D


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    D = build()
    D.to_csv(os.path.join(OUT, "prices_daily.csv"))
    print(D.index[0], D.index[-1], len(D), D.n.lt(1400).sum(), "short days")
