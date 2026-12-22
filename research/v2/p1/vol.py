#!/usr/bin/env python3
"""V2-P1 Track V: does each pre-registered term improve a HAR volatility forecast? (PHASE1_PREREG.md section 4 + 6)
Run: python3 research/v2/p1/vol.py -> research/v2/p1/out/vol.json (+ console table). Development data only."""
import os, sys, json, math, datetime as dt
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

OUT = os.path.join(C.HERE, "out")
ASSETS = {
    "gold": dict(price="y_gold_fut_lh", score_from=dt.date(2013, 1, 1), calendar="ny"),
    "btc": dict(price="y_btc", score_from=dt.date(2020, 1, 1), calendar="utc"),
}


def prices(asset):
    p = C.daily(ASSETS[asset]["price"], ("close", "high", "low"))
    d = sorted(p)
    c = np.array([p[x]["close"] for x in d]); h = np.array([p[x]["high"] for x in d]); l = np.array([p[x]["low"] for x in d])
    r = np.r_[np.nan, np.diff(np.log(c))]
    with np.errstate(divide="ignore", invalid="ignore"):
        pk = np.sqrt(np.log(h / l) ** 2 / (4 * math.log(2)))
    pk[~np.isfinite(pk) | (pk <= 0)] = np.nan
    return d, r, pk


def har_design(x):
    """Rows t: [x_t, mean5 x_{t-4..t}, mean22 x_{t-21..t}] (NaN where not enough history)."""
    n = len(x)
    X = np.full((n, 3), np.nan)
    for t in range(22, n):
        X[t] = [x[t], np.nanmean(x[t - 4:t + 1]), np.nanmean(x[t - 21:t + 1])]
    return X


def walk_forward(X, y, ok, min_train=250):
    """Forecast y[t+1] from X[t] with expanding OLS on pairs (X[s], y[s+1]) for s < t (outcome known at t).
    Only rows where ok[s] and ok[s+1] are used / scored. Returns forecasts f[t+1] (NaN where none)."""
    n = len(y)
    Z = np.c_[np.ones(n), X]
    f = np.full(n, np.nan)
    XtX = np.zeros((Z.shape[1],) * 2); Xty = np.zeros(Z.shape[1]); m = 0
    for t in range(n - 1):
        s = t - 1  # newest pair whose outcome y[s+1] = y[t] is known at time t
        if s >= 0 and ok[s] and ok[s + 1] and np.all(np.isfinite(Z[s])) and np.isfinite(y[s + 1]):
            XtX += np.outer(Z[s], Z[s]); Xty += Z[s] * y[s + 1]; m += 1
        if m >= min_train and ok[t] and ok[t + 1] and np.all(np.isfinite(Z[t])):
            b = np.linalg.lstsq(XtX, Xty, rcond=None)[0]
            f[t + 1] = Z[t] @ b
    return f


def qlike(f, r):
    h = np.maximum(f, 1e-4) ** 2 * math.pi / 2
    return np.log(h) + r ** 2 / h, h


def term_series(asset, name, days):
    """Pre-registered extra regressor aligned to `days` (value usable at the close of day t), or None if data missing."""
    n = len(days)
    if name == "V1":
        ev = C.event_days()
        if not ev:
            return None
        # event-day indicator for the forecast day t+1, known in advance -> stored at row t
        nxt = [days[i + 1] if i + 1 < n else None for i in range(n)]
        return np.array([[1.0 if (x in ev) else 0.0] for x in nxt])
    if name == "V3":
        if not C.have("d_btc_dvol_1d"):
            return None
        v = C.value_series("d_btc_dvol_1d", "close")
        return np.array([[v[x] / 100 / math.sqrt(365)] if x in v else [np.nan] for x in days])
    if name == "V4":
        if not C.have("b_btc_funding_8h_v"):
            return None
        raw = {}
        for r in C.pit.series("b_btc_funding_8h_v"):
            d = C.D(r["t"])
            if d < C.HOLD and r.get("funding_rate_8h") is not None:
                raw.setdefault(d, []).append(r["funding_rate_8h"])
        lvl = {d: np.mean(v) * 3 * 365 * 100 for d, v in raw.items()}
        out = []
        for x in days:
            a, b = lvl.get(x), lvl.get(x - dt.timedelta(days=7))
            out.append([a, a - b] if a is not None and b is not None else [np.nan, np.nan])
        return np.array(out, float)
    if name == "V5":
        if not C.have("g_gpr_1d"):
            return None
        # point-in-time: on day x use only GPR rows with available_at <= x 00:00 UTC (published with a lag)
        rows = [(r["available_at"], C.D(r["t"]), r["gprd"]) for r in C.pit.series("g_gpr_1d") if r.get("gprd") is not None]
        rows.sort(key=lambda z: z[1])
        vals = np.array([z[2] for z in rows]); avail = [z[0] for z in rows]
        out, j = [], -1
        for x in days:
            cut = x.isoformat() + "T00:00:00Z"
            while j + 1 < len(rows) and avail[j + 1] <= cut:
                j += 1
            if j < 90:
                out.append([np.nan]); continue
            w = vals[j - 90:j]
            sd = w.std(ddof=1)
            out.append([(vals[j] - w.mean()) / sd] if sd > 0 else [np.nan])
        return np.array(out)
    raise KeyError(name)


TESTS = [("V1", "gold"), ("V1", "btc"), ("V2", "gold"), ("V2", "btc"), ("V3", "btc"), ("V4", "btc"), ("V5", "gold"),
         ("V6", "gold"), ("V6", "btc")]


def run_test(name, asset):
    days, r, pk = prices(asset)
    y = np.abs(r)
    base_X = har_design(y)
    if name == "V2":
        aug_X = har_design(pk)
        ok = np.isfinite(base_X).all(1) & np.isfinite(aug_X).all(1)
    elif name == "V6":
        return dict(status="pending GDELT data (Stage 6 H6 runs it)")
    else:
        T = term_series(asset, name, days)
        if T is None:
            return dict(status="pending data ingestion")
        aug_X = np.c_[base_X, T]
        ok = np.isfinite(aug_X).all(1)
    fb = walk_forward(base_X, y, ok)
    fa = walk_forward(aug_X, y, ok)
    s0 = ASSETS[asset]["score_from"]
    sel = np.array([d >= s0 for d in days]) & np.isfinite(fb) & np.isfinite(fa) & np.isfinite(r)
    lb, hb = qlike(fb, r); la, ha = qlike(fa, r)
    diff = (lb - la)[sel]
    p, mean, ci = C.block_boot_p(diff, 20)
    calib = {}
    for k, h in (("base", hb), ("aug", ha)):
        xs, ys = h[sel], (r ** 2)[sel]
        calib[k] = float(np.polyfit(xs, ys, 1)[0])
    scored = [d for d, s in zip(days, sel) if s]
    return dict(status="run", n=int(sel.sum()), first=str(scored[0]), last=str(scored[-1]),
                qlike_base=float(lb[sel].mean()), qlike_aug=float(la[sel].mean()),
                gain=mean, gain_ci90=ci, p=p, calib_slope=calib)


def main():
    res = {f"{n} {a}": run_test(n, a) for n, a in TESTS}
    adj = C.holm({k: v.get("p", float("nan")) for k, v in res.items()})
    pending = [k for k, v in res.items() if v["status"] != "run"]
    # Worst case for the tests already run: every pending test gets p = 0 (most conservative Holm multiplier).
    worst = C.holm({k: (v["p"] if v["status"] == "run" else 0.0) for k, v in res.items()})
    for k, v in res.items():
        v["p_holm_partial"] = adj[k]
        v["p_holm_worst_case"] = worst[k] if v["status"] == "run" else float("nan")
        v["pass"] = bool(v["status"] == "run" and worst[k] < 0.05)  # final whatever the pending tests show
    out = dict(prereg="research/v2/PHASE1_PREREG.md (V2-P1) section 4", family_size=9,
               note="'pass' uses the worst-case Holm adjustment (pending tests counted with p = 0), so a pass or fail of a"
                    " test already run cannot change when the pending tests finish.",
               pending=pending, results=res)
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(os.path.join(OUT, "vol.json"), "w"), indent=1)
    for k, v in res.items():
        if v["status"] == "run":
            print(f"{k:9s} n={v['n']:5d} QLIKE base {v['qlike_base']:.4f} aug {v['qlike_aug']:.4f} gain {v['gain']:+.4f} "
                  f"p {v['p']:.3f} holm* {v['p_holm_partial']:.3f} calib {v['calib_slope']['base']:.2f}/{v['calib_slope']['aug']:.2f}")
        else:
            print(f"{k:9s} {v['status']}")


if __name__ == "__main__":
    main()
