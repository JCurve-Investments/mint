#!/usr/bin/env python3
"""Independent recheck: recompute outcomes from Binance SPOT klines (different file, plain loop) and the class means; confirm the holdout lock."""
import math, pandas as pd, numpy as np, os
W = os.environ.get("WM", "/tmp/mi1/why_moved"); H = os.path.dirname(os.path.abspath(__file__))
s = pd.read_parquet(f"{W}/spot_BTCUSDT.parquet").set_index("t"); e = pd.read_csv(f"{H}/out/btc_events.csv", index_col=0, parse_dates=True)
y = []
for t, r in e.iterrows():
    a, b = t + pd.Timedelta(minutes=65), t + pd.Timedelta(minutes=65 + 1440)
    y.append(math.copysign(1, r.z) * math.log(s.o.loc[b] / s.o.loc[a]) / (r.sig * math.sqrt(24)) if a in s.index and b in s.index else np.nan)
e["y2"] = y; print("corr perp vs spot outcome", e.y.corr(e.y2), "missing", e.y2.isna().sum())
print(e.groupby("THIN")[["y", "y2"]].mean(), e.groupby("INFO")[["y", "y2"]].mean(), e.groupby("FORCED")[["y", "y2"]].mean(), sep="\n")
g = pd.read_parquet(f"{W}/d_gld.parquet"); x = pd.read_csv(f"{H}/out/gold_events.csv", index_col=0, parse_dates=True); i = 200; d = x.index[i]; k = g.index.get_loc(d)
print("gold spot check", d.date(), x.fr.iloc[i], math.log(g.close.iloc[k + 5] / g.open.iloc[k + 1]))
for f in os.listdir(W):
    if f.endswith(".parquet") and f[:2] in ("sp", "pe", "me", "d_"): q = pd.read_parquet(f"{W}/{f}"); m = q.t.max() if "t" in q else q.index.max(); assert str(m) < "2025-07-01", f
print("no price row after 2025-06-30; last BTC exit", e.index.max() + pd.Timedelta("25h5min"))
