#!/usr/bin/env python3
"""DIR-1: direction tests H1-H10 with abstention (research/direction/PREREG.md).

Clock = research/timemachine/sim.py: one decision at 00:00 UTC on each day a new close of the asset became known,
using only rows with available_at <= that moment. Target = executed next-session return (BTC lag 0, gold lag 1).
Nothing dated 2025-07-01 or later is read (rows are dropped at load; tests in test_dir1.py).

Run: python3 research/direction/dir1.py   -> out/dir1.json, out/forecasts_btc.csv, out/forecasts_gold.csv
"""
import os, sys, json, math, datetime as dt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "research", "timemachine", "data"))
import pit  # noqa: E402

HOLD = pd.Timestamp("2025-07-01", tz="UTC")
SEG = pd.Timestamp("2020-01-01", tz="UTC")
EVAL = {"btc": pd.Timestamp("2016-01-01", tz="UTC"), "gold": pd.Timestamp("2004-01-01", tz="UTC")}
LAG = {"btc": 0, "gold": 1}
PPY = {"btc": 365, "gold": 252}
COST_UNIT = 0.0009  # 0.18% round trip = 0.09% per unit of position changed
HORIZONS = (1, 5, 21)
OUT = os.path.join(HERE, "out")


# ---------------------------------------------------------------- data
def load(name, fields):
    """Development rows of a store series as a DataFrame indexed by observation order, with t / avail timestamps."""
    rows = [r for r in pit.series(name) if r["t"] < "2025-07-01"]
    df = pd.DataFrame({"t": [r["t"] for r in rows], "avail": [r["available_at"] for r in rows]})
    for f in fields:
        df[f] = pd.to_numeric(pd.Series([r.get(f) for r in rows]), errors="coerce")
    df["t"] = pd.to_datetime(df["t"], utc=True)
    df["avail"] = pd.to_datetime(df["avail"], utc=True)
    df = df.dropna(subset=list(fields)).sort_values("avail", kind="stable").reset_index(drop=True)
    assert (df["t"] < HOLD).all()
    return df


def asof_index(df, cut):
    """Index of the last row with avail <= cut for each decision moment in cut (Series of timestamps); -1 if none."""
    return np.searchsorted(df["avail"].values, cut.values, side="right") - 1


def decision_grid(asset):
    """Decision days (00:00 UTC timestamps) and the price row known at each, as in sim.Data."""
    px = load("y_btc" if asset == "btc" else "y_gold_fut_lh", ["close"])
    px = px[px["close"] > 0].reset_index(drop=True)
    start = px["avail"].iloc[0].normalize()
    days = pd.date_range(start, pd.Timestamp("2025-06-30", tz="UTC"), freq="D")
    j = asof_index(px, pd.Series(days))
    new = np.r_[False, j[1:] != j[:-1]] & (j >= 0)
    D = pd.DataFrame({"day": days[new], "row": j[new]}).reset_index(drop=True)
    c = px["close"].values
    rows = D["row"].values
    L = LAG[asset]
    # executed return of the position decided at decision m: close at row of decision m+L -> m+1+L
    ex = np.full(len(D), np.nan)
    for m in range(len(D) - 1 - L):
        ex[m] = c[rows[m + 1 + L]] / c[rows[m + L]] - 1
    D["ret_exec"] = ex
    exh = {}
    for h in HORIZONS:
        v = np.full(len(D), np.nan)
        for m in range(len(D) - h - L):
            v[m] = c[rows[m + h + L]] / c[rows[m + L]] - 1
        exh[h] = v
    return D, px, exh


# ---------------------------------------------------------------- helpers
def trailing_z(s, days, window="730D", minp=250):
    """z of s against the previous `window` of decisions (current excluded), clipped to +-3."""
    x = pd.Series(np.asarray(s, float), index=pd.DatetimeIndex(days))
    r = x.rolling(window, min_periods=minp, closed="left")
    z = (x - r.mean()) / r.std()
    return z.clip(-3, 3).values


def trailing_scale(s, days):
    x = pd.Series(np.asarray(s, float), index=pd.DatetimeIndex(days))
    sd = x.rolling("730D", min_periods=250, closed="left").std()
    return (x / sd).clip(-3, 3).values


def rowwise_mean(cols, need):
    a = np.vstack(cols)
    n = np.isfinite(a).sum(0)
    with np.errstate(invalid="ignore"):
        m = np.nanmean(np.where(np.isfinite(a), a, np.nan), axis=0)
    return np.where(n >= need, m, np.nan)


def window_stat(df, col, idx, k, fn="mean"):
    """Statistic of the last k observations up to and including row idx (NaN if fewer than k)."""
    v = df[col].values
    cs = np.r_[0.0, np.cumsum(v)]
    out = np.full(len(idx), np.nan)
    ok = (idx - k + 1) >= 0
    i = idx[ok]
    out[ok] = (cs[i + 1] - cs[i + 1 - k]) / k
    return out


def lag_value(df, col, idx, k):
    v = df[col].values
    out = np.full(len(idx), np.nan)
    ok = (idx - k) >= 0
    out[ok] = v[idx[ok] - k]
    return out


def cur_value(df, col, idx):
    v = df[col].values
    out = np.full(len(idx), np.nan)
    ok = idx >= 0
    out[ok] = v[idx[ok]]
    return out


# ---------------------------------------------------------------- scores
def scores(asset):
    D, px, exh = decision_grid(asset)
    days = D["day"]
    rows = D["row"].values
    c = px["close"].values
    lr = np.r_[np.nan, np.diff(np.log(c))]
    sig60 = pd.Series(lr).rolling(60, min_periods=60).std().values
    S = {}
    spx = load("y_spx_lh", ["close"])
    vix = load("y_vix_lh", ["close"])
    i_s, i_v = asof_index(spx, days), asof_index(vix, days)
    spx5 = np.log(cur_value(spx, "close", i_s) / lag_value(spx, "close", i_s, 5))
    vix5 = np.log(cur_value(vix, "close", i_v) / lag_value(vix, "close", i_v, 5))
    z_spx5, z_vix5 = trailing_z(spx5, days), trailing_z(vix5, days)
    if asset == "btc":
        comps = []
        for k in (28, 91, 182):
            ok = rows - k >= 0
            r = np.full(len(rows), np.nan)
            r[ok] = np.log(c[rows[ok]] / c[rows[ok] - k])
            comps.append(np.clip(r / (sig60[rows] * math.sqrt(k)), -3, 3))
        S["H1"] = rowwise_mean(comps, 3)
        vol = load("y_btc", ["volume"])
        vol = vol[vol["volume"] > 0].reset_index(drop=True)
        i_vo = asof_index(vol, days)
        av = np.log(window_stat(vol, "volume", i_vo, 7) / window_stat(vol, "volume", i_vo, 182))
        S["H2"] = trailing_z(av, days)
        fu = load("b_btc_funding_8h_v", ["funding_rate_8h"])
        i_f = asof_index(fu, days)
        f7 = window_stat(fu, "funding_rate_8h", i_f, 21) * 3 * 365
        # staleness guard: the latest funding row must be within 2 days
        stale = np.full(len(i_f), True)
        okf = i_f >= 0
        stale[okf] = (days.values[okf] - fu["t"].values[i_f[okf]]) > np.timedelta64(2, "D")
        f7[stale] = np.nan
        oi = load("b_btc_oi_1d", ["open_interest_usd"])
        oi = oi[oi["open_interest_usd"] > 0].reset_index(drop=True)
        i_o = asof_index(oi, days)
        doi = np.log(cur_value(oi, "open_interest_usd", i_o) / lag_value(oi, "open_interest_usd", i_o, 28))
        S["H3"] = -rowwise_mean([trailing_z(f7, days), trailing_z(doi, days)], 1)
        dv = load("d_btc_dvol_1d", ["close"])
        i_d = asof_index(dv, days)
        rv30 = 365 * window_stat(pd.DataFrame({"r2": np.nan_to_num(lr) ** 2}), "r2", rows, 30)
        vrp = (cur_value(dv, "close", i_d) / 100) ** 2 - rv30
        S["H4"] = trailing_z(vrp, days)
        S["H5"] = rowwise_mean([z_spx5, -z_vix5], 2)
        S["H6"] = rowwise_mean([trailing_scale(S[k], days) for k in ("H1", "H2", "H3", "H4", "H5")], 2)
        mom = np.full(len(rows), np.nan)
        ok = rows - 28 >= 0
        mom[ok] = np.sign(np.log(c[rows[ok]] / c[rows[ok] - 28]))
        D["mom1m"] = mom
    else:
        g = load("g_gpr_1d", ["gprd"])
        i_g = asof_index(g, days)
        S["H7"] = trailing_z(np.log(window_stat(g, "gprd", i_g, 7) / window_stat(g, "gprd", i_g, 182)), days)
        S["H8"] = rowwise_mean([-z_spx5, z_vix5], 2)
        gl = load("y_gld", ["volume"])
        gl = gl[gl["volume"] > 0].reset_index(drop=True)
        i_l = asof_index(gl, days)
        S["H9"] = trailing_z(np.log(window_stat(gl, "volume", i_l, 5) / window_stat(gl, "volume", i_l, 126)), days)
        S["H10"] = rowwise_mean([trailing_scale(S[k], days) for k in ("H7", "H8", "H9")], 2)
    return D, S, exh


def calls_from(s, days):
    """Fixed abstention rule: call sign(s) if |s| >= median |s| over the previous 365 days (>= 120 values)."""
    a = pd.Series(np.abs(s), index=pd.DatetimeIndex(days))
    med = a.rolling("365D", min_periods=120, closed="left").median().values
    call = np.where(np.isfinite(s) & np.isfinite(med) & (np.abs(s) >= med), np.sign(s), 0.0)
    call[~np.isfinite(s)] = np.nan
    return call


# ---------------------------------------------------------------- statistics
def eh(call, up):
    m = (call != 0) & np.isfinite(call) & np.isfinite(up)
    if m.sum() == 0:
        return np.nan, 0, np.nan
    cu = call[m] > 0
    y = up[m] > 0.5
    hit = np.mean(cu == y)
    q, u = cu.mean(), y.mean()
    return hit - (q * u + (1 - q) * (1 - u)), int(m.sum()), hit


def shift_p(call, up):
    """Circular-shift p-value of EH (one-sided, shifts 30..n-30)."""
    ok = np.isfinite(call) & np.isfinite(up)
    c, y = call[ok], up[ok]
    obs = eh(c, y)[0]
    n = len(c)
    ge = tot = 0
    for k in range(30, n - 29):
        v = eh(np.roll(c, k), y)[0]
        if np.isfinite(v):
            tot += 1
            ge += v >= obs - 1e-12
    return (ge / tot if tot else np.nan), obs


def holm(p):
    items = sorted((v, k) for k, v in p.items() if np.isfinite(v))
    m, out, run = len(items), {k: np.nan for k in p}, 0.0
    for i, (v, k) in enumerate(items):
        run = max(run, min(1.0, (m - i) * v))
        out[k] = run
    return out


def fit_logit(x, y, l2=1e-3):
    a = b = 0.0
    X = np.c_[np.ones_like(x), x]
    w = np.zeros(2)
    for _ in range(50):
        p = 1 / (1 + np.exp(-(X @ w)))
        g = X.T @ (p - y) + l2 * np.r_[0, w[1]]
        H = (X * (p * (1 - p))[:, None]).T @ X + l2 * np.diag([1e-9, 1])
        step = np.linalg.solve(H, g)
        w -= step
        if np.abs(step).max() < 1e-8:
            break
    return w


def walk_forward_p(s, days, rh, h, L, frozen=False):
    """p_up for horizon h: logistic on s refit each month start on decisions whose outcome is known."""
    n = len(s)
    p = np.full(n, np.nan)
    up = (rh > 0).astype(float)
    known_lag = h + L + 1  # decision m's outcome is known by decision m + h + L + 1
    month = pd.DatetimeIndex(days).to_period("M")
    w = None
    if frozen:
        cut = np.flatnonzero(pd.DatetimeIndex(days) < SEG)
        if len(cut) == 0:
            return p
        last = cut[-1] - known_lag
        idx = np.arange(0, max(last + 1, 0))
        idx = idx[np.isfinite(s[idx]) & np.isfinite(rh[idx])]
        if len(idx) < 500:
            return p
        w = fit_logit(s[idx], up[idx])
        ok = np.isfinite(s)
        p[ok] = 1 / (1 + np.exp(-(w[0] + w[1] * s[ok])))
        return p
    for i in range(n):
        if i == 0 or month[i] != month[i - 1] or w is None:
            last = i - known_lag
            idx = np.arange(0, max(last + 1, 0))
            idx = idx[np.isfinite(s[idx]) & np.isfinite(rh[idx])] if len(idx) else idx
            if len(idx) >= 500:
                w = fit_logit(s[idx], up[idx])
                clim = None
            else:
                w, clim = None, (up[idx].mean() if len(idx) else 0.5)
        if not np.isfinite(s[i]):
            continue
        p[i] = 1 / (1 + np.exp(-(w[0] + w[1] * s[i]))) if w is not None else clim
    return p


def trading(call, r, ppy):
    ok = np.isfinite(r)
    out = {}
    for name, pos in (("long_short", np.nan_to_num(call)), ("long_flat", np.clip(np.nan_to_num(call), 0, None)),
                      ("always_long", np.ones_like(r))):
        pos = np.where(ok, pos, 0.0)
        net = pos * np.nan_to_num(r) - COST_UNIT * np.abs(np.diff(np.r_[0.0, pos]))
        net = net[ok]
        eq = np.cumprod(1 + net)
        yrs = len(net) / ppy
        out[name] = dict(cagr=float(eq[-1] ** (1 / yrs) - 1) if yrs > 0 else np.nan,
                         sharpe=float(net.mean() / net.std() * math.sqrt(ppy)) if net.std() > 0 else np.nan,
                         max_dd=float((eq / np.maximum.accumulate(eq) - 1).min()),
                         exposure=float(np.abs(pos[ok]).mean()))
    return out


def brier_skill(p, up, days):
    clim = pd.Series(up, index=pd.DatetimeIndex(days)).rolling("730D", min_periods=250, closed="left").mean().values
    m = np.isfinite(p) & np.isfinite(up) & np.isfinite(clim)
    if m.sum() < 50:
        return np.nan
    return float(1 - np.mean((p[m] - up[m]) ** 2) / np.mean((clim[m] - up[m]) ** 2))


# ---------------------------------------------------------------- main
def run():
    os.makedirs(OUT, exist_ok=True)
    res, pv, export = {}, {}, {}
    for asset in ("btc", "gold"):
        D, S, exh = scores(asset)
        days = D["day"]
        r = D["ret_exec"].values
        up = np.where(np.isfinite(r), (r > 0).astype(float), np.nan)
        ev = (days >= EVAL[asset]).values
        rows_out = []
        for k, s in S.items():
            call = calls_from(s, days)
            m = ev & np.isfinite(call) & np.isfinite(up)
            c, y = call[m], up[m]
            dd = days[m].reset_index(drop=True)
            p, e = shift_p(c, y)
            pv[k] = p
            e_all, n_called, hit = eh(c, y)
            called = c != 0
            seg = {}
            pre, post = (dd < SEG).values, (dd >= SEG).values
            if (called & pre).sum() >= 100 and (called & post).sum() >= 100:
                seg_def = "pre2020/2020+"
                parts = {"pre2020": pre, "2020_2025H1": post}
            else:
                cd = dd[called]
                mid = cd.iloc[len(cd) // 2] if len(cd) else dd.iloc[0]
                seg_def = "median split of called days"
                parts = {"first_half": (dd < mid).values, "second_half": (dd >= mid).values}
            for nm, msk in parts.items():
                ee, nn, hh = eh(c[msk], y[msk])
                seg[nm] = dict(eh=ee, calls=nn, hit=hh)
            cov = float(called.mean())
            noab = np.where(np.isfinite(s[m]), np.sign(s[m]), 0.0)
            info = dict(asset=asset, first_day=str(dd.iloc[0].date()), last_day=str(dd.iloc[-1].date()),
                        decisions=int(len(c)), calls=n_called, coverage=cov, hit=hit, eh=e_all, p_shift=p,
                        always_up_hit=float(y[called].mean()), segment_rule=seg_def, segments=seg,
                        no_abstain_eh=eh(noab, y)[0], no_abstain_hit=eh(noab, y)[2],
                        up_calls_share=float((c[called] > 0).mean()))
            if asset == "btc":
                mm = D["mom1m"].values[m]
                info["mom1m_eh_same_days"] = eh(np.where(called, mm, 0.0), y)[0]
            ph = walk_forward_p(s, days, r, 1, LAG[asset])
            info["brier_skill_h1"] = brier_skill(ph[m], y, days[m].values)
            tr_r = np.where(m, r, np.nan)[m]
            info["trading"] = trading(c, tr_r, PPY[asset])
            res[k] = info
            # forecast export
            for frozen in (False, True):
                mid_ = f"dir1_{k}" + ("_frozen" if frozen else "")
                cols = {"date": [d.date().isoformat() for d in days], "model": mid_}
                anyp = False
                for h in HORIZONS:
                    pp = walk_forward_p(s, days, exh[h], h, LAG[asset], frozen=frozen)
                    anyp |= np.isfinite(pp).any()
                    cols[f"p_up_{h}"] = np.round(pp, 5)
                    cols[f"abstain_{h}"] = np.where(np.isfinite(call) & (call != 0), 0, 1)
                if anyp:
                    rows_out.append(pd.DataFrame(cols))
        export[asset] = pd.concat(rows_out)
    adj = holm(pv)
    for k, v in res.items():
        v["holm_p"] = adj[k]
        segs_ok = all(sv["eh"] > 0 for sv in v["segments"].values())
        v["gate"] = dict(holm=adj[k] < 0.05, segments=segs_ok, coverage=v["coverage"] >= 0.25, calls=v["calls"] >= 250)
        v["pass"] = all(v["gate"].values())
    nominee = {}
    for asset, comb, ks in (("btc", "H6", ["H1", "H2", "H3", "H4", "H5"]), ("gold", "H10", ["H7", "H8", "H9"])):
        if res[comb]["pass"]:
            nominee[asset] = comb
        else:
            ps = [k for k in ks if res[k]["pass"]]
            nominee[asset] = min(ps, key=lambda k: res[k]["holm_p"]) if ps else None
    out = dict(prereg="DIR-1 research/direction/PREREG.md", tests=res, nominee=nominee, n_tests=len(pv))
    with open(os.path.join(OUT, "dir1.json"), "w") as f:
        json.dump(out, f, indent=1, default=lambda o: None if (isinstance(o, float) and not math.isfinite(o)) else float(o))
    for asset, df in export.items():
        df.to_csv(os.path.join(OUT, f"forecasts_{asset}.csv"), index=False)
    return out


if __name__ == "__main__":
    o = run()
    for k, v in o["tests"].items():
        print(f"{k:4s} {v['asset']:4s} calls {v['calls']:5d} cov {v['coverage']:.2f} hit {v['hit']:.4f} "
              f"up {v['always_up_hit']:.4f} EH {v['eh']:+.4f} p {v['p_shift']:.3f} holm {v['holm_p']:.3f} "
              f"segs {[round(s['eh'], 4) for s in v['segments'].values()]} BSS {v['brier_skill_h1']} pass {v['pass']}")
    print("nominee", o["nominee"])
