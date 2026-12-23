#!/usr/bin/env python3
"""Does the open-interest label find real liquidations? Checked on Binance COIN-M BTCUSD_PERP liquidation snapshots
(the only free ones: 2023-06-25 .. 2024-10-14). Contemporaneous only, no forward return."""
import os, io, json, zipfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
import design as D, events as E
B = "https://data.binance.vision/data/futures/cm/daily/liquidationSnapshot/BTCUSD_PERP/BTCUSD_PERP-liquidationSnapshot-%s.zip"
b, h, _ = D.btc()
def g(d):
    try: x = urllib.request.urlopen(B % d, timeout=60).read()
    except Exception: return None
    with zipfile.ZipFile(io.BytesIO(x)) as z: q = pd.read_csv(z.open(z.namelist()[0]))
    return q
days = [d.date() for d in pd.date_range("2023-06-25", "2024-10-14")]
with ThreadPoolExecutor(6) as ex: P = list(ex.map(g, days))
print("files", sum(x is not None for x in P)); q = pd.concat([x for x in P if x is not None]).drop_duplicates(); print(q.columns.tolist(), len(q))
q["t"] = pd.to_datetime(q.time, unit="ms", utc=True).dt.floor("1h"); col = "accumulated_fill_quantity" if "accumulated_fill_quantity" in q else "original_quantity"
q["sell"] = q.side.str.upper().eq("SELL"); L = q.pivot_table(index="t", columns="sell", values=col, aggfunc="sum").fillna(0)
have = {d for d, x in zip(days, P) if x is not None}
e = b[[t.date() in have for t in b.index]].copy(); long_l, short_l = L.reindex(e.index).get(True), L.reindex(e.index).get(False)
e["liq"] = np.where(e.s < 0, long_l.fillna(0), short_l.fillna(0)) * 100  # contracts of 100 USD, liquidations in the move's direction
o = {}
for f in ("FORCED", "INFO", "THIN", "NOID"): o[f] = dict(n=int(e[f].sum()), median_usd=float(e.liq[e[f]].median()), mean_usd=float(e.liq[e[f]].mean()))
x = e[~e.FORCED]; o["not_FORCED"] = dict(n=len(x), median_usd=float(x.liq.median()), mean_usd=float(x.liq.mean())); o["spearman_liq_vs_doi"] = float(e.liq.corr(e.doi, method="spearman")); o["n"] = len(e)
hh = [t for t in L.index if t in h.index]; o["median_all_hours_with_liq_usd"] = float(L.sum(axis=1).median() * 100)
json.dump(o, open(f"{D.OUT}/forced_validation.json", "w"), indent=1); print(json.dumps(o, indent=1))
