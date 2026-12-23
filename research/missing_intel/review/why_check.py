#!/usr/bin/env python3
"""Track C: recompute headline classes from the published event rows; test the validity of the BTC information label."""
import os, json, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); W = "/tmp/mi1/why_moved/"; O = {}
b = pd.read_csv(H + "/../why_moved/out/btc_events.csv", index_col=0, parse_dates=[0]); g = pd.read_csv(H + "/../why_moved/out/gold_events.csv", index_col=0, parse_dates=[0])
p = pd.read_parquet(W + "spot_BTCUSDT.parquet", columns=["t", "c"]).set_index("t").c.reindex  # own outcome from spot closes
t0 = b.index + pd.Timedelta("1h4min"); r = np.log(p(t0 + pd.Timedelta("24h"), method="ffill").values / p(t0, method="ffill").values); b["y2"] = b.s * r / (b.sig * 24 ** .5)
O["y_corr"] = float(b.y2.corr(b.y)); print(O)
C = lambda e: [c for c in e if c.startswith("C_")]
def reg(e, F, y="y2", n=4000, bl=5):
    e = e[np.isfinite(e[y])]; X = e[C(e)].astype(float); X = ((X - X.mean()) / X.std().replace(0, 1)).fillna(0); X = np.c_[e[F].astype(float), np.ones(len(e)), X]; Y = e[y].values
    f = lambda i: np.linalg.lstsq(X[i], Y[i], rcond=None)[0][0]; rg = np.random.default_rng(5); k = -(-len(Y) // bl)
    m = [f((rg.integers(0, len(Y) - bl + 1, k)[:, None] + np.arange(bl)).ravel()[:len(Y)]) for _ in range(n)]
    return dict(n=len(e), cls=int(e[F[0]].sum()), coef=round(float(f(slice(None))), 3), ci90=[round(float(v), 3) for v in np.quantile(m, [.05, .95])], p_neg=float(np.mean(np.array(m) >= 0)), p_pos=float(np.mean(np.array(m) <= 0)))
e = b[b.hasoi].copy()
for k, F in (("B1", ["INFO", "FORCED", "THIN"]), ("B2", ["FORCED", "INFO", "THIN"]), ("B3", ["THIN", "INFO", "FORCED"])): O[k] = reg(e, F)
for k, F in (("G1", ["INFO", "FLOW"]), ("G2", ["FLOW", "INFO"])): O[k] = reg(g, F, "y")
# is EURUSDT the euro? spot FX is shut from Friday 21:00/22:00 to Sunday 21:00/22:00 UTC
i = b.index; shut = ((i.dayofweek == 4) & (i.hour >= 22)) | (i.dayofweek == 5) | ((i.dayofweek == 6) & (i.hour < 21)); m = b.MACRO & ~b.SCHED
O["MACRO_only"] = int(m.sum()); O["MACRO_only_while_FX_shut"] = int((m & shut).sum()); O["all_moves_FX_shut_share"] = float(shut.mean()); O["MACRO_down_share"] = float((b.s[m] < 0).mean())
# EURUSDT also carries the USDT premium: does it move with BTC in general, and more when FX is shut?
eu = pd.read_parquet(W + "spot_EURUSDT.parquet", columns=["t", "c"]).set_index("t").c.resample("1h").last(); bt = pd.read_parquet(W + "spot_BTCUSDT.parquet", columns=["t", "c"]).set_index("t").c.resample("1h").last()
d = pd.DataFrame(dict(e=np.log(eu).diff(), b=np.log(bt).diff())).dropna(); j = d.index; s = ((j.dayofweek == 5) | ((j.dayofweek == 6) & (j.hour < 21))); O["EURUSDT_BTC_hourly_corr"] = dict(fx_open=float(d[~s].corr().iloc[0, 1]), fx_shut=float(d[s].corr().iloc[0, 1])); O["EURUSDT_hourly_sd_bp"] = dict(fx_open=float(1e4 * d.e[~s].std()), fx_shut=float(1e4 * d.e[s].std()))
big = d.index.isin(b.index); O["corr_on_large_moves"] = dict(open=float(d[big & ~s].corr().iloc[0, 1]), shut=float(d[big & s].corr().iloc[0, 1]), n_shut=int((big & s).sum()))
x = e.copy(); x["INFO"] = x.SCHED | (x.MACRO & ~shut[b.hasoi.values]); O["B1_drop_weekend_macro"] = reg(x, ["INFO", "FORCED", "THIN"])
x["INFO"] = x.SCHED; O["B1_scheduled_only"] = reg(x, ["INFO", "FORCED", "THIN"]); q = b.y2[b.SCHED]; O["SCHED_mean"] = [int(q.count()), float(q.mean()), float(q.std() / len(q) ** .5)]
q = b.y2[m]; O["MACRO_mean"] = [int(q.count()), float(q.mean()), float(q.std() / len(q) ** .5)]
O["THIN_relv_median_multiple"] = float(np.exp(b.relv[b.THIN]).median()); O["sd_y"] = float(b.y2.std())
O["forced_in_THIN"] = int((b.FORCED & b.THIN).sum())
json.dump(O, open(H + "/why_check.json", "w"), indent=1); print(json.dumps(O, indent=1))
