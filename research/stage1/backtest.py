"""MINT forecasting redesign - STAGE 1: market-state baseline, independent backtest. READ-ONLY research code.

It never imports or changes MINT's forecasting engine, the paper-trading engine, or the frozen trial. It only reads
public Kraken Futures history saved by fetch.py.

PROTOCOL, FIXED BEFORE ANY RESULT WAS LOOKED AT
  Question   Can the market's own state at decision time (prices, volatility, price-range activity - NO news (volume not in the saved candles)) predict the sign of the
             next price move well enough to beat simple baselines after realistic costs? This is the bar that news
             intelligence must clear in Stage 2.
  Decision   at the close of each hourly bar i, using information up to and including bar i only.
  Trade      enter at the OPEN of bar i+1 (one bar of delay), exit at the CLOSE of bar i+H. H hours held.
  Horizons   PRIMARY H = 24 hours (MINT's median forecast window is about 38 h). H = 6 and 48 are secondary; no horizon
             was chosen after seeing results.
  Costs      taker fee 0.05% per side, slippage 0.03% per side, half-spread 0.01% per side  =  0.18% per round trip
             (the paper engine's own assumptions), plus Kraken's real hourly funding where history exists (about the
             last year; earlier funding is not available and is counted as zero - disclosed).
  Periods    PRE-TEST (everything up to 2026-03-31): chronological walk-forward folds (expanding training window, next
             quarter as validation) - the ONLY place where model settings (regularisation, abstention margin) are chosen.
             UNTOUCHED TEST (2026-04-01 onward): evaluated once, with settings frozen, models refitted monthly on past
             data only. A purge gap of H hours removes training samples whose outcome window overlaps the test start.
  Rule       if no abstention setting earns a positive net return on the validation folds, the frozen strategy is
             'do not trade' (the honest answer), and that is what the test reports.
  Models     simple first: always-down, always-up, coin flip, 24 h momentum, 24 h reversal, 7-day trend; then logistic
             regression (L2) on 9 market-state features (4 returns, 2 volatility, range, range z-score, 7d trend); then ONE small gradient-boosted tree model.
  Regimes    labelled from information available at decision time only: trend (trailing 30-day return > +10% bull,
             < -10% bear, else sideways) and volatility (7-day volatility in the top third of its own past history).
  Leakage    features use only bars <= i; labels use bars > i; purge gap; scaler fitted on training data only;
             a shuffled-label control must show no skill.
"""
import json
import pickle
import sys
import time
import warnings
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
D = "research/stage1/"
RAW = pickle.load(open(D + "data.pkl", "rb"))
FEE, SLIP, HALF = 0.0005, 0.0003, 0.0001
COST_RT = 2 * (FEE + SLIP + HALF)                       # 0.18% round trip
TEST_START = pd.Timestamp("2026-04-01", tz="UTC")
HORIZONS = (6, 24, 48)
PRIMARY = 24
FEATS = ["r1", "r6", "r24", "r72", "vol24", "volratio", "rangez", "trend168", "range24"]
rng = np.random.default_rng(42)


# ---------------------------------------------------------------------------------------------------- data
def build(sym):
    c = RAW[sym]["candles"]
    df = pd.DataFrame(c, columns=["t", "o", "h", "l", "c"]).set_index("t")
    df.index = pd.DatetimeIndex(df.index).tz_convert("UTC") if df.index.tz else pd.DatetimeIndex(df.index).tz_localize("UTC")
    full = pd.date_range(df.index[0], df.index[-1], freq="h")
    missing = ~full.isin(df.index)
    df = df.reindex(full)
    df["missing"] = missing
    df[["o", "h", "l", "c"]] = df[["o", "h", "l", "c"]].ffill()
    f = pd.Series({pd.Timestamp(t).floor("h"): r for t, r in RAW[sym]["funding"]})
    f.index = pd.DatetimeIndex(f.index).tz_convert("UTC") if f.index.tz else pd.DatetimeIndex(f.index).tz_localize("UTC")
    df["fund"] = f.reindex(df.index).fillna(0.0)
    df["has_fund"] = df.index >= (f.index.min() if len(f) else df.index[-1])
    return df, int(missing.sum())


def features(df):
    c = df["c"]; lr = np.log(c).diff()
    x = pd.DataFrame(index=df.index)
    for k in (1, 6, 24, 72):
        x[f"r{k}"] = np.log(c).diff(k)
    x["vol24"] = lr.rolling(24).std() * np.sqrt(24)
    vol168 = lr.rolling(168).std() * np.sqrt(24)
    x["volratio"] = x["vol24"] / vol168
    rng_ = (df["h"] - df["l"]) / df["c"]
    x["range24"] = rng_.rolling(24).mean()
    # the saved candles are price-only (no volume): the range z-score is the activity proxy (disclosed limitation)
    x["rangez"] = (rng_ - rng_.rolling(168).mean()) / rng_.rolling(168).std()
    x["trend168"] = c / c.rolling(168).mean() - 1
    bad = df["missing"].astype(float).rolling(170, min_periods=1).max() > 0       # any missing bar inside the feature window
    x.loc[bad.values, :] = np.nan
    # regimes from past-only information
    x["ret720"] = np.log(c).diff(720)
    v7 = lr.rolling(168).std() * np.sqrt(24 * 365)
    x["vol7"] = v7
    x["hv"] = v7 > v7.expanding(min_periods=24 * 90).quantile(0.667).shift(1)       # top third of its OWN past
    return x


def labels(df, H):
    o, c = df["o"].values, df["c"].values
    n = len(df); fr = np.full(n, np.nan); fund = np.full(n, np.nan)
    ok = ~df["missing"].values
    cs = np.cumsum(np.where(df["has_fund"].values, df["fund"].values, 0.0))
    cm = np.cumsum((~ok).astype(int))
    for i in range(n - H - 1):
        if cm[i + H] - cm[i] > 0 or not ok[i + 1]:
            continue
        fr[i] = np.log(c[i + H] / o[i + 1])
        fund[i] = cs[i + H] - cs[i]            # relative funding paid by a long over bars i+1 .. i+H
    return fr, fund


# ---------------------------------------------------------------------------------------------------- simulation + metrics
def sequential(side, fr, fund, H, cost=COST_RT, offsets=None):
    """Non-overlapping trades on a grid of every H bars, averaged over all H starting offsets.
    Returns per-offset arrays of net returns (log-return approximation, fractions)."""
    n = len(side); res = []
    for off in range(H) if offsets is None else offsets:
        idx = np.arange(off, n, H)
        s = side[idx]; m = (s != 0) & np.isfinite(fr[idx])
        i = idx[m]; res.append((i, s[m] * fr[i] - cost - s[m] * fund[i]))
    return res


def trade_stats(res, H, years):
    nets = np.concatenate([r for _, r in res]) if res else np.array([])
    per_off = [len(r) for _, r in res]
    if len(nets) == 0:
        return {"trades_per_year": 0, "mean_net_pct": None, "total_net_pct_per_year": 0.0}
    n_off = max(1, len(res))
    return {"trades_per_year": round(len(nets) / n_off / years, 1), "mean_net_pct": round(100 * nets.mean(), 4),
            "total_net_pct_per_year": round(100 * nets.sum() / n_off / years, 2), "win_rate": round((nets > 0).mean(), 3),
            "sharpe": round(float(nets.mean() / nets.std() * np.sqrt(len(nets) / n_off / years)), 2) if nets.std() > 0 else None}


def block_boot_mean(x, block, n=2000):
    x = np.asarray(x); L = len(x)
    if L < 2 * block: return None
    nb = L // block; blocks = x[: nb * block].reshape(nb, block)
    means = [blocks[rng.integers(0, nb, nb)].mean() for _ in range(n)]
    return [round(100 * float(np.percentile(means, 2.5)), 4), round(100 * float(np.percentile(means, 97.5)), 4)]


def block_boot_pct(h, block, n=1000):
    nb = max(1, len(h) // block); blocks = np.array_split(h, nb)
    means = [np.concatenate([blocks[j] for j in rng.integers(0, nb, nb)]).mean() for _ in range(n)]
    return [round(100 * float(np.percentile(means, 2.5)), 2), round(100 * float(np.percentile(means, 97.5)), 2)]


def brier(p, y): return float(np.mean((p - y) ** 2))
def logloss(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6); return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def calib(p, y):
    p = np.clip(p, 1e-4, 1 - 1e-4); z = np.log(p / (1 - p)).reshape(-1, 1)
    if np.std(z) < 1e-9: return {"slope": None, "intercept": None}
    m = LogisticRegression(C=1e6).fit(z, y)
    bins = np.array([0, .45, .48, .5, .52, .55, 1.0]); b = np.digitize(p, bins) - 1
    rel = [(f"{bins[k]:.2f}-{bins[k+1]:.2f}", int((b == k).sum()), round(float(y[b == k].mean()), 3)) for k in range(len(bins) - 1) if (b == k).sum() >= 30]
    return {"slope": round(float(m.coef_[0][0]), 3), "intercept": round(float(m.intercept_[0]), 3), "reliability(bin,n,actual up share)": rel}


# ---------------------------------------------------------------------------------------------------- models
def make(kind, C=0.1):
    if kind == "logit": return LogisticRegression(C=C, max_iter=500)
    return HistGradientBoostingClassifier(max_depth=3, max_iter=100, learning_rate=0.05, l2_regularization=1.0, random_state=0)


def fit_predict(kind, C, X, y, tr, te, shuffle=False):
    """Train on indices tr (past only), predict on te. Scaler fitted on training data only."""
    ytr = y[tr].copy()
    if shuffle: ytr = rng.permutation(ytr)
    sc = StandardScaler().fit(X[tr]); m = make(kind, C).fit(sc.transform(X[tr]), ytr)
    return m.predict_proba(sc.transform(X[te]))[:, 1]


def walk_forward(kind, C, X, y, valid, times, H, starts, ends, shuffle=False, refit_every=None):
    """For each [start,end) block, train on samples whose outcome window ended before the block (purge H), predict block."""
    p = np.full(len(y), np.nan)
    for s, e in zip(starts, ends):
        te = np.where((times >= s) & (times < e) & valid)[0]
        if len(te) == 0: continue
        first = np.searchsorted(times, s)
        tr = np.where(valid & (np.arange(len(y)) + H < first))[0]
        if len(tr) < 3000 or len(np.unique(y[tr])) < 2: continue
        p[te] = fit_predict(kind, C, X, y, tr, te, shuffle)
    return p


def quarters(a, b):
    starts = list(pd.date_range(a, b, freq="QS", tz="UTC"))
    ends = starts[1:] + [b]
    return [(x, y) for x, y in zip(starts, ends) if x < y]


def months(a, b):
    out = []; cur = a
    while cur < b:
        nxt = cur + pd.DateOffset(months=1); out.append((cur, min(nxt, b))); cur = nxt
    return out


# ---------------------------------------------------------------------------------------------------- run one asset / horizon
def run(sym, name, H, do_gbm=True):
    df, nmiss = build(sym); x = features(df); fr, fund = labels(df, H)
    times = df.index; X = x[FEATS].values; y = (fr > 0).astype(float)
    valid = np.isfinite(X).all(1) & np.isfinite(fr)
    test_i0 = np.searchsorted(times, TEST_START)
    first_val = times[np.where(valid)[0][0]] + pd.DateOffset(months=15)
    qs = quarters(first_val.floor("D"), TEST_START)
    out = {"asset": name, "H": H, "missing_bars": nmiss}
    # ---- model selection on PRE-TEST validation folds only
    sel = {}
    for kind, Cs in (("logit", (0.01, 0.1, 1.0)), ("gbm", (0,) if do_gbm else ())):
        best = None
        for C in Cs:
            p = walk_forward(kind, C, X, y, valid, times, H, [a for a, _ in qs], [b for _, b in qs])
            m = np.isfinite(p)
            if m.sum() < 500: continue
            ll = logloss(p[m], y[m])
            if best is None or ll < best[0]: best = (ll, C, p)
        if best: sel[kind] = best
    out["validation"] = {}
    for kind, (ll, C, p) in sel.items():
        m = np.isfinite(p); years = m.sum() / 8760
        base = float(y[m].mean()); clim = logloss(np.full(m.sum(), base), y[m])
        # abstention margin chosen by validation net return, must be positive and have >= 40 trades/yr
        best_m = None
        for margin in (0.0, 0.01, 0.02, 0.03, 0.05):
            side = np.where(p > 0.5 + margin, 1, np.where(p < 0.5 - margin, -1, 0)); side[~m] = 0
            st = trade_stats(sequential(side, fr, fund, H, offsets=range(0, H, max(1, H // 6))), H, years)
            if st["mean_net_pct"] is not None and st["trades_per_year"] >= 40:
                if best_m is None or st["total_net_pct_per_year"] > best_m[1]["total_net_pct_per_year"]: best_m = (margin, st)
        out["validation"][kind] = {"C": C, "logloss": round(ll, 5), "climatology_logloss": round(clim, 5),
                                   "chosen_margin": best_m[0] if best_m and best_m[1]["total_net_pct_per_year"] > 0 else None,
                                   "val_net_at_margin": best_m[1] if best_m else None, "val_samples": int(m.sum())}
    # ---- UNTOUCHED TEST: frozen settings, monthly refits on past data
    ms = months(TEST_START, times[-1] + pd.Timedelta(hours=1))
    te_mask = (times >= TEST_START) & valid
    years = te_mask.sum() / 8760
    ytest = y[te_mask]; frt = fr[te_mask]
    tr_clim = float(y[valid & (np.arange(len(y)) + H < test_i0)].mean())
    res = {"test_hours": int(te_mask.sum()), "test_years": round(years, 3), "test_up_share": round(float(ytest.mean()), 3), "train_up_share": round(tr_clim, 3)}
    strategies = {}
    r24 = x["r24"].values; tr168 = x["trend168"].values
    simple = {"always down": -np.ones(len(y)), "always up": np.ones(len(y)),
              "momentum (24h sign)": np.sign(np.nan_to_num(r24)), "reversal (24h sign)": -np.sign(np.nan_to_num(r24)),
              "trend (price vs 7d avg)": np.sign(np.nan_to_num(tr168))}
    for k, s in simple.items():
        strategies[k] = {"side": s, "p": None}
    rs = np.random.default_rng(1)
    strategies["coin flip"] = {"side": rs.choice([-1, 1], len(y)).astype(float), "p": None}
    for kind in sel:
        C = sel[kind][1]; mg = out["validation"][kind]["chosen_margin"]
        p = walk_forward(kind, C, X, y, valid, times, H, [a for a, _ in ms], [b for _, b in ms])
        for tag, pp in ((kind, p),) :
            side = np.zeros(len(y))
            if mg is not None: side = np.where(pp > 0.5 + mg, 1.0, np.where(pp < 0.5 - mg, -1.0, 0.0))
            side[~np.isfinite(pp)] = 0
            strategies[f"{'logistic' if kind=='logit' else 'gradient boosting'} (margin {mg})"] = {"side": side, "p": pp, "kind": kind}
        if kind == "logit":
            ps = walk_forward("logit", C, X, y, valid, times, H, [a for a, _ in ms], [b for _, b in ms], shuffle=True)
            m2 = te_mask & np.isfinite(ps)
            res["shuffled-label control (logistic): hit rate / Brier skill"] = [round(float(((ps[m2] > .5) == (y[m2] > 0)).mean()), 4), round(1 - brier(ps[m2], y[m2]) / brier(np.full(m2.sum(), tr_clim), y[m2]), 5)]
    for v in strategies.values():                      # every strategy may only act inside the untouched test period
        v["side"] = np.where(te_mask, v["side"], 0.0)
    blk_w = 168
    table = {}
    for k, v in strategies.items():
        s = v["side"]; m = te_mask & (s != 0)
        row = {"hit_rate": round(float(((s[m] > 0) == (y[m] > 0)).mean()), 4) if m.sum() else None, "coverage": round(float(m.sum() / te_mask.sum()), 3)}
        if m.sum() > 200:                                              # weekly block bootstrap of the hit rate
            h = ((s[m] > 0) == (y[m] > 0)).astype(float); row["hit_ci95"] = block_boot_pct(h, blk_w)
        if v["p"] is not None:
            mm = te_mask & np.isfinite(v["p"]); p = v["p"][mm]; yy = y[mm]; clim = np.full(mm.sum(), tr_clim)
            row["brier"] = round(brier(p, yy), 5); row["brier_skill_vs_climatology"] = round(1 - brier(p, yy) / brier(clim, yy), 5)
            row["logloss"] = round(logloss(p, yy), 5); row["logloss_climatology"] = round(logloss(clim, yy), 5)
            row["calibration"] = calib(p, yy)
        sq = sequential(s, fr, fund, H); row["net"] = trade_stats(sq, H, years)
        gross = sequential(s, fr, fund, H, cost=0.0); row["gross_mean_pct"] = trade_stats(gross, H, years)["mean_net_pct"]
        if sq and len(sq[0][1]) > 10: row["net_mean_ci95_pct"] = block_boot_mean(sq[0][1], max(1, blk_w // H))
        table[k] = row
        v["_row"] = row
    # ---- regimes (decision-time information only)
    reg = {}
    ret720 = x["ret720"].values; hv = x["hv"].values.astype(bool)
    labels_ = {"bullish (30d > +10%)": ret720 > 0.10, "bearish (30d < -10%)": ret720 < -0.10, "sideways": np.abs(ret720) <= 0.10,
               "high volatility": hv, "normal volatility": ~hv}
    for rn, rm in labels_.items():
        m0 = te_mask & np.nan_to_num(rm, nan=0).astype(bool)
        if m0.sum() < 300: continue
        reg[rn] = {"hours": int(m0.sum()), "up_share": round(float(y[m0].mean()), 3)}
        for k, v in strategies.items():
            if not (k in ("always down", "momentum (24h sign)", "trend (price vs 7d avg)") or k.startswith("logistic") or k.startswith("gradient")): continue
            s = v["side"].copy(); s[~m0] = 0; mm = m0 & (s != 0)
            if mm.sum() < 100: reg[rn][k] = {"hit": None, "n": int(mm.sum())}; continue
            st = trade_stats(sequential(s, fr, fund, H), H, m0.sum() / 8760)
            reg[rn][k] = {"hit": round(float(((s[mm] > 0) == (y[mm] > 0)).mean()), 3), "n": int(mm.sum()), "net_mean_pct": st["mean_net_pct"], "net_pct_per_year_of_regime": st["total_net_pct_per_year"]}
    out["test"] = {**res, "strategies": table, "regimes": reg}
    return out


if __name__ == "__main__":
    t0 = time.time(); results = []
    for sym, name in (("PF_XBTUSD", "Bitcoin"), ("PF_PAXGUSD", "Gold (PAXG perp)")):
        for H in HORIZONS:
            t1 = time.time(); r = run(sym, name, H); r["seconds"] = round(time.time() - t1, 1); results.append(r)
            print(name, H, "done", r["seconds"], "s", flush=True)
    json.dump(results, open(D + "results.json", "w"), indent=1, default=str)
    print("total seconds", round(time.time() - t0, 1))
