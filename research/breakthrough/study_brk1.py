#!/usr/bin/env python3
"""BRK-1 track S: calendar / forced-flow structure (pre-registered in PREREG_BRK1.md, commit 7488a7997).
Reads $BDATA parquet from fetch.py; writes out/brk1_results.json. Holdout >= 2025-07-01 is never loaded."""
import json, os
import numpy as np
import pandas as pd

BDATA = os.environ.get("BDATA", "/home/user/bdata")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
CUT = pd.Timestamp("2025-07-01", tz="UTC")
RT_COST = 0.00175  # round trip
NB = 5000
rng = np.random.default_rng(20261221)
SESS = {"Asia": range(0, 8), "Europe": range(8, 14), "US": range(14, 21), "Late": range(21, 24)}


def hourly(sym):
    df = pd.read_parquet(f"{BDATA}/{sym}_1h.parquet")
    assert df.t.max() < CUT
    s = df.set_index("t")["c"]
    s = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq="h")).ffill()
    r = np.log(s).diff().dropna()
    return s, r


def block_boot_p(x, block, one_sided=True):
    """Centered circular block bootstrap of mean(x). Returns (mean, p)."""
    x = np.asarray(x, float); n = len(x); m = x.mean()
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(NB, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(NB, -1)[:, :n] % n
    bm = x[idx].mean(1) - m
    p = (bm >= m).mean() if one_sided else (np.abs(bm) >= abs(m)).mean()
    return m, float(max(p, 1 / NB))


def group_boot_p(vals, groups, flag, one_sided=True):
    """Resample whole groups (months/weeks); statistic = mean(vals[flag]) - mean(vals[~flag])."""
    df = pd.DataFrame({"v": vals, "g": groups, "f": flag})
    obs = df.v[df.f].mean() - df.v[~df.f].mean()
    gs = df.g.unique(); by = {g: d for g, d in df.groupby("g")}
    # per-group sums/counts for speed
    agg = df.groupby(["g", "f"]).v.agg(["sum", "count"]).unstack(fill_value=0)
    S1, C1 = agg[("sum", True)].values, agg[("count", True)].values
    S0, C0 = agg[("sum", False)].values, agg[("count", False)].values
    pick = rng.integers(0, len(gs), size=(NB, len(gs)))
    st = S1[pick].sum(1) / C1[pick].sum(1) - S0[pick].sum(1) / C0[pick].sum(1)
    st = st - st.mean()
    p = (st >= obs).mean() if one_sided else (np.abs(st) >= abs(obs)).mean()
    return float(obs), float(max(p, 1 / NB))


def day_session_means(r, a, b):
    x = r[(r.index >= a) & (r.index < b)]
    df = pd.DataFrame({"r": x.values, "d": x.index.floor("D"), "h": x.index.hour})
    out = {}
    for k, hrs in SESS.items():
        out[k] = df[df.h.isin(hrs)].groupby("d").r.mean()
    out["all"] = df.groupby("d").r.mean()
    return pd.DataFrame(out).dropna()


def s1(r, perm=False):
    disc = day_session_means(r, "2017-09-01", "2022-01-01")
    best = disc[list(SESS)].mean().idxmax()
    conf = day_session_means(r, "2022-01-01", "2025-07-01")
    d = conf[best] - conf["all"]
    m, p = block_boot_p(d.values, 5)
    return best, disc[list(SESS)].mean().mul(1e4).round(3).to_dict(), conf[list(SESS)].mean().mul(1e4).round(3).to_dict(), m, p


def placebo_s1(r, best, obs_p, n=200):
    conf = r[(r.index >= "2022-01-01")]
    df = pd.DataFrame({"r": conf.values, "d": conf.index.floor("D")})
    hrs = list(SESS[best]); cnt = 0
    for _ in range(n):
        # shuffle hours within each day
        h = df.groupby("d").cumcount().values.copy()
        perm = df.groupby("d").r.transform(lambda s: rng.permutation(s.values))
        x = pd.DataFrame({"r": perm.values, "d": df.d.values, "h": h % 24})
        d = x[x.h.isin(hrs)].groupby("d").r.mean() - x.groupby("d").r.mean()
        _, p = block_boot_p(d.dropna().values, 5)
        cnt += p <= obs_p
    return cnt / n


def tsmom_pnl(close, r, H):
    """Long-flat on sign of trailing 720h return, decided at hour H each day, held 24h. Returns hourly net P&L."""
    look = np.log(close / close.shift(720)).reindex(r.index)
    dec = look.where(r.index.hour == H)
    pos = (dec > 0).astype(float).where(dec.notna()).ffill().shift(1).fillna(0)  # trade at close of decision hour
    cost = pos.diff().abs().fillna(0) * RT_COST / 2
    return pos * r - cost


def s5(close, r):
    disc = (r.index < "2022-01-01")
    tot = {H: tsmom_pnl(close, r, H)[disc].sum() for H in range(24)}
    best = max(tot, key=tot.get)
    conf = r.index >= "2022-01-01"
    a = tsmom_pnl(close, r, best)[conf]; b = tsmom_pnl(close, r, 0)[conf]
    d = (a - b).groupby(a.index.floor("D")).sum()
    m, p = block_boot_p(d.values, 5)
    return best, {k: round(v * 100, 1) for k, v in tot.items()}, m * 365 * 100, p, float(a.sum() * 100), float(b.sum() * 100)


def tom_flags_calendar(idx):
    d = idx.day; last = (idx + pd.Timedelta(days=1)).day == 1
    return (d <= 3) | last


def tom_flags_trading(idx):
    s = pd.Series(1, index=idx); ym = idx.to_period("M")
    rank = s.groupby(ym).cumcount().values
    rrev = s[::-1].groupby(ym[::-1]).cumcount().values[::-1]
    return (rank < 3) | (rrev == 0)


def main():
    os.makedirs(OUT, exist_ok=True)
    res = {}
    bc, br = hourly("BTCUSDT"); gc, gr = hourly("PAXGUSDT")
    # S1
    best, disc, conf, m, p = s1(br)
    res["S1"] = dict(best_session=best, disc_bp_per_hr=disc, conf_bp_per_hr=conf, conf_excess_bp_hr=m * 1e4, p=p)
    res["S1"]["placebo_frac"] = placebo_s1(br, best, p)
    # S2
    g = day_session_means(gr, "2020-09-01", "2025-07-01")
    d = g["Asia"] - g["US"]
    m, p = block_boot_p(d.values, 5)
    res["S2"] = dict(bp_per_hr=g[list(SESS)].mean().mul(1e4).round(3).to_dict(), asia_minus_us_bp_hr=m * 1e4, p=p,
                     halves={h: float((x["Asia"] - x["US"]).mean() * 1e4) for h, x in
                             (("2020-09..2022-12", g[g.index < "2023-01-01"]), ("2023-01..2025-06", g[g.index >= "2023-01-01"]))})
    # S3b BTC turn of month (UTC calendar days)
    bd = np.log(bc.resample("D").last()).diff().dropna()
    f = tom_flags_calendar(bd.index)
    obs, p = group_boot_p(bd.values, bd.index.to_period("M").astype(str), f)
    res["S3b"] = dict(tom_minus_other_bp_day=obs * 1e4, p=p, tom_days=int(f.sum()), halves={
        h: float((bd[(f) & sel].mean() - bd[(~f) & sel].mean()) * 1e4) for h, sel in
        (("2017-09..2021-12", bd.index < "2022-01-01"), ("2022-01..2025-06", bd.index >= "2022-01-01"))})
    # S3g gold GC=F 2000-2019 (trading days)
    gd = pd.read_parquet(f"{BDATA}/GC_1d.parquet").set_index("t")["c"]
    gd.index = gd.index.tz_convert("America/New_York").normalize().tz_localize(None)
    gd = np.log(gd[~gd.index.duplicated()]).diff().dropna()
    gd = gd[gd.abs() < 0.2]  # drop bad prints
    f = tom_flags_trading(gd.index)
    obs, p = group_boot_p(gd.values, gd.index.to_period("M").astype(str), f)
    pd_ = np.log(gc.resample("D").last()).diff().dropna(); pd_ = pd_[pd_.index.dayofweek < 5]
    pd_.index = pd_.index.tz_localize(None)
    fp = tom_flags_trading(pd_.index)
    res["S3g"] = dict(tom_minus_other_bp_day=obs * 1e4, p=p, halves={
        h: float((gd[f & sel].mean() - gd[(~f) & sel].mean()) * 1e4) for h, sel in
        (("2000-09..2009-12", gd.index < "2010-01-01"), ("2010-01..2019-12", gd.index >= "2010-01-01"))},
        paxg_2020_2025_bp_day=float((pd_[fp].mean() - pd_[~fp].mean()) * 1e4))
    # S4 BTC weekend
    wk = bd.index.dayofweek >= 5
    obs, p = group_boot_p(bd.values, bd.index.to_period("W").astype(str), wk, one_sided=False)
    res["S4"] = dict(weekend_minus_weekday_bp_day=obs * 1e4, p=p)
    # S5 execution timing
    best, tot, m, p, a, b = s5(bc, br)
    res["S5"] = dict(best_hour=best, disc_net_logret_pct_by_hour=tot, conf_diff_pct_per_yr=m, p=p,
                     conf_best_total_pct=a, conf_h0_total_pct=b)
    # Holm
    ids = ["S1", "S2", "S3b", "S3g", "S4", "S5"]
    ps = np.array([res[k]["p"] for k in ids]); order = np.argsort(ps); k = len(ps); adj = np.empty(k); run = 0
    for i, j in enumerate(order):
        run = max(run, min(1, (k - i) * ps[j])); adj[j] = run
    for k_, a_ in zip(ids, adj):
        res[k_]["holm"] = float(a_); res[k_]["stat_pass"] = bool(a_ < 0.05)
    json.dump(res, open(f"{OUT}/brk1_results.json", "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
