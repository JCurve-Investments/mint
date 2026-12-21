"""FG-1 X1: cross-venue BTC perp funding spread (Binance USD-M BTCUSDT vs Deribit BTC-PERPETUAL). Historical only.
Usage: python -I study_funding.py FUNDDIR OUTDIR
Implementation choices fixed here (prereg was silent): capital = one leg's notional N (each leg posted at 2x);
funding only (no venue-basis mark-to-market, no BTC-collateral exposure on Deribit, both disclosed as limitations).
"""
import sys, os, json
import numpy as np, pandas as pd

FD, OUT = sys.argv[1], sys.argv[2]
END = pd.Timestamp("2025-06-30"); EVAL0 = pd.Timestamp("2023-01-01")
b = pd.read_csv(os.path.join(FD, "binance_funding.csv")); d = pd.read_csv(os.path.join(FD, "deribit_funding.csv"))
b["date"] = pd.to_datetime(b["ts_ms"], unit="ms").dt.normalize(); d["date"] = pd.to_datetime(d["ts_ms"] - 1, unit="ms").dt.normalize()
fb = b.groupby("date")["rate"].sum(); fdr = d.groupby("date")["i1h"].sum()
n_h = d.groupby("date")["i1h"].count()
fdr = fdr[n_h >= 20]
tb = pd.read_csv(os.path.join(FD, "dtb3.csv"), index_col=0, parse_dates=True).iloc[:, 0]
tb = pd.to_numeric(tb, errors="coerce").ffill() / 100 / 365
D = pd.DataFrame({"fb": fb, "fd": fdr}).dropna()
D = D[D.index <= END]
D["tb"] = tb.reindex(D.index).ffill()
D["spr"] = D["fb"] - D["fd"]                       # >0: short Binance / long Deribit earns it
trail = D["spr"].rolling(7).mean() * 365
side = pd.Series(0.0, index=D.index); s = 0.0
for i, t in enumerate(D.index):
    x = trail.iloc[i]
    if np.isnan(x): side.iloc[i] = 0; continue
    if s == 0 and abs(x) > 0.10: s = float(np.sign(x))
    elif s != 0 and (abs(x) < 0.02 or np.sign(x) != s): s = 0.0
    side.iloc[i] = s
pos = side.shift(1).fillna(0)                      # decided at day close, earns next day's funding
cost = 0.002 * pos.diff().abs().fillna(0).clip(upper=1) + 0.002 * ((pos.diff().abs() == 2).astype(float))  # flip = exit + entry
gross = pos * D["spr"]
net = gross - cost                                 # idle cash earns 0 (prereg)
res = {}
rng = np.random.default_rng(7)


def block(n, b=21):
    k = int(np.ceil(n / b)); st = rng.integers(0, n - b + 1, size=k)
    return np.concatenate([np.arange(a, a + b) for a in st])[:n]


for name, a, z in [("eval_2023_25H1", EVAL0, END), ("disc_2020_22", pd.Timestamp("2020-01-08"), EVAL0 - pd.Timedelta(days=1))]:
    m = (D.index >= a) & (D.index <= z)
    x = (net[m] - D["tb"][m]).values
    bd = np.array([x[block(len(x))].mean() for _ in range(5000)])
    res[name] = dict(days=int(m.sum()), net_ann_pct=float(net[m].mean() * 365 * 100), tbill_ann_pct=float(D["tb"][m].mean() * 365 * 100),
                     excess_ann_pct=float(x.mean() * 365 * 100), p=float(np.mean(bd <= 0)),
                     time_in_trade=float((pos[m] != 0).mean()), trades=int((pos[m].diff().abs() > 0).sum()),
                     mean_abs_spread_ann_pct=float(D["spr"][m].abs().mean() * 365 * 100),
                     worst_day_spread_pct=float(D["spr"][m].min() * 100), best_day_spread_pct=float(D["spr"][m].max() * 100),
                     share_days_binance_higher=float((D["spr"][m] > 0).mean()))
res["X1_PASS"] = bool(res["eval_2023_25H1"]["p"] < 0.05 and res["eval_2023_25H1"]["excess_ann_pct"] > 0)
res["by_year"] = {str(y): float(v * 365 * 100) for y, v in net.groupby(net.index.year).mean().items()}
res["spread_by_year_ann_pct"] = {str(y): float(v * 365 * 100) for y, v in D["spr"].groupby(D.index.year).mean().items()}
json.dump(res, open(os.path.join(OUT, "fg1_funding_results.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
