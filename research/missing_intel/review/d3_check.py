#!/usr/bin/env python3
"""Independent recomputation of D3 plus look-ahead and information-set attacks. Own implied vol, own target (1-min spot -> 5-min RV)."""
import os, io, json, subprocess, glob
import numpy as np, pandas as pd
from scipy.stats import norm, spearmanr
HERE = os.path.dirname(os.path.abspath(__file__)); R = "/tmp/mi1/missing_info/"; H = 3600000; YR = 365 * 24 * H; O = {}
def show(p): return pd.read_csv(io.BytesIO(subprocess.run(["git", "-C", HERE, "show", "origin/claude/project-thread-oy4oqu:" + p], capture_output=True, check=True).stdout), parse_dates=["date"])
o = pd.read_parquet(R + "BTC_daily.parquet"); q = o.name.str.split("-", expand=True); o["K"] = q[2].astype(float); o["cp"] = q[3]
o["exp"] = pd.to_datetime(q[1], format="%d%b%y").values.astype("datetime64[ms]").astype("int64") + 8 * H; o["d"] = pd.to_datetime(o.key); o["d0"] = o.d.values.astype("datetime64[ms]").astype("int64")
O["timing"] = dict(max_candle_start_minus_day_start_h=float(((o.t - o.d0) / H).max()), min=float(((o.t - o.d0) / H).min()), hours_to_expiry_from_day_start=((o.exp - o.d0) / H).groupby(o.d).first().value_counts().to_dict())
# does the chart tick mark the candle START? compare with the raw tape
S = pd.read_parquet(R + "BTC_1h.parquet").drop_duplicates("t").set_index("t").c
tape = []
for f in sorted(glob.glob(R + "tape/trades/2025-0[1-5]-1*.parquet")):
    x = pd.read_parquet(f); tape.append(x)
x = pd.concat(tape); O["tape_cols"] = list(x.columns); tc = next(c for c in x.columns if "time" in c); ts = pd.to_numeric(x[tc]) if np.issubdtype(x[tc].dtype, np.number) else x[tc].astype("int64") // 10 ** 6
x = x.assign(ts=ts.values); pc = next(c for c in ("price", "p") if c in x); x["h"] = x.ts // H * H; last = x.sort_values("ts").groupby(["instrument_name", "h"])[pc].last()
m = o[["name", "t", "c"]]; a = last.reindex(pd.MultiIndex.from_frame(m[["name", "t"]])).values; b = last.reindex(pd.MultiIndex.from_arrays([m.name, m.t - H])).values
O["tick_is_candle_start"] = dict(match_if_start=float(np.mean(np.isclose(a, m.c)[np.isfinite(a)])), n=int(np.isfinite(a).sum()), match_if_end=float(np.mean(np.isclose(b, m.c)[np.isfinite(b)])))
# own implied vol, Newton-free bisection
def price(F, K, T, v, call): s = v * np.sqrt(T); d = (np.log(F / K) + s * s / 2) / s; c = F * norm.cdf(d) - K * norm.cdf(d - s); return np.where(call, c, c - F + K)
o["S"] = S.reindex(o.t).values; o["T"] = (o.exp - o.t - H) / YR; P = (o.c * o.S).values; F, K, T, C = o.S.values, o.K.values, o["T"].values, (o.cp == "C").values
lo, hi = np.full(len(o), .02), np.full(len(o), 6.)
good = (P > price(F, K, T, lo, C)) & (P < price(F, K, T, hi, C))
for _ in range(45): mid = (lo + hi) / 2; u = price(F, K, T, mid, C) < P; lo = np.where(u, mid, lo); hi = np.where(u, hi, mid)
o["iv"] = np.where(good, mid, np.nan)
def daily(z):
    z = z[z.iv.notna()].sort_values(["d", "iv"]); g = z.groupby("d"); cw = g.v.cumsum(); tot = g.v.transform("sum"); return z[cw >= tot / 2].groupby("d").iv.first()
IV = {"all": daily(o), "stop23": daily(o[o.t < o.d0 - H]), "stop21": daily(o[o.t < o.d0 - 3 * H])}
# own realised variance from 1-minute spot, and same-evening variance (known at 00:00)
p = pd.read_parquet("/tmp/mi1/why_moved/spot_BTCUSDT.parquet", columns=["t", "c"]).set_index("t").c; p5 = np.log(p.resample("5min").last().ffill()); r2 = p5.diff() ** 2; r2.index = r2.index.tz_localize(None) if r2.index.tz else r2.index
day = r2.index.normalize(); own = r2.groupby(day).sum(); hr = r2.index.hour
ev = {k: r2[hr >= 24 - k].groupby(day[hr >= 24 - k]).sum() * 24 / k for k in (1, 3, 6, 12)}
rv = show("research/v3vol/data/btc_rv_daily.csv").set_index("date").rv.asfreq("D"); O["target_corr_own_vs_track"] = float(np.corrcoef(np.log(own.reindex(rv.index)[rv.index >= "2020"]).values, np.log(rv[rv.index >= "2020"]).values)[0, 1]) if own.reindex(rv.index)[rv.index >= "2020"].notna().all() else "gaps"
g = show("research/v3/vol/out/forecasts_btc.csv"); g = g[g.model == "B2_range_har"].set_index("date").vol_1d
L = np.log(rv); D = pd.DataFrame(dict(y=L, l1=L.shift(1), l5=np.log(rv.rolling(5).mean()).shift(1), l22=np.log(rv.rolling(22).mean()).shift(1), har=np.log(g ** 2 / 365)))
for k, n in ((5, "sat"), (6, "sun"), (0, "mon")): D[n] = (D.index.dayofweek == k) * 1.
for k, v in IV.items(): D["iv_" + k] = 2 * np.log(v)
for k, v in ev.items(): D[f"ev{k}"] = np.log(v.clip(lower=1e-7)).shift(1)
D["hte"] = np.log(((o.exp - o.d0) / H).groupby(o.d).first())
sys_path = __import__("sys").path; sys_path.insert(0, HERE + "/../../timemachine/data"); import pit
for n_ in ("e_fomc_release", "e_cpi_release", "e_nfp_release"): D[n_] = D.index.isin(pd.to_datetime([x["t"][:10] for x in pit.series(n_)])) * 1.
D = D[(D.index >= "2020-06-01") & (D.index <= "2025-06-30")]; full = D.dropna(); O["rows"] = [len(full), str(full.index[0].date())]
def wf(cols, D, start=250):
    Z = np.c_[np.ones(len(D)), D[cols].values]; y = D.y.values; h = np.full(len(D), np.nan)
    for i in range(start, len(D)):
        b = np.linalg.lstsq(Z[:i], y[:i], rcond=None)[0]; h[i] = np.exp(Z[i] @ b) * np.exp(y[:i]).sum() / np.exp(Z[:i] @ b).sum()
    return h
def boot(x, b=20, n=5000):
    x = np.asarray(x); r = np.random.default_rng(7); k = -(-len(x) // b); s = r.integers(0, len(x) - b + 1, (n, k)); m = x[(s[:, :, None] + np.arange(b)).reshape(n, -1)[:, :len(x)]].mean(1)
    return dict(n=len(x), est=round(float(x.mean()), 4), ci90=[round(float(v), 4) for v in np.quantile(m, [.05, .95])], p=float((1 + (m <= 0).sum()) / (n + 1)))
B0 = ["l1", "l5", "l22", "har", "sat", "sun", "mon"]; E_ = ["ev1", "ev3", "ev6", "ev12"]; CAL = ["e_fomc_release", "e_cpi_release", "e_nfp_release"]
M = {"M0": B0, "M1": B0 + ["iv_all"], "M1_stop23": B0 + ["iv_stop23"], "M1_stop21": B0 + ["iv_stop21"], "M0_evening": B0 + E_, "M1_evening": B0 + E_ + ["iv_all"], "M1_evening_stop23": B0 + E_ + ["iv_stop23"], "M0_cal": B0 + E_ + CAL, "M1_cal": B0 + E_ + CAL + ["iv_all"], "M0_hte": B0 + ["hte"], "M1_hte": B0 + ["iv_all", "hte"]}
y = np.exp(full.y.values); Q = {k: (lambda h: np.log(h) + y / h)(wf(c, full)) for k, c in M.items()}; a = (np.arange(len(full)) >= 250) & (full.index <= "2024-11-20")
for n, u, v in (("registered M0-M1", "M0", "M1"), ("block60", "M0", "M1"), ("options stop 23:00", "M0", "M1_stop23"), ("options stop 21:00", "M0", "M1_stop21"), ("evening RV alone", "M0", "M0_evening"), ("option price on top of evening RV", "M0_evening", "M1_evening"), ("same, options stop 23:00", "M0_evening", "M1_evening_stop23"), ("release calendar on top of evening RV", "M0_evening", "M0_cal"), ("option price on top of evening RV and calendar", "M0_cal", "M1_cal"), ("expiry length in both", "M0_hte", "M1_hte")):
    O[n] = boot((Q[u] - Q[v])[a], 60 if n == "block60" else 20)
d = pd.Series((Q["M0_evening"] - Q["M1_evening"])[a], index=full.index[a]); O["evening-controlled gain by year"] = d.groupby(d.index.year).mean().round(4).to_dict(); O["evening-controlled gain, seen window"] = boot((Q["M0_evening"] - Q["M1_evening"])[(np.arange(len(full)) >= 250) & (full.index > "2024-11-20")])
# weekend / weekday split and same with own target
wk = full.index.dayofweek >= 5; O["gain weekend"] = boot((Q["M0"] - Q["M1"])[a & wk]); O["gain weekday"] = boot((Q["M0"] - Q["M1"])[a & ~wk])
json.dump(O, open(HERE + "/d3_check.json", "w"), indent=1, default=str); print(json.dumps(O, indent=1, default=str))
