"""GRAND-1: rebuild the two price files the DRAWDOWN-1 bench needs from raw candles (they were not kept). Coinbase hours to Aug 2017, Binance hours after. Gold = GLD with its .4% fee added back, because the bench charges the fee itself."""
import json, os, numpy as np, pandas as pd
R = "/tmp/e8/raw/"; END = pd.Timestamp("2025-07-01"); D = pd.Timedelta(days=1)
a = pd.DataFrame(json.load(open(R + "cb.json")), columns=["t", "l", "h", "o", "c", "v"]).drop_duplicates("t").set_index("t").sort_index(); a.index = pd.to_datetime(a.index, unit="s") + pd.Timedelta(hours=1)   # close of the hour = price at the next mark
b = pd.read_parquet(R + "p226/news/btc1h.parquet").c; b.index = b.index + pd.Timedelta(hours=1); p = pd.concat([a.c[a.index < b.index[0]], b]).astype(float); p = p[p.index <= END]
g6 = pd.date_range("2015-07-21", END, freq="6h"); q = p.reindex(p.index.union(g6)).ffill().reindex(g6); q.to_frame("px").to_parquet(R + "dd/btc6.parquet")
g = pd.read_csv(R + "b1/GLD.csv", index_col=0, parse_dates=True); c = g[[x for x in g.columns if x.lower() in ("c", "close", "adj", "px")][0]].dropna(); c.index = pd.to_datetime(c.index).normalize(); c = c[c.index < END]; c = c * np.exp(.004 * (c.index - c.index[0]).days / 365)
t = pd.read_csv(R + "t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; t = pd.to_numeric(t, errors="coerce").ffill() / 36500 - .0025 / 365
d = pd.date_range("2014-06-01", "2025-06-30"); o = pd.DataFrame(dict(px=c.reindex(d).ffill(), dec=pd.Series(d.isin(c.index), d), ir=t.reindex(d).ffill())); o.index = o.index + D; o.to_parquet(R + "dd/gold_day.parquet"); print(q.isna().sum(), q.iloc[[0, -1]], o.tail(2))
