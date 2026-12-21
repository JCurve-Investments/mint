#!/usr/bin/env python3
"""V3-VOL study (research/v3vol/PREREG.md). Development data only (< 2025-07-01).
Run: python3 research/v3vol/study.py  -> research/v3vol/out/results.json, out/forecasts_native_<asset>.csv
     python3 research/v3vol/study.py export -> research/v3/vol/out/forecasts_<asset>.csv (sim.py panel clock)"""
import os, sys, json, math, csv, datetime as dt
import numpy as np
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.special import gammaln

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "research", "v2", "p1"))
import common as C  # noqa: E402  (pit, HOLD, block_boot_p, holm, event_days)

pit = C.pit
HOLD = C.HOLD
OUT = os.path.join(HERE, "out")
DATA = os.path.join(HERE, "data")
UTC = dt.timezone.utc
SCORE_FROM = {"btc": dt.date(2020, 1, 1), "gold": dt.date(2013, 1, 2)}
PPY = {"btc": 365, "gold": 252}
MIN_TRAIN = 250
EPS_N = 0.001


# ---------------------------------------------------------------- data
def load_prices(asset):
    name = "y_btc" if asset == "btc" else "y_gold_fut_lh"
    p = C.daily(name, ("open", "high", "low", "close", "volume"))
    days = sorted(p)
    g = lambda f: np.array([np.nan if p[d][f] is None else float(p[d][f]) for d in days])
    return days, g("open"), g("high"), g("low"), g("close"), g("volume")


def asof(name, field, days, cut_of_day, agg=None):
    """Value of `field` for row t = latest store row with available_at <= cut_of_day(t) (ISO string), never >= HOLD."""
    rows = [(r["available_at"], r["t"], r.get(field)) for r in pit.series(name)
            if r.get(field) is not None and C.D(r["t"]) < HOLD]
    rows.sort()
    out, j = np.full(len(days), np.nan), -1
    for i, d in enumerate(days):
        cut = cut_of_day(d)
        while j + 1 < len(rows) and rows[j + 1][0] <= cut:
            j += 1
        if j >= 0:
            out[i] = float(rows[j][2])
    return out


def next_midnight(d):
    return (d + dt.timedelta(days=1)).isoformat() + "T00:00:00Z"


def read_csv(fn):
    with open(fn) as f:
        return list(csv.DictReader(f))


def gdelt(key, mode):
    fn = os.path.join(DATA, f"gdelt_{key}_{mode}.json")
    if not os.path.exists(fn):
        return None
    rows = json.load(open(fn))["rows"]
    out = {}
    for d, v in rows:
        dd = dt.date(int(d[:4]), int(d[4:6]), int(d[6:8]))
        if dd < HOLD:
            out[dd] = float(v)
    return out if len(out) > 300 else None


class Asset:
    def __init__(self, asset):
        self.asset = asset
        days, o, h, l, c, vol = load_prices(asset)
        self.days = days
        n = len(days)
        self.r = np.r_[np.nan, np.diff(np.log(c))]
        with np.errstate(divide="ignore", invalid="ignore"):
            pk = np.log(h / l) ** 2 / (4 * math.log(2))
        pk[~np.isfinite(pk) | (pk <= 0)] = np.nan
        self.pk_raw = pk
        self.vol = vol
        if asset == "btc":
            rv = {C.D(x["date"]): x for x in read_csv(os.path.join(DATA, "btc_rv_daily.csv"))}
            self.rvrow = rv
            first = min(rv)
            m = np.full(n, np.nan)
            for i, d in enumerate(days):
                if d in rv:
                    m[i] = float(rv[d]["rv"])
                elif d >= first:
                    m[i] = pk[i]  # rare day with < 200 bars: Parkinson variance (prereg section 4)
            self.m = m
            self.m[~np.isfinite(self.m) | (self.m <= 0)] = np.nan
        else:
            m = pk.copy()
            for i in range(n):
                if not np.isfinite(m[i]):
                    prev = pk[max(0, i - 60):i]
                    prev = prev[np.isfinite(prev)][-22:]
                    m[i] = np.median(prev) if len(prev) >= 5 else np.nan
            self.m = m
        self.cut = next_midnight  # row t usable from (t+1) 00:00 UTC on both assets
        self.terms = {}

    # ------------------------------------------------------------ term groups (columns known at close of t)
    def build_terms(self):
        a, n, d = self.asset, len(self.days), self.days
        m, r = self.m, self.r
        sig = np.sqrt(np.array([np.nanmean(m[max(0, i - 21):i + 1]) if i >= 21 else np.nan for i in range(n)]))
        neg = np.minimum(r, 0) / sig
        neg5 = np.array([np.mean(neg[i - 4:i + 1]) if i >= 4 else np.nan for i in range(n)])
        self.terms["C2"] = np.c_[neg, neg5]
        # C3 implied variance
        if a == "btc":
            iv = asof("d_btc_dvol_1d", "close", d, self.cut)
            self.terms["C3"] = np.log((iv / 100) ** 2 / 365)[:, None]
        else:
            g = {C.D(x["date"]): float(x["close"]) for x in read_csv(os.path.join(DATA, "gvz_daily.csv"))}
            iv = np.array([g.get(x, np.nan) for x in d])
            self.terms["C3"] = np.log((iv / 100) ** 2 / 252)[:, None]
        # C4 positioning / liquidity
        if a == "btc":
            raw = {}
            for row in pit.series("b_btc_funding_8h_v"):
                dd = C.D(row["t"])
                if dd < HOLD and row.get("funding_rate_8h") is not None:
                    raw.setdefault(dd, []).append(float(row["funding_rate_8h"]))
            fl = {k: np.mean(v) * 3 * 365 * 100 for k, v in raw.items()}
            f0 = np.array([fl.get(x, np.nan) for x in d])
            f7 = np.array([fl.get(x - dt.timedelta(days=7), np.nan) for x in d])
            oi = asof("b_btc_oi_1d", "open_interest", d, self.cut)
            oi_by_t = {}
            for row in pit.series("b_btc_oi_1d"):
                dd = C.D(row["t"])
                if dd < HOLD and row.get("open_interest") is not None:
                    oi_by_t[dd] = float(row["open_interest"])
            oi0 = np.array([oi_by_t.get(x, np.nan) for x in d])
            oi7 = np.array([oi_by_t.get(x - dt.timedelta(days=7), np.nan) for x in d])
            qv = np.array([float(self.rvrow[x]["quote_vol"]) if x in self.rvrow else np.nan for x in d])
            tb = np.array([float(self.rvrow[x]["taker_buy_quote"]) if x in self.rvrow else np.nan for x in d])
            qv22 = np.array([np.nanmean(qv[i - 21:i + 1]) if i >= 21 else np.nan for i in range(n)])
            with np.errstate(divide="ignore", invalid="ignore"):
                self.terms["C4"] = np.c_[np.abs(f0), np.abs(f0 - f7), np.log(oi0 / oi7), np.log(qv / qv22),
                                         np.abs(tb / qv - 0.5)]
            del oi
        else:
            v = np.where(self.vol > 0, self.vol, np.nan)
            v22 = np.array([np.nanmean(v[i - 21:i + 1]) if i >= 21 else np.nan for i in range(n)])
            with np.errstate(divide="ignore", invalid="ignore"):
                self.terms["C4"] = np.log(v / v22)[:, None]
        # C5 macro / cross-asset
        vix = asof("y_vix_lh", "close", d, self.cut)
        ev = C.event_days()
        evn = np.array([1.0 if (i + 1 < n and d[i + 1] in ev) else 0.0 for i in range(n)])
        if a == "btc":  # next UTC day is d+1 even across weekends
            evn = np.array([1.0 if (x + dt.timedelta(days=1)) in ev else 0.0 for x in d])
        cols = [np.log((vix / 100) ** 2 / 252), evn]
        if a == "gold":
            rows = [(row["available_at"], C.D(row["t"]), row["gprd"]) for row in pit.series("g_gpr_1d")
                    if row.get("gprd") is not None and C.D(row["t"]) < HOLD]
            rows.sort(key=lambda z: z[1])
            vals = np.array([float(z[2]) for z in rows]); avail = [z[0] for z in rows]
            gp, j = [], -1
            for x in d:  # same as V2-P1 V5 (uses only rows available by x 00:00 UTC)
                cut = x.isoformat() + "T00:00:00Z"
                while j + 1 < len(rows) and avail[j + 1] <= cut:
                    j += 1
                if j < 90:
                    gp.append(np.nan); continue
                w = vals[j - 90:j]; sd = w.std(ddof=1)
                gp.append((vals[j] - w.mean()) / sd if sd > 0 else np.nan)
            cols.append(np.array(gp))
        self.terms["C5"] = np.column_stack(cols)
        # N news (GDELT)
        keys = ("btc", "btc_reg", "btc_hack") if a == "btc" else ("gold", "geo", "cb", "infl")
        own = keys[0]
        att = gdelt(own, "timelinevol"); tone = gdelt(own, "timelinetone")
        # PREREG addendum D: the Bitcoin theme queries never returned from GDELT -> own attention + tone only
        themes = [gdelt(k, "timelinevol") for k in keys[1:]] if a == "gold" else []
        if att is None or tone is None or any(t is None for t in themes):
            self.terms["N"] = None
        else:
            lag = 0 if a == "btc" else 1  # gold: GDELT day t-1 only (prereg section 2)
            def series(s):
                return np.array([s.get(x - dt.timedelta(days=lag), np.nan) for x in d])
            def abnormal(s):
                # calendar-day 90-day mean ending at the used day
                out = np.full(n, np.nan)
                for i, x in enumerate(d):
                    u = x - dt.timedelta(days=lag)
                    w = [s[u - dt.timedelta(days=k)] for k in range(1, 91) if (u - dt.timedelta(days=k)) in s]
                    if len(w) >= 60 and u in s:
                        out[i] = math.log((s[u] + EPS_N) / (np.mean(w) + EPS_N))
                return out
            def tone_dev(s):
                out = np.full(n, np.nan)
                for i, x in enumerate(d):
                    u = x - dt.timedelta(days=lag)
                    w = [s[u - dt.timedelta(days=k)] for k in range(1, 91) if (u - dt.timedelta(days=k)) in s]
                    if len(w) >= 60 and u in s:
                        out[i] = s[u] - np.mean(w)
                return out
            self.terms["N"] = np.column_stack([abnormal(att), series(tone), tone_dev(tone)] + [abnormal(t) for t in themes])
        return self


# ---------------------------------------------------------------- models
def har_log(m):
    n = len(m)
    X = np.full((n, 3), np.nan)
    lm = np.log(m)
    for t in range(21, n):
        w5, w22 = m[t - 4:t + 1], m[t - 21:t + 1]
        if np.isfinite(w22).sum() >= 18 and np.isfinite(w5).sum() >= 4 and np.isfinite(m[t]):
            X[t] = [lm[t], math.log(np.nanmean(w5)), math.log(np.nanmean(w22))]
    return X


def har_level(x):
    n = len(x)
    X = np.full((n, 3), np.nan)
    for t in range(21, n):
        if np.isfinite(x[t]):
            X[t] = [x[t], np.nanmean(x[t - 4:t + 1]), np.nanmean(x[t - 21:t + 1])]
    return X


def fwd_mean(x, h):
    """y[t] = mean x[t+1..t+h] (NaN if any missing or beyond the end)."""
    n = len(x)
    y = np.full(n, np.nan)
    for t in range(n - h):
        w = x[t + 1:t + 1 + h]
        if np.all(np.isfinite(w)):
            y[t] = w.mean()
    return y


def walk_log(X, m, r2, ok, h=1, min_train=MIN_TRAIN, freeze_at=None):
    """Log-HAR(-X): regress log mean m over next h on [1, X]. Forecast of mean r² over next h at row t:
    k * exp(Z_t b + s²/2), k = sum target_r2 / sum fitted-m over training pairs. Returns f[t] (forecast made at close t).
    freeze_at: index; if given, fit once on pairs whose window ended by that index and never refit."""
    n = len(m)
    Z = np.c_[np.ones(n), X]
    ym = fwd_mean(m, h); yr = fwd_mean(r2, h)
    with np.errstate(divide="ignore"):
        ly = np.log(ym)
    good = ok & np.all(np.isfinite(Z), 1)
    pair = good & np.isfinite(ly) & np.isfinite(yr)
    f = np.full(n, np.nan)
    p = Z.shape[1]
    XtX = np.zeros((p, p)); Xty = np.zeros(p); yy = 0.0; cnt = 0
    idx = []
    b = s2 = k = None
    frozen = False
    for t in range(n):
        s = t - h  # newest pair whose window (s+1..s+h) has ended by close t
        if not frozen and s >= 0 and pair[s]:
            XtX += np.outer(Z[s], Z[s]); Xty += Z[s] * ly[s]; yy += ly[s] ** 2; cnt += 1; idx.append(s)
        refit = not frozen and cnt >= min_train and (freeze_at is None or t >= freeze_at)
        if refit:
            b = np.linalg.solve(XtX + 1e-10 * np.eye(p), Xty)
            s2 = max((yy - b @ Xty) / max(cnt - p, 1), 0.0)
            ii = np.array(idx)
            fit = np.exp(Z[ii] @ b + s2 / 2)
            k = yr[ii].sum() / fit.sum()
            if freeze_at is not None:
                frozen = True
        if b is not None and good[t]:
            f[t] = k * math.exp(Z[t] @ b + s2 / 2)
    return f


def walk_level(X, y, r2, ok, h=1, min_train=MIN_TRAIN, freeze_at=None):
    """V2-P1 style linear HAR in |r| units: regress mean of y over next h on [1, X]; variance = f² π/2."""
    n = len(y)
    Z = np.c_[np.ones(n), X]
    ty = fwd_mean(y, h)
    good = ok & np.all(np.isfinite(Z), 1)
    pair = good & np.isfinite(ty)
    f = np.full(n, np.nan)
    p = Z.shape[1]
    XtX = np.zeros((p, p)); Xty = np.zeros(p); cnt = 0
    b = None; frozen = False
    for t in range(n):
        s = t - h
        if not frozen and s >= 0 and pair[s]:
            XtX += np.outer(Z[s], Z[s]); Xty += Z[s] * ty[s]; cnt += 1
        if not frozen and cnt >= min_train and (freeze_at is None or t >= freeze_at):
            b = np.linalg.lstsq(XtX, Xty, rcond=None)[0]
            if freeze_at is not None:
                frozen = True
        if b is not None and good[t]:
            f[t] = max(Z[t] @ b, 1e-4) ** 2 * math.pi / 2
    return f


def ewma(r, hl=20):
    lam = 0.5 ** (1 / hl)
    v, out = np.nan, np.full(len(r), np.nan)
    for i, x in enumerate(r):
        if np.isfinite(x):
            v = x * x if v != v else lam * v + (1 - lam) * x * x
        out[i] = v
    return out


def garch_filter(par, e, gjr):
    om, al, ga, be = par[:4]
    e2 = e ** 2
    x = al * e2 + (ga * e2 * (e < 0) if gjr else 0.0)
    v0 = np.mean(e2[:50])
    # sigma2[t+1] = om + x[t] + be*sigma2[t]; sigma2[0] = v0
    zi = np.array([be * v0])
    s = lfilter([1.0], [1.0, -be], om + x, zi=zi)[0]
    return np.r_[v0, s]  # s[t] is the variance for t+1


def garch_nll(par, e, gjr):
    om, al, ga, be, nu = par
    if om <= 0 or al < 0 or be < 0 or nu <= 2.05 or (gjr and (ga < -al)) or al + be + (ga / 2 if gjr else 0) >= 0.999:
        return 1e10
    s = garch_filter(par, e, gjr)[:-1]
    z2 = e ** 2 / s
    ll = (gammaln((nu + 1) / 2) - gammaln(nu / 2) - 0.5 * np.log(math.pi * (nu - 2)) - 0.5 * np.log(s)
          - (nu + 1) / 2 * np.log1p(z2 / (nu - 2)))
    return -ll.sum()


def garch_walk(r, start_idx, gjr, every=22, freeze_at=None, hs=(1, 5, 21)):
    """Returns {h: forecast of mean r² over next h} at each row (scaled back from %)."""
    n = len(r)
    e_all = np.where(np.isfinite(r), r, 0.0) * 100
    first = int(np.argmax(np.isfinite(r)))
    out = {h: np.full(n, np.nan) for h in hs}
    par = np.array([0.05, 0.08, 0.04 if gjr else 0.0, 0.88, 6.0])
    last_fit = -10 ** 9
    for t in range(max(start_idx, first + 500), n):
        if (freeze_at is None and t - last_fit >= every) or (freeze_at is not None and last_fit < 0 and t >= freeze_at):
            e = e_all[first:t + 1]
            res = minimize(garch_nll, par, args=(e, gjr), method="Nelder-Mead",
                           options=dict(maxiter=3000, xatol=1e-6, fatol=1e-4))
            if res.fun < 1e9:
                par = res.x
            last_fit = t
        s_next = garch_filter(par, e_all[first:t + 1], gjr)[-1]
        om, al, ga, be = par[:4]
        pers = al + be + (ga / 2 if gjr else 0)
        lr = om / (1 - pers)
        for h in hs:
            k = np.arange(h)
            path = lr + (s_next - lr) * pers ** k
            out[h][t] = path.mean() / 1e4
    return out


def qlike(h, r2):
    return np.log(h) + r2 / h


# ---------------------------------------------------------------- study
def models_for(A, h=1, freeze_at=None, which=None):
    """Forecasts (mean r² over next h, made at close t) for every model id."""
    m, r = A.m, A.r
    r2 = r ** 2
    base = har_log(m)
    T = A.terms
    out = {}
    def okx(*arrs):
        ok = np.isfinite(base).all(1) & np.isfinite(r)
        for x in arrs:
            ok &= np.isfinite(x).all(1)
        return ok
    groups = {"C2": [T["C2"]], "C3": [T["C3"]], "C4": [T["C4"]], "C5": [T["C5"]]}
    groups["C7"] = [T["C2"], T["C3"], T["C4"], T["C5"]]
    specs = {"C1": []}
    specs.update(groups)
    if T.get("N") is not None:
        specs["C1+N"] = [T["N"]]
        specs["C7+N"] = groups["C7"] + [T["N"]]
    for k, extra in specs.items():
        if which and k not in which:
            continue
        X = np.column_stack([base] + extra) if extra else base
        out[k] = (walk_log(X, m, r2, okx(X), h=h, freeze_at=freeze_at), okx(X))
    return out


def same_rows_pair(A, base_id, cand_id, h=1):
    """Base and candidate fitted on the rows where the candidate's terms exist (prereg 'same rows' rule)."""
    m, r = A.m, A.r
    r2 = r ** 2
    T = A.terms
    hb = har_log(m)
    def cols(i):
        if i == "C1":
            return []
        if i == "C7":
            return [T["C2"], T["C3"], T["C4"], T["C5"]]
        if i == "C1+N":
            return [T["N"]]
        if i == "C7+N":
            return [T["C2"], T["C3"], T["C4"], T["C5"], T["N"]]
        return [T[i]]
    cand_cols = cols(cand_id)
    Xc = np.column_stack([hb] + cand_cols) if cand_cols else hb
    ok = np.isfinite(Xc).all(1) & np.isfinite(r) & np.isfinite(A.pk_raw if base_id == "B2" else r)
    if base_id == "B2":
        y = np.abs(r)
        Xb = har_level(np.sqrt(A.pk_raw))  # V2-P1 V2: Parkinson range in |r| units, same lags
        ok &= np.isfinite(Xb).all(1)
        fb = walk_level(Xb, y, r2, ok, h=h)
    else:
        bc = cols(base_id)
        Xb = np.column_stack([hb] + bc) if bc else hb
        fb = walk_log(Xb, m, r2, ok, h=h)
    fc = walk_log(Xc, m, r2, ok, h=h)
    return fb, fc, ok


def score(A, fb, fc, label_b, label_c, start=None):
    """Forecasts are stored at the row of the close where they are made (t); the target is r² of the NEXT session."""
    r2 = np.r_[A.r[1:] ** 2, np.nan]
    s0 = start or SCORE_FROM[A.asset]
    sel = np.array([d >= s0 for d in A.days]) & np.isfinite(fb) & np.isfinite(fc) & np.isfinite(r2)
    lb, lc = qlike(fb[sel], r2[sel]), qlike(fc[sel], r2[sel])
    p, mean, ci = C.block_boot_p(lb - lc, 20)
    days = [d for d, s in zip(A.days, sel) if s]
    def calib(h):
        y = r2[sel]
        b = np.polyfit(h, y, 1)
        rho = np.corrcoef(np.log(h), np.log(y + 1e-12))[0, 1]
        return dict(mz_slope=float(b[0]), mz_r2=float(np.corrcoef(h, y)[0, 1] ** 2), corr_log=float(rho))
    out = dict(base=label_b, cand=label_c, n=int(sel.sum()), first=str(days[0]) if days else None,
               last=str(days[-1]) if days else None, qlike_base=float(lb.mean()), qlike_cand=float(lc.mean()),
               gain=mean, gain_ci90=ci, p=p, calib_base=calib(fb[sel]), calib_cand=calib(fc[sel]))
    if A.asset == "btc":
        rv = A.m[1:]; rvn = np.r_[rv, np.nan]  # RV of the forecast day (t+1)
        s2 = sel & np.isfinite(rvn)
        out["qlike_rv_base"] = float(qlike(fb[s2], rvn[s2]).mean())
        out["qlike_rv_cand"] = float(qlike(fc[s2], rvn[s2]).mean())
    return out, sel


TESTS = [("T1", "btc", "B2", "C1"), ("T2", "gold", "B2", "C1"), ("T3", "btc", "C1", "C2"), ("T4", "gold", "C1", "C2"),
         ("T5", "btc", "C1", "C3"), ("T6", "gold", "C1", "C3"), ("T7", "btc", "C1", "C4"), ("T8", "gold", "C1", "C4"),
         ("T9", "btc", "C1", "C5"), ("T10", "gold", "C1", "C5"), ("T11", "btc", "C1", "C1+N"),
         ("T12", "gold", "C1", "C1+N"), ("T13", "btc", "C7", "C7+N"), ("T14", "gold", "C7", "C7+N"),
         ("T15", "btc", "BEST", "C7"), ("T16", "gold", "BEST", "C7")]


def baselines(A, ok, h=1, hs=(1,)):
    """B0-B4 forecasts of mean r² over next h, fitted on all rows (they use prices only)."""
    r = A.r; r2 = r ** 2
    okp = np.isfinite(r)
    out = {}
    ew = ewma(r)
    out["B0_ewma20"] = ew.copy()
    out["B1_har_abs"] = walk_level(har_level(np.abs(r)), np.abs(r), r2, okp & np.isfinite(har_level(np.abs(r))).all(1), h=h)
    Xb = har_level(np.sqrt(A.pk_raw))
    out["B2_range_har"] = walk_level(Xb, np.abs(r), r2, okp & np.isfinite(Xb).all(1), h=h)
    start_idx = max(0, int(np.searchsorted(np.array(A.days), SCORE_FROM[A.asset])) - 2)
    out["B3_garch"] = garch_walk(r, start_idx, False, hs=(h,))[h]
    out["B4_gjr"] = garch_walk(r, start_idx, True, hs=(h,))[h]
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    res, native = {}, {}
    assets = {a: Asset(a).build_terms() for a in ("btc", "gold")}
    for a, A in assets.items():
        print(a, "rows", len(A.days), "news", A.terms.get("N") is not None, flush=True)
    for tid, a, b, c in TESTS:
        A = assets[a]
        if c.endswith("+N") and A.terms.get("N") is None:
            res[tid] = dict(status="pending GDELT data"); continue
        if b == "BEST":
            m, r = A.m, A.r
            fc_all = models_for(A, which={"C7"})["C7"]
            fc, ok = fc_all
            B = baselines(A, ok)
            r2 = np.r_[r[1:] ** 2, np.nan]  # next-session target
            s0 = SCORE_FROM[a]
            common = np.array([d >= s0 for d in A.days]) & np.isfinite(fc) & np.isfinite(r2)
            for v in B.values():
                common &= np.isfinite(v)
            ql = {k: float(qlike(v[common], r2[common]).mean()) for k, v in B.items()}
            best = min(ql, key=ql.get)
            out, _ = score(A, np.where(common, B[best], np.nan), np.where(common, fc, np.nan), best, c)
            out["baseline_qlike"] = ql
            out["qlike_C7_same_rows"] = float(qlike(fc[common], r2[common]).mean())
            native[a] = dict(B=B, C7=fc, days=A.days)
        else:
            fb, fc, ok = same_rows_pair(A, b, c)
            out, _ = score(A, fb, fc, b, c)
        out["status"] = "run"; out["asset"] = a
        res[tid] = out
        print(tid, a, b, "vs", c, f"n={out['n']} {out['first']}..{out['last']} gain {out['gain']:+.4f} p {out['p']:.4f}", flush=True)
    adj = C.holm({k: v.get("p", float("nan")) for k, v in res.items()})
    worst = C.holm({k: (v["p"] if v["status"] == "run" else 0.0) for k, v in res.items()})
    for k, v in res.items():
        v["p_holm"] = adj[k]
        v["p_holm_worst_case"] = worst[k] if v["status"] == "run" else float("nan")
        v["pass"] = bool(v["status"] == "run" and worst[k] < 0.05)
    nominated = {}
    for a, (tf, tn, t1) in {"btc": ("T15", "T13", "T1"), "gold": ("T16", "T14", "T2")}.items():
        if res[tf]["pass"]:
            nominated[a] = "C7+N" if res[tn]["pass"] else "C7"
        elif res[t1]["pass"]:
            nominated[a] = "C1"
        else:
            nominated[a] = "B2_range_har" if a == "btc" else "B0_ewma20"
    pending = [k for k, v in res.items() if v["status"] != "run"]
    json.dump(dict(prereg="research/v3vol/PREREG.md (V3-VOL)", family_size=16, pending=pending,
                   nominated=nominated if not pending else None, nominated_if_pending_fail=nominated, results=res), open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({k: (v.get("gain"), v.get("p"), v.get("p_holm_worst_case"), v.get("pass")) for k, v in res.items()}, indent=0))


EXPORT_MODELS = ["B0_ewma20", "B1_har_abs", "B2_range_har", "B2_range_har_frozen", "B3_garch", "C1", "C1_frozen", "C7", "C7_frozen",
                 "C7+N", "C7+N_frozen"]


def export():
    """research/v3/vol/out/forecasts_<asset>.csv on the sim.py panel clock (INTERFACE.md section 2)."""
    sys.path.insert(0, os.path.join(ROOT, "research", "timemachine"))
    import sim
    dest = os.path.join(ROOT, "research", "v3", "vol", "out")
    os.makedirs(dest, exist_ok=True)
    _r = json.load(open(os.path.join(OUT, "results.json"))); nominated = _r.get("nominated") or _r.get("nominated_if_pending_fail") or {}
    for a in ("btc", "gold"):
        A = Asset(a).build_terms()
        days = np.array(A.days)
        fz = int(np.searchsorted(days, dt.date(2019, 12, 31), side="right")) - 1  # last row <= 2019-12-31
        f = {}
        for h in (1, 5, 21):
            r = A.r; r2 = r ** 2; okp = np.isfinite(r)
            f[("B0_ewma20", h)] = ewma(r)
            X1 = har_level(np.abs(r)); f[("B1_har_abs", h)] = walk_level(X1, np.abs(r), r2, okp & np.isfinite(X1).all(1), h=h)
            X2 = har_level(np.sqrt(A.pk_raw)); f[("B2_range_har", h)] = walk_level(X2, np.abs(r), r2, okp & np.isfinite(X2).all(1), h=h)
            f[("B2_range_har_frozen", h)] = walk_level(X2, np.abs(r), r2, okp & np.isfinite(X2).all(1), h=h, freeze_at=fz)
            f[("B3_garch", h)] = garch_walk(r, fz - 400, False, hs=(h,))[h]
            for k in ("C1", "C7", "C7+N"):
                if k == "C7+N" and A.terms.get("N") is None:
                    continue
                live = models_for(A, h=h, which={k})[k]
                f[(k, h)] = live[0]
                late = k != "C1"  # terms that start after 2019: frozen on the first 365 usable rows (prereg section 8)
                X = np.column_stack([har_log(A.m)] + ([] if k == "C1" else [A.terms[g] for g in ("C2", "C3", "C4", "C5")]
                                                    + ([A.terms["N"]] if k == "C7+N" else [])))
                f[(k + "_frozen", h)] = walk_log(X, A.m, r2, live[1], h=h, min_train=365 if late else MIN_TRAIN, freeze_at=fz)
        Dp = sim.Data(a, start="2019-06-01")
        idx = {d.isoformat(): i for i, d in enumerate(A.days)}
        ppy = PPY[a]
        fn = os.path.join(dest, f"forecasts_{a}.csv")
        with open(fn, "w") as out:
            out.write("date,model,nominated,vol_1d,vol_5d,vol_21d,close_date\n")
            for mdl in EXPORT_MODELS:
                if (mdl, 1) not in f:
                    continue
                for i, d in enumerate(Dp.days):
                    cd = Dp.close_date[i]
                    j = idx.get(cd) if cd else None
                    if j is None:
                        continue
                    vals = [f[(mdl, h)][j] for h in (1, 5, 21)]
                    if not np.all(np.isfinite(vals)):
                        continue
                    nom = 1 if nominated.get(a) in (mdl, mdl.replace("_frozen", "")) else 0
                    out.write(f"{d.isoformat()},{mdl},{nom}," + ",".join(f"{math.sqrt(v * ppy):.6f}" for v in vals) + f",{cd}\n")
        print("wrote", fn, flush=True)
        # native-clock copy for scoring (h=1 only) next to the study
        with open(os.path.join(OUT, f"forecasts_native_{a}.csv"), "w") as out:
            ks = [m for m in EXPORT_MODELS if (m, 1) in f]
            out.write("close_date,r_next," + ",".join(ks) + "\n")
            for j, d in enumerate(A.days):
                if d < dt.date(2012, 1, 1):
                    continue
                rn = A.r[j + 1] if j + 1 < len(A.days) else float("nan")
                out.write(d.isoformat() + f",{rn:.8g}," + ",".join(f"{f[(m, 1)][j]:.8g}" for m in ks) + "\n")


if __name__ == "__main__":
    export() if sys.argv[1:] == ["export"] else main()
