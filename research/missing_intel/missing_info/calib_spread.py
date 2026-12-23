#!/usr/bin/env python3
"""Effective half-spread in volatility points from the 2024-11..2025-06 Deribit tape: for each instrument-hour with both
taker-buy and taker-sell prints, (mean buy iv - mean sell iv)/2. Outright prints only. argv[1] = folder of parquet files."""
import sys, glob, numpy as np, pandas as pd
c = ["timestamp", "iv", "instrument_name", "index_price", "direction", "block_trade_id", "combo_id", "liquidation"]
d = pd.concat([pd.read_parquet(f).reindex(columns=c) for f in glob.glob(sys.argv[1] + "/*.parquet")])
d = d[d.block_trade_id.isna() & d.combo_id.isna() & d.liquidation.isna()]
assert d.timestamp.max() < 1751328000000
n = d.instrument_name.str.split("-", expand=True); d["K"] = n[2].astype(float); d["cp"] = n[3]
d["dte"] = (pd.to_datetime(n[1], format="%d%b%y").astype("int64") / {"ns":1e6,"us":1e3,"ms":1,"s":1e-3}[pd.to_datetime(n[1].iloc[:2], format="%d%b%y").dt.unit] + 8 * 3.6e6 - d.timestamp) / 8.64e7
d = d[(d.dte > 20) & (d.dte < 40)]; d["hr"] = d.timestamp // 3600000; d["m"] = np.log(d.K / d.index_price)
g = d.groupby(["instrument_name", "hr", "direction"]).agg(iv=("iv", "mean"), m=("m", "mean")).unstack("direction").dropna()
hs = (g[("iv", "buy")] - g[("iv", "sell")]) / 2; m = g[("m", "buy")]
for lab, k in (("ATM |m|<5%", m.abs() < .05), ("wing 15-35%", (m.abs() > .15) & (m.abs() < .35))):
    x = hs[k]; print(lab, "n", len(x), "mean half-spread", round(x.mean(), 2), "median", round(x.median(), 2), "p75", round(x.quantile(.75), 2))
