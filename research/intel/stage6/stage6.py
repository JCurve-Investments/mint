"""Stage 6: does EVENT information predict BTC and gold returns or volatility over 1-10 days, beyond price-only models?
Implements PREREG.md exactly (development data only, < 2025-07-01). Walk-forward, expanding windows, no future information.
Run: python3 research/intel/stage6/stage6.py   -> results.json (+ short console summary)."""
import os, sys, json, math, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../../..")
sys.path.insert(0, ROOT + "/research/timemachine/data")
import pit  # noqa: E402

HOLD = dt.date(2025, 7, 1); SPLIT_EV = dt.date(2024, 3, 8); SPLIT_GD = dt.date(2021, 4, 1); GD0 = dt.date(2017, 4, 1)
HS = (1, 3, 5, 10); H0 = 5; COST = {"BTC": 0.0010, "Gold": 0.0012}
RNG = np.random.default_rng(20261221); NB = 5000; BLOCK = 20
D = lambda s: dt.date.fromisoformat(s[:10])

# ------------------------------------------------------------------ data
from zoneinfo import ZoneInfo
NYZ = ZoneInfo("America/New_York")

def dst_fix(d):
    """Yahoo futures/index bars (GC=F, DX-Y.NYB) are stamped 00:00 New York time; the PIT store converted them with the
    fetch-time (EST) offset, so during US daylight saving time every bar is labelled ONE DAY EARLY (Sundays appear, Fridays
    vanish). True trading date = stored date + 1 whenever New York is on EDT at 00:00 of that next day. Verified: daily return
    correlation with GLD 0.49 (stored dates) -> 0.90 (fixed), and no weekend bars remain."""
    n = d + dt.timedelta(1)
    return n if dt.datetime(n.year, n.month, n.day, tzinfo=NYZ).utcoffset() == dt.timedelta(hours=-4) else d

def prices(name, start):
    # The PIT store was repaired on 21 Dec 2026 (Phase 0); apply dst_fix only to an unrepaired (legacy) file,
    # recognised by its Sunday bars, so results are identical on either store and the fix is never applied twice.
    legacy = name.startswith(("y_gold_fut", "y_dxy")) and any(D(r["t"]).weekday() == 6 for r in pit.series(name))
    fx = dst_fix if legacy else (lambda d: d)
    rows = [(fx(D(r["t"])), r["close"]) for r in pit.series(name) if r["close"] and r["close"] > 0]
    rows = sorted((d, c) for d, c in rows if start <= d < HOLD)
    d = [x for x, _ in rows]; p = np.array([c for _, c in rows], float)
    return d, p

class Asset:
    def __init__(self, name, series, start, train0):
        self.name = name; self.d, self.p = prices(series, start); self.ix = {x: i for i, x in enumerate(self.d)}
        lp = np.log(self.p); n = len(lp); self.n = n
        self.r = np.r_[np.nan, np.diff(lp)]
        self.s20 = np.full(n, np.nan); self.s250 = np.full(n, np.nan)
        for i in range(20, n): self.s20[i] = np.std(self.r[i - 19:i + 1], ddof=1)
        for i in range(250, n): self.s250[i] = np.std(self.r[i - 249:i + 1], ddof=1)
        self.tr20 = np.full(n, np.nan); self.tr20[20:] = (lp[20:] - lp[:-20]) / (self.s20[20:] * math.sqrt(20))
        self.M = np.full(n, np.nan)    # 5-bar move ending at i, scaled by sigma at i
        self.M[5:] = (lp[5:] - lp[:-5]) / (self.s20[5:] * math.sqrt(5))
        self.fwd = {h: np.r_[lp[h:] - lp[:-h], np.full(h, np.nan)] for h in HS}
        self.train0 = self.ix_on_or_after(train0)
        self.base = {h: self._baseline(h) for h in HS}
        self.mu = {h: self._drift(h) for h in HS}

    def ix_on_or_after(self, day):
        for i, x in enumerate(self.d):
            if x >= day: return i
        return None

    def _baseline(self, h):
        """Walk-forward OLS forecast of R(i,h) from [1, trend20, sigma20], fitted on rows j <= i-h (outcome closed)."""
        X = np.c_[np.ones(self.n), self.tr20, self.s20]; y = self.fwd[h]
        return wf_ols(X, y, lag=h, start=self.train0, min_n=250)

    def _drift(self, h):
        y = self.fwd[h].copy(); ok = ~np.isnan(y); ok[:self.train0] = False
        c = np.cumsum(np.where(ok, y, 0)); k = np.cumsum(ok); out = np.full(self.n, np.nan)
        for i in range(self.n):
            j = i - h
            if j >= 0 and k[j] > 50: out[i] = c[j] / k[j]
        return out


def wf_ols(X, y, lag, start, min_n, ridge=1e-9):
    """Expanding-window OLS forecast for each row i using rows j in [start, i-lag] with complete data."""
    n, k = X.shape; ok = ~np.isnan(y) & ~np.isnan(X).any(1); ok[:start] = False
    Xz = np.where(ok[:, None], X, 0); yz = np.where(ok, y, 0)
    cxx = np.cumsum(Xz[:, :, None] * Xz[:, None, :], 0); cxy = np.cumsum(Xz * yz[:, None], 0); cn = np.cumsum(ok)
    out = np.full(n, np.nan)
    for i in range(n):
        j = i - lag
        if j < 0 or cn[j] < min_n or np.isnan(X[i]).any(): continue
        b = np.linalg.solve(cxx[j] + ridge * np.eye(k), cxy[j]); out[i] = X[i] @ b
    return out


def wf_coef(X, y, lag, start, min_n):
    """Like wf_ols but returns the coefficient vector available at each row."""
    n, k = X.shape; ok = ~np.isnan(y) & ~np.isnan(X).any(1); ok[:start] = False
    Xz = np.where(ok[:, None], X, 0); yz = np.where(ok, y, 0)
    cxx = np.cumsum(Xz[:, :, None] * Xz[:, None, :], 0); cxy = np.cumsum(Xz * yz[:, None], 0); cn = np.cumsum(ok)
    out = np.full((n, k), np.nan)
    for i in range(n):
        j = i - lag
        if j >= 0 and cn[j] >= min_n: out[i] = np.linalg.solve(cxx[j] + 1e-12 * np.eye(k), cxy[j])
    return out

# ------------------------------------------------------------------ statistics
def blocks_from_dates(dates):
    d0 = min(dates); return np.array([(x - d0).days // BLOCK for x in dates])

def boot_p(diff, dates=None, n_obs_block=None):
    """Centred block bootstrap, one-sided p for mean(diff) > 0, and 95% CI of the mean.
    Event samples: resample 20-calendar-day bins. Daily samples: circular blocks of 20 observations."""
    diff = np.asarray(diff, float); n = len(diff); obs = diff.mean()
    if dates is not None:
        b = blocks_from_dates(dates); ub = np.unique(b); groups = [np.where(b == u)[0] for u in ub]
        means = np.empty(NB)
        for k in range(NB):
            pick = RNG.integers(0, len(groups), len(groups)); idx = np.concatenate([groups[g] for g in pick]); means[k] = diff[idx].mean()
    else:
        L = BLOCK; nb = int(np.ceil(n / L)); means = np.empty(NB)
        for k in range(NB):
            st = RNG.integers(0, n, nb); idx = ((st[:, None] + np.arange(L)[None, :]) % n).ravel()[:n]; means[k] = diff[idx].mean()
    p = float(np.mean(means - obs >= obs)); lo, hi = np.percentile(means, [2.5, 97.5])
    return float(obs), p, [float(lo), float(hi)]

def binom_p(k, n):
    """One-sided P(X >= k), X ~ Bin(n, 0.5)."""
    return float(sum(math.comb(n, j) for j in range(k, n + 1)) / 2 ** n) if n else 1.0

def holm(ps):
    keys = sorted(ps, key=lambda k: ps[k]); m = len(keys); out, run = {}, 0.0
    for r, k in enumerate(keys):
        run = max(run, min(1.0, (m - r) * ps[k])); out[k] = run
    return out

def Phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))

def score_returns(y, f_model, f_base, mu, s, dates):
    """MSE improvement (base - model), hit rates vs drift, Brier skill. Arrays aligned on evaluation rows."""
    y, fm, fb, mu, s = map(lambda a: np.asarray(a, float), (y, f_model, f_base, mu, s))
    d = (y - fb) ** 2 - (y - fm) ** 2; obs, p, ci = boot_p(d, dates)
    tgt = np.sign(y - mu); hm = np.sign(fm - mu) == tgt; hb = np.sign(fb - mu) == tgt
    pm = np.array([Phi(a / b) for a, b in zip(fm, s)]); pb = np.array([Phi(a / b) for a, b in zip(fb, s)]); up = (y > 0).astype(float)
    bm, bb = np.mean((pm - up) ** 2), np.mean((pb - up) ** 2)
    disc_m, disc_b = int(np.sum(hm & ~hb)), int(np.sum(hb & ~hm))
    return {"n": int(len(y)), "mse_base": float(np.mean((y - fb) ** 2)), "mse_model": float(np.mean((y - fm) ** 2)),
            "mse_gain": obs, "mse_gain_ci": ci, "p": p, "rel_mse_gain_pct": float(100 * obs / np.mean((y - fb) ** 2)),
            "hit_model": float(hm.mean()), "hit_base": float(hb.mean()), "hit_model_binom_p": binom_p(int(hm.sum()), len(y)),
            "mcnemar_p": binom_p(disc_m, disc_m + disc_b), "brier_model": float(bm), "brier_base": float(bb),
            "brier_skill_vs_base": float(1 - bm / bb) if bb else None}

def pnl(sig, y, cost, dates):
    """Net P&L per trade of trading sign(sig) over the window with return y (log), round-trip cost 2*cost."""
    sig, y = np.asarray(sig, float), np.asarray(y, float); m = sig != 0
    if m.sum() < 3: return {"n": int(m.sum())}
    net = np.sign(sig[m]) * y[m] - 2 * cost; obs, p, ci = boot_p(net, [x for x, k in zip(dates, m) if k])
    return {"n": int(m.sum()), "mean_net_bp": round(1e4 * obs, 1), "ci_bp": [round(1e4 * ci[0], 1), round(1e4 * ci[1], 1)],
            "gross_bp": round(1e4 * float(np.mean(np.sign(sig[m]) * y[m])), 1), "win": float(np.mean(net > 0)), "p_gt0": p}

# ------------------------------------------------------------------ context
def funding_ctx(asset):
    rows = [(pit.parse(r["available_at"]).date(), r["funding_rate_8h"]) for r in pit.series("b_btc_funding_8h")]
    by = {}
    for d, v in rows: by.setdefault(d, []).append(v)
    days = sorted(by); daily = {d: np.mean(by[d]) for d in days}
    out = np.full(asset.n, np.nan)
    for i, d in enumerate(asset.d):
        past = [daily[x] for x in days if x <= d and x > d - dt.timedelta(days=372)]   # funding known by close of d
        if len(past) < 120: continue
        m7 = np.mean(past[-7:]); out[i] = (m7 - np.mean(past)) / (np.std(past) + 1e-12)
    return out

def cot_ctx(asset):
    rows = [(pit.parse(r["available_at"]).date(), (r["mm_long"] - r["mm_short"]) / r["open_interest"]) for r in pit.series("c_gold_cot")]
    out = np.full(asset.n, np.nan); j = 0; hist = []
    for i, d in enumerate(asset.d):
        while j < len(rows) and rows[j][0] <= d: hist.append(rows[j][1]); j += 1   # available by 00:00 of d <= close of d
        if len(hist) >= 156:
            w = hist[-156:]; out[i] = np.mean(np.array(w) <= w[-1]) - 0.5
    return out

# ------------------------------------------------------------------ GDELT
QB = ["btc", "btc_reg", "btc_etf", "btc_hack"]; QG = ["gold", "geo", "cb", "infl"]

def gdelt():
    G, gaps = {}, {}
    days = [dt.date(2017, 1, 1) + dt.timedelta(k) for k in range((dt.date(2025, 6, 30) - dt.date(2017, 1, 1)).days + 1)]
    for q in QB + QG:
        for mode in ("timelinevol", "timelinetone"):
            fn = f"{HERE}/data/gdelt_{q}_{mode}.json"
            if not os.path.exists(fn): gaps[f"{q}_{mode}"] = "missing file"; continue
            x = json.load(open(fn)); m = {dt.date(int(a[:4]), int(a[4:6]), int(a[6:8])): v for a, v in x["rows"]}
            v = np.array([m.get(d, np.nan) for d in days], float)
            gaps[f"{q}_{mode}"] = int(np.isnan(v).sum()); G[(q, mode)] = v
    A, T = {}, {}
    for q in QB + QG:
        if (q, "timelinevol") in G:
            lv = np.log(np.where(G[(q, "timelinevol")] > 0, G[(q, "timelinevol")], np.nan)); n = len(lv)
            dev = np.full(n, np.nan)
            for i in range(28, n):
                ref = lv[[i - 7, i - 14, i - 21, i - 28]]
                if np.isfinite(lv[i]) and np.isfinite(ref).sum() >= 3: dev[i] = lv[i] - np.nanmedian(ref)
            a = np.full(n, np.nan)
            for i in range(118, n):
                w = dev[i - 90:i]; w = w[np.isfinite(w)]
                if np.isfinite(dev[i]) and len(w) >= 60: a[i] = dev[i] / (np.std(w) + 1e-9)
            A[q] = a
        if (q, "timelinetone") in G:
            t = G[(q, "timelinetone")]; n = len(t); z = np.full(n, np.nan)
            for i in range(28, n):
                w = t[i - 28:i]; w = w[np.isfinite(w)]
                if np.isfinite(t[i]) and len(w) >= 20: z[i] = (t[i] - w.mean()) / (w.std() + 1e-9)
            T[q] = z
    def comp(qs):
        arr = np.array([A[q] for q in qs if q in A])
        with np.errstate(all="ignore"): return np.nanmean(arr, 0) if len(arr) else np.full(len(days), np.nan)
    return {"days": days, "ix": {d: i for i, d in enumerate(days)}, "A": A, "T": T, "A_btc": comp(QB), "A_gold": comp(QG), "gaps": gaps}

# ------------------------------------------------------------------ HAR / QLIKE
def har(asset, extra, start_day, min_n=250):
    """Walk-forward HAR on |r|: row t forecasts |r_{t+1}|. extra = array aligned with rows (value known at decision t) or None."""
    a = np.abs(asset.r); n = asset.n
    m5 = np.full(n, np.nan); m22 = np.full(n, np.nan)
    for i in range(22, n): m5[i] = np.mean(a[i - 4:i + 1]); m22[i] = np.mean(a[i - 21:i + 1])
    y = np.r_[a[1:], np.nan]
    cols = [np.ones(n), a, m5, m22] + ([extra] if extra is not None else [])
    X = np.c_[tuple(cols)]; st = asset.ix_on_or_after(start_day)
    f = wf_ols(X, y, lag=1, start=st, min_n=min_n)
    h = np.maximum(f, 1e-4) ** 2 * math.pi / 2
    # 5-day: sqrt(sum r^2 over t+1..t+5) regressed directly
    r2 = asset.r ** 2; y5 = np.full(n, np.nan)
    for i in range(n - 5): y5[i] = math.sqrt(np.sum(r2[i + 1:i + 6]))
    f5 = wf_ols(X, y5, lag=5, start=st, min_n=min_n); h5 = np.maximum(f5, 1e-4) ** 2 * math.pi / 2
    return h, h5, y5

def qlike(h, r2): return np.log(h) + r2 / h

def vol_test(asset, extra, start_day, eval_from, label, flag=None):
    hb, hb5, y5 = har(asset, None if extra is None else None, start_day)
    hm, hm5, _ = har(asset, extra, start_day)
    r2n = np.r_[asset.r[1:] ** 2, np.nan]
    rows = [i for i in range(asset.n) if asset.d[i] >= eval_from and np.isfinite(hb[i]) and np.isfinite(hm[i]) and np.isfinite(r2n[i])
            and i + 1 < asset.n]
    d = qlike(hb[rows], r2n[rows]) - qlike(hm[rows], r2n[rows]); obs, p, ci = boot_p(d)
    rows5 = [i for i in rows if np.isfinite(y5[i]) and np.isfinite(hb5[i]) and np.isfinite(hm5[i])]
    d5 = qlike(hb5[rows5], y5[rows5] ** 2) - qlike(hm5[rows5], y5[rows5] ** 2); o5, p5, c5 = boot_p(d5)
    rr = np.r_[asset.r[1:], np.nan][rows]
    zb, zm = rr / np.sqrt(hb[rows]), rr / np.sqrt(hm[rows])
    extra_out = {}
    if flag is not None:   # realised / forecast variance on flagged rows (next day is a release day or a spike day) vs others
        fl = np.asarray(flag)[rows] > 0.5; q = r2n[rows] / hb[rows]
        extra_out = {"var_ratio_flagged_base": float(q[fl].mean()), "var_ratio_other_base": float(q[~fl].mean()), "n_flagged": int(fl.sum()),
                     "median_ratio_flagged": float(np.median(q[fl])), "median_ratio_other": float(np.median(q[~fl]))}
    return {**extra_out, "label": label, "n": len(rows), "qlike_gain": obs, "ci": ci, "p": p, "qlike_base": float(np.mean(qlike(hb[rows], r2n[rows]))),
            "qlike5_gain": o5, "qlike5_ci": c5, "qlike5_p": p5,
            "sizing_std_z_base": float(np.std(zb)), "sizing_std_z_model": float(np.std(zm)),
            "sizing_kurt_base": float(np.mean(zb ** 4) / np.mean(zb ** 2) ** 2), "sizing_kurt_model": float(np.mean(zm ** 4) / np.mean(zm ** 2) ** 2)}

# ------------------------------------------------------------------ main
def main():
    ev_all = json.load(open(HERE + "/data/events.json"))
    BTC = Asset("BTC", "y_btc", dt.date(2014, 9, 17), dt.date(2015, 1, 1))
    GLD = Asset("Gold", "y_gold_fut_lh", dt.date(2000, 8, 29), dt.date(2001, 1, 1))
    ctx = {"BTC": funding_ctx(BTC), "Gold": cot_ctx(GLD)}
    G = gdelt()
    R = {"prereg": "PREREG.md", "gdelt_gaps": G["gaps"], "primary": {}, "secondary": {}, "pnl": {}, "diagnostics": {}}
    prim, sec = {}, {}
    for A in (BTC, GLD):
        an = A.name; C = ctx[an]
        # ---------------- event table
        EV = []
        for e in ev_all:
            d = D(e["date"])
            if d not in A.ix: continue
            i = A.ix[d]
            EV.append(dict(e, d=d, i=i, i4=i + 1 if an == "Gold" else i))
        R["diagnostics"][f"{an} event days"] = len(EV)
        for h in HS:
            hk = f"h{h}"
            # residuals of the walk-forward baseline
            def res(i): return A.fwd[h][i] - A.base[h][i]
            rows = []
            for k, e in enumerate(EV):
                i = e["i"]
                if not (np.isfinite(A.fwd[h][i]) and np.isfinite(A.base[h][i])): continue
                prior = [x for x in EV[:k] if x["i"] + h <= i and np.isfinite(A.fwd[h][x["i"]]) and np.isfinite(A.base[h][x["i"]])]
                f_base = A.base[h][i]; f1 = f2 = f3 = f3c = None
                # generic all-day coefficients for H3/H4 comparators (rows j <= i-h)
                if len(prior) >= 15:
                    zz = np.array([x["z"] for x in prior]); ee = np.array([res(x["i"]) for x in prior])
                    beta = (zz @ ee) / (zz @ zz); f1 = f_base + beta * e["z"]
                    cc = np.array([C[x["i"]] for x in prior]); okc = np.isfinite(cc)
                    if okc.sum() >= 15 and np.isfinite(C[i]):
                        Xc = np.c_[zz[okc], zz[okc] * cc[okc]]; bc = np.linalg.lstsq(Xc, ee[okc], rcond=None)[0]
                        f2 = f_base + bc[0] * e["z"] + bc[1] * e["z"] * C[i]
                    mm = np.array([A.M[x["i"] - 1] for x in prior]); okm = np.isfinite(mm)
                    if okm.sum() >= 15 and np.isfinite(A.M[i - 1]):
                        dev_ = (mm[okm] @ ee[okm]) / (mm[okm] @ mm[okm]); f3 = f_base + dev_ * A.M[i - 1]
                rows.append(dict(k=k, d=e["d"], i=i, z=e["z"], cat=e["cat"], y=A.fwd[h][i], fb=f_base, f1=f1, f2=f2, f3=f3, mu=A.mu[h][i]))
            # generic M coefficient (all days) and day-0 continuation
            Mlag = np.r_[np.nan, A.M[:-1]]                                # move over the 5 bars ending at i-1
            resid_all = A.fwd[h] - A.base[h]
            gM = wf_coef(Mlag[:, None], resid_all, lag=h, start=A.train0, min_n=250)[:, 0]
            # H4: day-0 return standardised by sigma20 at i-1; gold window starts at i+1
            r0 = A.r / np.r_[np.nan, A.s20[:-1]]
            if an == "Gold":
                y4 = np.r_[A.fwd[h][1:], np.nan]; b4 = np.r_[A.base[h][1:], np.nan]; mu4 = np.r_[A.mu[h][1:], np.nan]; lag4 = h + 1
            else:
                y4, b4, mu4, lag4 = A.fwd[h], A.base[h], A.mu[h], h
            gK = wf_coef(r0[:, None], y4 - b4, lag=lag4, start=A.train0, min_n=250)[:, 0]
            rows4 = []
            for k, e in enumerate(EV):
                i = e["i"]
                if not (np.isfinite(y4[i]) and np.isfinite(b4[i]) and np.isfinite(r0[i]) and np.isfinite(gK[i])): continue
                prior = [x for x in EV[:k] if x["i"] + lag4 <= i and np.isfinite(y4[x["i"]]) and np.isfinite(b4[x["i"]]) and np.isfinite(r0[x["i"]])]
                fc = b4[i] + gK[i] * r0[i]; fm = None
                if len(prior) >= 15:
                    xx = np.array([r0[x["i"]] for x in prior]); ee = np.array([y4[x["i"]] - b4[x["i"]] for x in prior])
                    fm = b4[i] + (xx @ ee) / (xx @ xx) * r0[i]
                rows4.append(dict(d=e["d"], y=y4[i], fb=fc, fm=fm, mu=mu4[i], sig=r0[i] * ((xx @ ee) / (xx @ xx)) if fm is not None else 0))
            # residual sd for Brier (expanding, base residuals before each row)
            sd_all = np.nanstd(resid_all[A.train0:A.ix_on_or_after(SPLIT_EV) - h])   # Brier scale from earlier data only
            def evalset(rs, fk, bk, later=True):
                rs = [r for r in rs if r.get(fk) is not None and r.get(bk) is not None and np.isfinite(r["mu"])]
                rs = [r for r in rs if (r["d"] >= SPLIT_EV) == later]
                if len(rs) < 8: return None
                return score_returns([r["y"] for r in rs], [r[fk] for r in rs], [r[bk] for r in rs], [r["mu"] for r in rs],
                                     [sd_all] * len(rs), [r["d"] for r in rs])
            for r in rows:
                r["f3c"] = r["fb"] + gM[r["i"]] * A.M[r["i"] - 1] if np.isfinite(gM[r["i"]]) and np.isfinite(A.M[r["i"] - 1]) else None
                r["f2b"] = r["f1"] if r["f2"] is not None else None
            tests = {"H1": (rows, "f1", "fb"), "H2": (rows, "f2", "f2b"), "H3": (rows, "f3", "f3c"), "H4": (rows4, "fm", "fb")}
            for hyp, (rs, fk, bk) in tests.items():
                later, early = evalset(rs, fk, bk, True), evalset(rs, fk, bk, False)
                key = f"{hyp} {an} {hk}"
                tgt = prim if h == H0 else sec
                if later: tgt[key] = later["p"]
                (R["primary"] if h == H0 else R["secondary"])[key] = {"later_half": later, "earlier_half_diag": early}
            # tradable rules, later half
            if h == H0:
                L = [r for r in rows if r["d"] >= SPLIT_EV and r["f1"] is not None]
                R["pnl"][f"H1 {an}"] = pnl([np.sign(r["f1"] - r["fb"]) * (abs(r["z"]) >= 0.25) for r in L], [r["y"] for r in L], COST[an], [r["d"] for r in L])
                L = [r for r in rows if r["d"] >= SPLIT_EV and r["f3"] is not None]
                R["pnl"][f"H3 {an}"] = pnl([np.sign(r["f3"] - r["fb"]) for r in L], [r["y"] for r in L], COST[an], [r["d"] for r in L])
                L = [r for r in rows4 if r["d"] >= SPLIT_EV and r["fm"] is not None]
                R["pnl"][f"H4 {an}"] = pnl([np.sign(r["sig"]) for r in L], [r["y"] for r in L], COST[an], [r["d"] for r in L])
                # matched placebo for H1: same z on random non-event days within +-30 days
                L = [r for r in rows if r["d"] >= SPLIT_EV and r["f1"] is not None]
                evd = {e["d"] for e in EV}
                obs = np.mean([(r["y"] - r["fb"]) ** 2 - (r["y"] - r["f1"]) ** 2 for r in L]) if L else np.nan
                plc = []
                for _ in range(500):
                    g = []
                    for r in L:
                        for _t in range(20):
                            j = r["i"] + int(RNG.integers(-30, 31))
                            if 0 <= j < A.n and A.d[j] not in evd and np.isfinite(A.fwd[h][j]) and np.isfinite(A.base[h][j]): break
                        else: continue
                        f1p = A.base[h][j] + (r["f1"] - r["fb"]); g.append((A.fwd[h][j] - A.base[h][j]) ** 2 - (A.fwd[h][j] - f1p) ** 2)
                    plc.append(np.mean(g))
                R["secondary"][f"H1 {an} placebo"] = {"obs_mse_gain": float(obs), "placebo_mean": float(np.mean(plc)),
                                                       "share_placebo_ge_obs": float(np.mean(np.array(plc) >= obs))}
                # per-category H1 (diagnostic)
                for cat in ("INFL", "NFP", "FOMC"):
                    sub = [r for r in rows if r["cat"] == cat and r["f1"] is not None and r["d"] >= SPLIT_EV]
                    if len(sub) >= 5:
                        R["diagnostics"][f"H1 {an} {cat} later corr(z,resid)"] = {"n": len(sub), "corr": float(np.corrcoef([r["z"] for r in sub], [r["y"] - r["fb"] for r in sub])[0, 1])}
                allz = [r for r in rows if r["f1"] is not None or True]
                R["diagnostics"][f"{an} h5 corr(z, resid) all dev events (in-sample, NOT evidence)"] = {
                    "n": len(allz), "corr": float(np.corrcoef([r["z"] for r in allz], [r["y"] - r["fb"] for r in allz])[0, 1])}
        # ---------------- H5 scheduled event-risk (variance)
        evday = np.zeros(A.n); evd = {e["d"] for e in EV}
        nxt = np.array([1.0 if (i + 1 < A.n and A.d[i + 1] in evd) else 0.0 for i in range(A.n)])   # known in advance
        out = vol_test(A, nxt, dt.date(2022, 2, 10), SPLIT_EV, "release-day dummy", flag=nxt)
        R["primary"][f"H5 {an}"] = out; prim[f"H5 {an}"] = out["p"]
        # ---------------- H6 GDELT attention (variance) and H7 direction
        Acomp = G["A_btc"] if an == "BTC" else G["A_gold"]
        def gd_at(arr, day, lagd=0):
            k = G["ix"].get(day - dt.timedelta(days=lagd)); return arr[k] if k is not None else np.nan
        # BTC row i (close of UTC day d) -> GDELT day d (complete at decision). Gold row i (bar d, decided at ~00:00 UTC of d+1
        # for the NEXT bar's variance) -> GDELT day d.  Direction (H7) gold: signal at trading row i' = GDELT day date(i')-1.
        for lagd, tag in ((0, ""), (1, " lag+1")):
            ex = np.array([gd_at(Acomp, A.d[i], lagd) for i in range(A.n)]); nmiss = int(np.sum(~np.isfinite(ex) & (np.array(A.d) >= GD0)))
            ex = np.where(np.isfinite(ex), ex, 0.0)
            out = vol_test(A, ex, GD0, SPLIT_GD, "GDELT attention composite" + tag, flag=(ex >= 2.0).astype(float)); out["missing_set_to_0"] = nmiss
            if tag: R["secondary"][f"H6 {an}{tag}"] = out; sec[f"H6 {an}{tag}"] = out["p"]
            elif np.isfinite(Acomp).any(): R["primary"][f"H6 {an}"] = out; prim[f"H6 {an}"] = out["p"]
            else: R.setdefault("not_tested", {})[f"H6 {an}"] = "no GDELT attention data for this asset (queries not fetched)"
        if an == "BTC":
            src, lagbase = G["T"].get("btc"), 0
        else:
            src, lagbase = G["A"].get("geo"), 1
        if src is None: R.setdefault("not_tested", {})[f"H7 {an}"] = "required GDELT query not fetched"
        if src is not None:
            for lagd, tag in ((lagbase, ""), (lagbase + 1, " lag+1")):
                s = np.array([gd_at(src, A.d[i], lagd) for i in range(A.n)])
                for h in HS:
                    resid = A.fwd[h] - A.base[h]
                    th = wf_coef(s[:, None], resid, lag=h, start=A.ix_on_or_after(GD0), min_n=250)[:, 0]
                    rows = [i for i in range(A.n) if A.d[i] >= GD0 and np.isfinite(s[i]) and np.isfinite(th[i]) and np.isfinite(A.fwd[h][i])
                            and np.isfinite(A.base[h][i]) and np.isfinite(A.mu[h][i])]
                    sd_all = np.nanstd(resid[A.train0:A.ix_on_or_after(SPLIT_GD) - h])
                    for later in (True, False):
                        rr = [i for i in rows if (A.d[i] >= SPLIT_GD) == later]
                        if len(rr) < 50: continue
                        fm = A.base[h][rr] + th[rr] * s[rr]
                        sc = score_returns(A.fwd[h][rr], fm, A.base[h][rr], A.mu[h][rr], [sd_all] * len(rr), None)
                        # daily overlapping rows: use circular blocks over observations instead of event bins
                        dd = (A.fwd[h][rr] - A.base[h][rr]) ** 2 - (A.fwd[h][rr] - fm) ** 2; o, p, ci = boot_p(dd)
                        sc.update(mse_gain=o, mse_gain_ci=ci, p=p, theta_last=float(th[rr][-1]))
                        key = f"H7 {an} h{h}{tag}"
                        slot = R["primary"] if (h == H0 and not tag) else R["secondary"]
                        slot.setdefault(key, {})["later_half" if later else "earlier_half_diag"] = sc
                        if later:
                            (prim if (h == H0 and not tag) else sec)[key] = p
                            if h == H0 and not tag:
                                sig = np.where(np.abs(s[rr]) >= 1, np.sign(th[rr] * s[rr]), 0)
                                nonover = list(range(0, len(rr), 5))   # non-overlapping 5-day trades
                                R["pnl"][f"H7 {an}"] = pnl(sig[nonover], A.fwd[h][rr][nonover], COST[an], [A.d[rr[j]] for j in nonover])
        # ---------------- H8 context k-NN vs headline matching
        R8 = h8(A, EV, Acomp, G, C, gd_at)
        for k_, v in R8.items():
            if k_.startswith("H8") and isinstance(v, dict) and "p" in v: R["primary"][k_] = v; prim[k_] = v["p"]
            else: R["diagnostics"][k_] = v
    R["gdelt_queries_used"] = sorted({q for q, _ in [(k.rsplit("_timeline", 1)[0], 0) for k, v in G["gaps"].items() if v != "missing file"]})
    R["n_primary_tested"] = len(prim)
    R["holm_primary"] = holm(prim); R["holm_secondary"] = holm(sec)
    R["pass"] = {k: v < 0.05 for k, v in R["holm_primary"].items()}
    json.dump(R, open(HERE + "/results.json", "w"), indent=1, default=lambda o: float(o) if isinstance(o, np.floating) else str(o))
    for k in sorted(prim): print(f"{k:22s} raw p={prim[k]:.3f} holm={R['holm_primary'][k]:.3f}")


def h8(A, EV, Acomp, G, C, gd_at, K=10, h=5):
    an = A.name; events = []
    for e in EV:   # gold macro events: entry at close D+1 (features include the day-D close and GDELT day D)
        events.append(dict(d=e["d"], i=e["i"] + (1 if an == "Gold" else 0), cat=e["cat"], z=e["z"], dayD=e["d"], kind="macro"))
    last = None
    for k, day in enumerate(G["days"]):
        a = Acomp[k]
        if not np.isfinite(a) or a < 2.0 or day >= HOLD: continue
        if last is not None and (day - last).days < 5: continue
        last = day
        qs = QB if an == "BTC" else QG
        best = max(qs, key=lambda q: G["A"][q][k] if q in G["A"] and np.isfinite(G["A"][q][k]) else -9)
        if an == "BTC": i = A.ix.get(day)
        else: i = next((A.ix[day + dt.timedelta(j)] for j in range(1, 6) if day + dt.timedelta(j) in A.ix), None)
        if i is None: continue
        events.append(dict(d=day, i=i, cat="G_" + best, z=0.0, dayD=day, kind="gdelt"))
    events.sort(key=lambda e: (e["i"], e["kind"]))
    lastcat = {}
    for e in events:
        i = e["i"]; jD = max(j for j in range(i + 1) if A.d[j] <= e["dayD"])
        nov = (e["dayD"] - lastcat[e["cat"]]).days if e["cat"] in lastcat else 365
        lastcat[e["cat"]] = e["dayD"]
        sc = A.s20[i] * math.sqrt(h)
        e.update(y=A.fwd[h][i], mu=A.mu[h][i], sc=sc,
                 x=[e["z"], abs(e["z"]), gd_at(Acomp, e["dayD"]), A.s20[i] / A.s250[i], A.tr20[i], A.M[jD - 1] if jD >= 1 else np.nan,
                    A.r[jD] / A.s20[jD - 1], math.log1p(min(nov, 365)), C[i] if np.isfinite(C[i]) else 0.0])
        e["x"] = [0.0 if not np.isfinite(v) else v for v in e["x"]]
        e["ok"] = np.isfinite(e["y"]) and np.isfinite(e["mu"]) and np.isfinite(sc)
    # unconditional price-only magnitude baseline: mean |R5|/(s20 sqrt5) over all past days with closed outcome
    ratio = np.abs(A.fwd[h]) / (A.s20 * math.sqrt(h)); okr = np.isfinite(ratio); okr[:A.train0] = False
    cr = np.cumsum(np.where(okr, ratio, 0)); cn = np.cumsum(okr)
    out = []
    for k, e in enumerate(events):
        if not e["ok"]: continue
        prior = [p for p in events[:k] if p["ok"] and p["i"] + h <= e["i"]]
        if len(prior) < 20: continue
        X = np.array([p["x"] for p in prior]); m, s = X.mean(0), X.std(0) + 1e-9
        dist = np.sqrt((((X - m) / s - (np.array(e["x"]) - m) / s) ** 2).sum(1)); nn = np.argsort(dist)[:K]
        dirs = np.array([p["y"] - p["mu"] for p in prior]); mags = np.array([abs(p["y"]) / p["sc"] for p in prior])
        same = [j for j, p in enumerate(prior) if p["cat"] == e["cat"]]
        hd = dirs[same].mean() if len(same) >= 3 else dirs.mean(); hm = mags[same].mean() if len(same) >= 3 else mags.mean()
        j = e["i"] - h; base_m = cr[j] / cn[j] if cn[j] > 0 else np.nan
        out.append(dict(d=e["d"], kind=e["kind"], y=e["y"], mu=e["mu"], sc=e["sc"], knn_dir=e["mu"] + dirs[nn].mean(), head_dir=e["mu"] + hd,
                        knn_mag=mags[nn].mean() * e["sc"], head_mag=hm * e["sc"], base_mag=base_m * e["sc"]))
    later = [o for o in out if o["d"] >= (SPLIT_EV if o["kind"] == "macro" else SPLIT_GD)]
    later.sort(key=lambda o: o["d"])
    res = {f"H8 {an} n_events_total": len(events), f"H8 {an} n_later": len(later)}
    if len(later) < 10: return res
    y = np.array([o["y"] for o in later]); dates = [o["d"] for o in later]; mu = np.array([o["mu"] for o in later])
    kd, hd = np.array([o["knn_dir"] for o in later]), np.array([o["head_dir"] for o in later])
    dd = (y - hd) ** 2 - (y - kd) ** 2; o_, p_, ci_ = boot_p(dd, dates)
    tgt = np.sign(y - mu)
    res[f"H8 {an} dir"] = {"n": len(y), "mse_gain_knn_vs_headline": o_, "ci": ci_, "p": p_,
                           "rel_gain_pct": float(100 * o_ / np.mean((y - hd) ** 2)),
                           "mse_knn_vs_drift_gain": float(np.mean((y - mu) ** 2) - np.mean((y - kd) ** 2)),
                           "mse_head_vs_drift_gain": float(np.mean((y - mu) ** 2) - np.mean((y - hd) ** 2)),
                           "hit_knn": float(np.mean(np.sign(kd - mu) == tgt)), "hit_head": float(np.mean(np.sign(hd - mu) == tgt)),
                           "hit_knn_binom_p": binom_p(int(np.sum(np.sign(kd - mu) == tgt)), len(y))}
    ay = np.abs(y); km, hm_, bm = (np.array([o[k] for o in later]) for k in ("knn_mag", "head_mag", "base_mag"))
    dm = (ay - hm_) ** 2 - (ay - km) ** 2; o2, p2, c2 = boot_p(dm, dates)
    res[f"H8 {an} mag"] = {"n": len(y), "mse_gain_knn_vs_headline": o2, "ci": c2, "p": p2, "rel_gain_pct": float(100 * o2 / np.mean((ay - hm_) ** 2)),
                           "mse_knn_vs_base_gain": float(np.mean((ay - bm) ** 2) - np.mean((ay - km) ** 2)),
                           "mse_head_vs_base_gain": float(np.mean((ay - bm) ** 2) - np.mean((ay - hm_) ** 2)),
                           "corr_knn_mag": float(np.corrcoef(km, ay)[0, 1]), "corr_head_mag": float(np.corrcoef(hm_, ay)[0, 1]),
                           "corr_base_mag": float(np.corrcoef(bm, ay)[0, 1])}
    sig = np.sign(kd - mu); res[f"H8 {an} pnl knn-dir"] = pnl(sig, y, COST[an], dates)
    return res


if __name__ == "__main__":
    main()
