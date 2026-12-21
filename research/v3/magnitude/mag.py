#!/usr/bin/env python3
"""MAG-1: calibrated magnitude ranges (research/v3/magnitude/MAGNITUDE_PREREG.md).

Run: python3 research/v3/magnitude/mag.py  ->  out/results.json, out/forecasts_<asset>.csv
Development data only (sim.Data end=2025-06-30 raises on the holdout). About a minute.
"""
import os, sys, math, json, bisect, csv, datetime as dt
import numpy as np
from scipy.stats import norm, chi2, spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "research", "timemachine"))
sys.path.insert(0, os.path.join(ROOT, "research", "timemachine", "data"))
sys.path.insert(0, os.path.join(ROOT, "research", "v2", "p1"))
import sim, pit  # noqa: E402
import common as C  # noqa: E402  (block_boot_p, holm, SEED)

OUT = os.path.join(HERE, "out")
END = "2025-06-30"
SCORE_FROM = dt.date(2020, 1, 1)
FROZEN_CUT = dt.date(2020, 1, 1)          # frozen fit uses outcomes known before this panel day
HS = (1, 5, 21)
LEV = (0.05, 0.25, 0.5, 0.75, 0.95)
ALEV = (0.25, 0.5, 0.75, 0.9)
MIN_FIT = MIN_Q = 250
JK = os.path.join(HERE, "data", "fomc_surprises_jk.csv")


# ----------------------------------------------------------------------------- data
class Rows:
    """Decision-row arrays for one asset on the Time Machine clock."""

    def __init__(self, asset):
        D = sim.Data(asset, end=END)
        self.asset, self.L = asset, D.cfg["lag"]
        DI = np.flatnonzero(D.decide)
        self.DI = DI
        self.day = [D.days[i] for i in DI]
        self.cd = [D.close_date[i] for i in DI]                       # latest known close (stamp) at each row
        n = self.n = len(DI)
        rk = D.ret_known[DI]
        self.r = np.log1p(rk)                                          # known log return of the latest close
        ex = np.log1p(D.ret_exec[DI])                                  # executed log return of this row
        self.R, self.S = {}, {}
        for h in HS:
            R = np.full(n, np.nan); S = np.full(n, np.nan)
            for m in range(n - h + 1):
                w = ex[m:m + h]
                if np.all(np.isfinite(w)):
                    R[m] = math.expm1(w.sum()); S[m] = math.sqrt((w ** 2).sum())
            self.R[h], self.S[h] = R, S
        # outcome of row m at horizon h is first known at row m + h + L
        self.known = {h: np.arange(n) + h + self.L for h in HS}
        # volatility proxy x of the latest known close
        price = D.cfg["price"]
        _, hl = pit.panel([price], field={price: "high"}, start="2014-09-18", end=END)
        _, lo = pit.panel([price], field={price: "low"}, start="2014-09-18", end=END)
        hi = np.array([np.nan if v is None else v for v in hl[price]], float)[DI]
        lw = np.array([np.nan if v is None else v for v in lo[price]], float)[DI]
        if asset == "btc":
            with np.errstate(divide="ignore", invalid="ignore"):
                x = np.sqrt(np.log(hi / lw) ** 2 / (4 * math.log(2)))
            bad = ~np.isfinite(x) | (x <= 0)
            x[bad] = np.abs(self.r[bad])
        else:
            x = np.abs(self.r)
        self.x = np.maximum(x, 1e-4)
        # volume (BTC liquidity)
        _, vol = pit.panel([price], field={price: "volume"}, start="2014-09-18", end=END)
        self.volume = np.array([np.nan if v is None else v for v in vol[price]], float)[DI]
        # EWMA sigma (half-life 20 decision days, as sim.ewvol) of known simple returns, per session
        lam, v = 0.5 ** (1 / 20), np.nan
        self.ewma = np.full(n, np.nan)
        for m, q in enumerate(rk):
            if np.isfinite(q):
                v = q * q if v != v else lam * v + (1 - lam) * q * q
            self.ewma[m] = math.sqrt(v) if v == v else np.nan
        # sd of the last 30 known returns (current MINT's sigma)
        self.sd30 = np.array([np.nanstd(rk[max(0, m - 29):m + 1]) if m >= 29 else np.nan for m in range(n)])
        self.score = np.array([d >= SCORE_FROM for d in self.day])
        self.events()

    def events(self):
        """Release dates (BTC: UTC date of the release time; gold: New York date) -> event rows."""
        from zoneinfo import ZoneInfo
        ny = ZoneInfo("America/New_York")
        rel = {}
        for name, typ in (("e_fomc_release", "FOMC"), ("e_cpi_release", "CPI"), ("e_nfp_release", "NFP")):
            for r in pit.series(name):
                t = pit.parse(r["t"])
                d = t.astimezone(dt.timezone.utc).date() if self.asset == "btc" else t.astimezone(ny).date()
                rel.setdefault(d.isoformat(), set()).add(typ)
        self.rel = rel
        self.set_calendar(set(rel))

    def set_calendar(self, dates):
        n, L = self.n, self.L
        self.cal = dates
        sess = [self.cd[m + 1 + L] if m + 1 + L < n else None for m in range(n)]   # date of the first executed close
        self.first_sess = sess
        self.pre = np.array([s in dates for s in sess])
        self.post = np.array([c in dates for c in self.cd])
        self.nev = {h: np.array([sum(1 for k in range(m + 1 + L, min(n, m + h + L + 1)) if self.cd[k] in dates)
                                 for m in range(n)]) for h in HS}

    def placebo_dates(self):
        """Each real release date moved 10 decision rows earlier (on this asset's close dates), skipping real dates."""
        idx = {c: i for i, c in enumerate(self.cd)}
        out = set()
        for d in self.rel:
            i = idx.get(d)
            if i is not None and i >= 10 and self.cd[i - 10] not in self.rel:
                out.add(self.cd[i - 10])
        return out


def har_features(R, extra=None):
    x = R.x
    n = len(x)
    m5 = np.array([x[max(0, m - 4):m + 1].mean() for m in range(n)])
    m22 = np.array([x[m - 21:m + 1].mean() if m >= 21 else np.nan for m in range(n)])
    F = np.c_[np.ones(n), np.log(x), np.log(m5), np.log(m22)]
    if extra is not None:
        F = np.c_[F, extra]
    return F


# ----------------------------------------------------------------------------- models
def walk_har(F, y, known, ok, frozen=False, frozen_rows=None):
    """Expanding OLS of y on F; forecast at row m uses rows j with known[j] <= m. Returns fitted y-hat (NaN if none).
    frozen: coefficients fitted once on rows j with known[j] < frozen_rows and never updated."""
    n, p = F.shape
    good = ok & np.all(np.isfinite(F), 1) & np.isfinite(y)
    order = np.argsort(known, kind="stable")
    XtX, Xty, cnt, k = np.zeros((p, p)), np.zeros(p), 0, 0
    out = np.full(n, np.nan)
    b = None
    if frozen:
        sel = good & (known < frozen_rows)
        if sel.sum() < MIN_FIT:
            return out
        b = np.linalg.lstsq(F[sel], y[sel], rcond=None)[0]
        okF = ok & np.all(np.isfinite(F), 1)
        out[okF] = F[okF] @ b
        return out
    for m in range(n):
        while k < n and known[order[k]] <= m:
            j = order[k]; k += 1
            if good[j]:
                XtX += np.outer(F[j], F[j]); Xty += F[j] * y[j]; cnt += 1
        if cnt >= MIN_FIT and ok[m] and np.all(np.isfinite(F[m])):
            if b is None or m % 1 == 0:
                b = np.linalg.solve(XtX + 1e-10 * np.eye(p), Xty)
            out[m] = F[m] @ b
    return out


def qlin(sorted_vals, tau):
    n = len(sorted_vals)
    pos = tau * (n - 1)
    i = int(math.floor(pos)); f = pos - i
    return sorted_vals[i] if i + 1 >= n else sorted_vals[i] * (1 - f) + sorted_vals[i + 1] * f


def expanding_quantiles(u, known, pool, levels, n_min=MIN_Q, frozen_before=None, groups=None, group_min=None):
    """Quantiles of u at each row m from rows j in `pool` with known[j] <= m (expanding).
    groups: optional int array; quantiles come from rows of the same group when that group has >= group_min, else pool.
    frozen_before: only rows with known[j] < frozen_before (fixed after that)."""
    n = len(u)
    out = np.full((n, len(levels)), np.nan)
    use = pool & np.isfinite(u)
    if frozen_before is not None:
        use &= known < frozen_before
    order = np.argsort(np.where(use, known, 10 ** 9), kind="stable")
    allv, grp = [], {}
    k = 0
    for m in range(n):
        while k < n and use[order[k]] and known[order[k]] <= m:
            j = order[k]; k += 1
            bisect.insort(allv, u[j])
            if groups is not None:
                bisect.insort(grp.setdefault(groups[j], []), u[j])
        src = allv
        if groups is not None and groups[m] >= 0:
            g = grp.get(groups[m], [])
            if len(g) >= group_min:
                src = g
        if len(src) >= n_min or (src is not allv and len(src) >= group_min):
            out[m] = [qlin(src, t) for t in levels]
    return out


def m1(R, h, extra=None, mask=None, frozen=False):
    """FHS-HAR: returns dict(sig, q (n x 5), aq (n x 4), u)."""
    F = har_features(R, extra)
    ok = np.ones(R.n, bool) if mask is None else mask
    y = np.log(np.maximum(R.S[h], 1e-5))
    cut = next((m for m, d in enumerate(R.day) if d >= FROZEN_CUT), R.n)
    yh = walk_har(F, y, R.known[h], ok, frozen=frozen, frozen_rows=cut)
    sig = np.exp(yh)
    if frozen:  # residuals from the frozen sigma on rows known before the cut
        pass
    u = R.R[h] / sig
    fb = cut if frozen else None
    qu = expanding_quantiles(u, R.known[h], ok, LEV, frozen_before=fb)
    qa = expanding_quantiles(np.abs(u), R.known[h], ok, ALEV, frozen_before=fb)
    return dict(sig=sig, u=u, q=qu * sig[:, None], aq=qa * sig[:, None], uq=qu, uaq=qa)


def b_ewma(R, h):
    s = R.ewma * math.sqrt(h)
    q = s[:, None] * norm.ppf(LEV)[None, :]
    aq = s[:, None] * norm.ppf((1 + np.array(ALEV)) / 2)[None, :]
    return dict(sig=s, q=q, aq=aq)


def b_mint(R):
    s = R.sd30
    aq = np.c_[0.6 * s, s, 1.4 * s, np.full(R.n, np.nan)]
    return dict(sig=s, q=np.full((R.n, 5), np.nan), aq=aq)


def aci(R, h, base):
    """Adaptive conformal inference per level on M1's standardised residual quantiles (descriptive)."""
    gam = 0.005
    n = R.n
    u, known = base["u"], R.known[h]
    out = np.full((n, 5), np.nan)
    teff = np.array(LEV, float)
    hist = []                    # sorted residuals available
    order = np.argsort(known, kind="stable")
    pending = []                 # (known_row, j, quantile used at j)
    k = 0
    used = {}
    for m in range(n):
        while k < n and known[order[k]] <= m:
            j = order[k]; k += 1
            if np.isfinite(u[j]):
                if j in used:     # outcome of a forecast we made: update the effective levels
                    qj = used.pop(j)
                    teff += gam * (np.array(LEV) - (u[j] <= qj))
                    teff[:] = np.clip(teff, 0.001, 0.999)
                bisect.insort(hist, u[j])
        if len(hist) >= MIN_Q and np.isfinite(base["sig"][m]):
            qv = np.array([qlin(hist, t) for t in teff])
            out[m] = qv * base["sig"][m]
            used[m] = qv
    return dict(sig=base["sig"], q=out, aq=base["aq"])


def add_event(R, h, base1, baseh):
    """A_event: event-day variance multiplier from past h=1 residuals."""
    u1, known1 = base1["u"], R.known[1]
    n = R.n
    k2 = np.ones(n)
    order = np.argsort(known1, kind="stable")
    se = sn = 0.0; ce = cn = 0; k = 0
    for m in range(n):
        while k < n and known1[order[k]] <= m:
            j = order[k]; k += 1
            if np.isfinite(u1[j]):
                if R.pre[j]:
                    se += u1[j] ** 2; ce += 1
                else:
                    sn += u1[j] ** 2; cn += 1
        if ce >= 30 and cn > 0:
            k2[m] = (se / ce) / (sn / cn)
    var = baseh["sig"] ** 2 + R.nev[h] * (k2 - 1) * base1["sig"] ** 2
    sig = np.sqrt(np.maximum(var, 1e-12))
    return dict(sig=sig, q=baseh["uq"] * sig[:, None], aq=baseh["uaq"] * sig[:, None], k2=k2)


def add_post(R, h, base1, baseh):
    """A_post: residual quantiles from past post-event rows, split by event-day reaction size."""
    sig1_prev = np.r_[np.nan, base1["sig"][:-1]]
    big = np.abs(R.r) / sig1_prev >= 1.5
    groups = np.where(R.post, np.where(big, 1, 0), -1)
    u = baseh["u"]
    known = R.known[h]
    pool = R.post.copy()
    # pooled post-event quantiles (>= 60), bucket quantiles when the bucket has >= 30
    qp = expanding_quantiles(u, known, pool, LEV, n_min=60)
    qg = expanding_quantiles(u, known, pool, LEV, n_min=10 ** 9, groups=groups, group_min=30)
    ap = expanding_quantiles(np.abs(u), known, pool, ALEV, n_min=60)
    ag = expanding_quantiles(np.abs(u), known, pool, ALEV, n_min=10 ** 9, groups=groups, group_min=30)
    uq = np.where(np.isfinite(qg), qg, np.where(np.isfinite(qp), qp, baseh["uq"]))
    ua = np.where(np.isfinite(ag), ag, np.where(np.isfinite(ap), ap, baseh["uaq"]))
    uq = np.where(R.post[:, None], uq, baseh["uq"]); ua = np.where(R.post[:, None], ua, baseh["uaq"])
    return dict(sig=baseh["sig"], q=uq * baseh["sig"][:, None], aq=ua * baseh["sig"][:, None])


def iv_series(R):
    if R.asset == "btc":
        name, f = "d_btc_dvol_1d", "close"
    else:
        name, f = "y_gvz_lh", "close"
    days, p = pit.panel([name], field={name: f}, start="2014-09-18", end=END)
    v = np.array([np.nan if x is None else x for x in p[name]], float)[R.DI]
    return np.log(v / 100 / math.sqrt(365))


# ----------------------------------------------------------------------------- scoring
def pinball(q, y, levels=LEV):
    t = np.array(levels)[None, :]
    d = y[:, None] - q
    return np.mean(np.where(d >= 0, t * d, (t - 1) * d), 1)


def interval_score(lo, hi, y, alpha):
    return (hi - lo) + (2 / alpha) * np.maximum(lo - y, 0) + (2 / alpha) * np.maximum(y - hi, 0)


def kupiec(miss, p):
    n, x = len(miss), int(miss.sum())
    if x in (0, n):
        return float("nan")
    ph = x / n
    lr = -2 * ((n - x) * math.log(1 - p) + x * math.log(p) - (n - x) * math.log(1 - ph) - x * math.log(ph))
    return float(chi2.sf(lr, 1))


def christoffersen(miss):
    m = miss.astype(int)
    a, b = m[:-1], m[1:]
    n00 = int(((a == 0) & (b == 0)).sum()); n01 = int(((a == 0) & (b == 1)).sum())
    n10 = int(((a == 1) & (b == 0)).sum()); n11 = int(((a == 1) & (b == 1)).sum())
    if min(n00 + n01, n10 + n11) == 0 or (n01 + n11) == 0:
        return float("nan")
    p0, p1, p = n01 / (n00 + n01), n11 / (n10 + n11), (n01 + n11) / (n00 + n01 + n10 + n11)
    def ll(k, q):
        return k * math.log(q) if q > 0 else 0.0
    l0 = ll(n00 + n10, 1 - p) + ll(n01 + n11, p)
    l1 = ll(n00, 1 - p0) + ll(n01, p0) + ll(n10, 1 - p1) + ll(n11, p1)
    return float(chi2.sf(-2 * (l0 - l1), 1))


def describe(R, h, mod, rows):
    y = R.R[h]
    sel = rows & np.isfinite(y) & np.all(np.isfinite(mod["q"]), 1) if np.isfinite(mod["q"]).any() else rows & False
    out = {}
    if sel.sum():
        q = mod["q"][sel]; yy = y[sel]
        miss90 = (yy < q[:, 0]) | (yy > q[:, 4])
        out.update(n=int(sel.sum()), cov90=float(1 - miss90.mean()),
                   cov50=float(((yy >= q[:, 1]) & (yy <= q[:, 3])).mean()),
                   width90=float(np.mean(q[:, 4] - q[:, 0])),
                   pinball_norm=float(np.mean(pinball(q, yy) / (R.ewma[sel] * math.sqrt(h)))))
        if h == 1:
            out.update(kupiec_p=kupiec(miss90, 0.10), christoffersen_p=christoffersen(miss90))
    sa = rows & np.isfinite(y) & np.isfinite(mod["aq"][:, 0]) & np.isfinite(mod["aq"][:, 2])
    if sa.sum():
        a = np.abs(y[sa]); aq = mod["aq"][sa]
        out.update(n_abs=int(sa.sum()), abs_cov50=float(((a >= aq[:, 0]) & (a <= aq[:, 2])).mean()),
                   abs_median_err=float(np.mean(np.abs(a - aq[:, 1]))),
                   abs_below_q50=float((a <= aq[:, 1]).mean()))
        if np.isfinite(mod["aq"][sa][:, 3]).all():
            out["abs_cov90_upper"] = float((a <= aq[:, 3]).mean())
    return out


def compare(R, h, cand, comp, rows, block, kind="pinball"):
    y = R.R[h]
    norm_ = R.ewma * math.sqrt(h)
    if kind == "pinball":
        sel = rows & np.isfinite(y) & np.all(np.isfinite(cand["q"]), 1) & np.all(np.isfinite(comp["q"]), 1) & np.isfinite(norm_)
        lc = pinball(cand["q"][sel], y[sel]) / norm_[sel]
        lb = pinball(comp["q"][sel], y[sel]) / norm_[sel]
    else:  # |R| 50% interval score + median pinball (vs current MINT)
        a = np.abs(y)
        def loss(mod, s):
            aq = mod["aq"][s]
            return interval_score(aq[:, 0], aq[:, 2], a[s], 0.5) + pinball(aq[:, [1]], a[s], (0.5,))
        sel = rows & np.isfinite(y) & np.all(np.isfinite(cand["aq"][:, :3]), 1) & np.all(np.isfinite(comp["aq"][:, :3]), 1) & np.isfinite(norm_)
        lc = loss(cand, sel) / norm_[sel]
        lb = loss(comp, sel) / norm_[sel]
    p, mean, ci = C.block_boot_p(lb - lc, block)
    return dict(n=int(sel.sum()), loss_candidate=float(lc.mean()), loss_comparator=float(lb.mean()),
                gain=mean, gain_pct=float(100 * mean / lb.mean()), ci90=ci, p=p,
                first=str(np.array(R.day)[sel][0]) if sel.sum() else None)


# ----------------------------------------------------------------------------- run
def run_asset(asset):
    R = Rows(asset)
    res = dict(asset=asset, rows=R.n, first_row=str(R.day[0]), last_row=str(R.day[-1]))
    M = {h: m1(R, h) for h in HS}
    Mf = {h: m1(R, h, frozen=True) for h in HS}
    B = {h: b_ewma(R, h) for h in HS}
    Bm = b_mint(R)
    A = {h: aci(R, h, M[h]) for h in HS}
    sc = R.score
    desc = {}
    for h in HS:
        desc[f"h{h}"] = {"B_ewma": describe(R, h, B[h], sc), "M1": describe(R, h, M[h], sc),
                         "M1_frozen": describe(R, h, Mf[h], sc), "M1_aci": describe(R, h, A[h], sc)}
    desc["h1"]["B_mint"] = describe(R, 1, Bm, sc)
    tests = {}
    tests["M1 vs B_ewma h1"] = compare(R, 1, M[1], B[1], sc, 20)
    tests["M1 vs B_ewma h5"] = compare(R, 5, M[5], B[5], sc, 20)
    tests["M1 vs B_mint h1"] = compare(R, 1, M[1], Bm, sc, 20, kind="abs")
    # events
    Ev = {h: add_event(R, h, M[1], M[h]) for h in HS}
    Po = {h: add_post(R, h, M[1], M[h]) for h in HS}
    tests["A_event vs M1 h1 (pre-event rows)"] = compare(R, 1, Ev[1], M[1], sc & R.pre, 10)
    tests["A_post vs M1 h5 (post-event rows)"] = compare(R, 5, Po[5], M[5], sc & R.post, 10)
    for h in HS:
        desc[f"h{h}"]["A_event (pre-event rows)"] = describe(R, h, Ev[h], sc & (R.nev[h] > 0))
        desc[f"h{h}"]["M1 (pre-event rows)"] = describe(R, h, M[h], sc & (R.nev[h] > 0))
        desc[f"h{h}"]["A_post (post-event rows)"] = describe(R, h, Po[h], sc & R.post)
        desc[f"h{h}"]["M1 (post-event rows)"] = describe(R, h, M[h], sc & R.post)
    res["event_k2_last"] = float(Ev[1]["k2"][R.score][-1])
    # placebo
    real_cal = set(R.cal)
    R.set_calendar(R.placebo_dates())
    PEv = add_event(R, 1, M[1], M[1]); PPo = add_post(R, 5, M[1], M[5])
    res["placebo"] = {"A_event h1": compare(R, 1, PEv, M[1], sc & R.pre, 10),
                      "A_post h5": compare(R, 5, PPo, M[5], sc & R.post, 10)}
    R.set_calendar(real_cal)
    # implied vol
    iv = iv_series(R)
    ivok = np.isfinite(iv)
    base_iv = m1(R, 5, mask=ivok)
    aug_iv = m1(R, 5, extra=iv, mask=ivok)
    tests["A_iv vs M1 h5 (IV rows)"] = compare(R, 5, aug_iv, base_iv, sc & ivok, 20)
    desc["h5"]["A_iv (IV rows)"] = describe(R, 5, aug_iv, sc & ivok)
    desc["h5"]["M1 (IV rows)"] = describe(R, 5, base_iv, sc & ivok)
    extra_models = {"A_event": Ev, "A_post": Po}
    if asset == "btc":
        v = R.volume
        lv = np.array([math.log(v[m] / np.nanmean(v[m - 22:m])) if m >= 22 and v[m] > 0 and np.nanmean(v[m - 22:m]) > 0 else np.nan
                       for m in range(R.n)])
        lok = np.isfinite(lv)
        base_l = m1(R, 1, mask=lok)
        aug_l = m1(R, 1, extra=lv, mask=lok)
        tests["A_liq vs M1 h1"] = compare(R, 1, aug_l, base_l, sc & lok, 20)
        desc["h1"]["A_liq"] = describe(R, 1, aug_l, sc & lok)
    res["describe"], res["tests"] = desc, tests
    res["done"] = done_frac(R, M)
    return R, res, dict(M=M, Mf=Mf, B=B, A=A, Ev=Ev, Po=Po, iv=(iv, ivok))


def done_frac(R, M):
    """Share of an event's move done on the event day (descriptive) + event-day size ratios + FOMC surprise link."""
    out = {}
    sig1 = np.r_[np.nan, M[1]["sig"][:-1]]   # forecast made the row before (scale only)
    rng = np.random.default_rng(C.SEED)
    for typ in ("ALL", "FOMC", "CPI", "NFP"):
        rows = [m for m in range(R.n) if R.post[m] and (typ == "ALL" or typ in R.rel.get(R.cd[m], ()))
                and m + 5 < R.n and np.isfinite(sig1[m])]
        if len(rows) < 20:
            continue
        e = np.array([R.r[m] / sig1[m] for m in rows])
        c = np.array([R.r[m + 1:m + 6].sum() / sig1[m] for m in rows])
        ok = np.isfinite(e) & np.isfinite(c)
        e, c = e[ok], c[ok]
        def slope(a, b):
            return float(np.sum(a * b) / np.sum(a * a))
        b = slope(e, c)
        bs = []
        for _ in range(2000):
            i = rng.integers(0, len(e), len(e))
            bs.append(slope(e[i], c[i]))
        lo, hi = np.quantile(bs, [0.05, 0.95])
        share = lambda x: 1 / (1 + x) if x > -1 else float("nan")
        out[typ] = dict(n=int(len(e)), beta=b, beta_ci90=[float(lo), float(hi)],
                        share_done_on_event_day=share(b), share_ci90=[share(hi), share(lo)],
                        median_abs_event_day_z=float(np.median(np.abs(e))))
    # event-day size ratio: realised |u1| on pre-event rows by type vs non-event rows
    u1 = np.abs(M[1]["u"])
    base = np.nanmedian(u1[(~R.pre) & np.isfinite(u1)])
    ratio = {"non-event median |u1|": float(base)}
    for typ in ("FOMC", "CPI", "NFP"):
        sel = np.array([R.pre[m] and typ in R.rel.get(R.first_sess[m] or "", ()) for m in range(R.n)]) & np.isfinite(u1)
        if sel.sum() >= 10:
            ratio[typ] = dict(n=int(sel.sum()), median_ratio=float(np.nanmedian(u1[sel]) / base),
                              rms_ratio=float(math.sqrt(np.nanmean(u1[sel] ** 2) / np.nanmean(u1[(~R.pre) & np.isfinite(u1)] ** 2))))
    out["event_day_size_ratio"] = ratio
    # FOMC surprise (JK |TFUT02|) vs |u| on the event day and the next 5 sessions
    if os.path.exists(JK):
        sur = {}
        for r in csv.DictReader(open(JK)):
            if "Unscheduled" in r["Event"] or not r["TFUT02"]:
                continue
            sur[r["start"][:10]] = abs(float(r["TFUT02"]))
        a, b1, b5 = [], [], []
        for m in range(R.n):
            s = R.first_sess[m]
            if R.pre[m] and s in sur and np.isfinite(u1[m]):
                a.append(sur[s]); b1.append(u1[m])
                u5 = abs(R.R[5][m + 1] / M[5]["sig"][m + 1]) if m + 1 < R.n and np.isfinite(M[5]["sig"][m + 1]) else np.nan
                b5.append(u5)
        a, b1, b5 = map(np.array, (a, b1, b5))
        k = np.isfinite(b5)
        if len(a) >= 10:
            out["fomc_surprise"] = dict(n=int(len(a)), spearman_event_day=float(spearmanr(a, b1)[0]),
                                        p_event_day=float(spearmanr(a, b1)[1]),
                                        n5=int(k.sum()), spearman_next5=float(spearmanr(a[k], b5[k])[0]),
                                        p_next5=float(spearmanr(a[k], b5[k])[1]))
    return out


class RowsLH(Rows):
    """MAG-1b: gold GC=F long history (y_gold_fut_lh) on the sim.py gold clock, data to 2014-01-31 only,
    FOMC mapped to the next New York session (the 13:30 ET settlement precedes the 14:00 ET statement)."""

    LAST = "2014-01-31"

    def __init__(self):
        self.asset, self.L = "gold", 1
        rows = [r for r in pit.series("y_gold_fut_lh") if r["t"][:10] <= self.LAST and r.get("close") and r["close"] > 0]
        c = np.array([r["close"] for r in rows], float)
        self.cd = [r["t"][:10] for r in rows]
        self.day = [dt.date.fromisoformat(r["available_at"][:10]) for r in rows]     # decision day (close known)
        n = self.n = len(c)
        self.DI = np.arange(n)
        rk = np.r_[np.nan, c[1:] / c[:-1] - 1]
        self.r = np.log1p(rk)
        ex = np.full(n, np.nan)
        for m in range(n - 1 - self.L):
            ex[m] = math.log(c[m + 1 + self.L] / c[m + self.L])
        self.R, self.S = {}, {}
        for h in HS:
            R = np.full(n, np.nan); S = np.full(n, np.nan)
            for m in range(n - h + 1):
                w = ex[m:m + h]
                if np.all(np.isfinite(w)):
                    R[m] = math.expm1(w.sum()); S[m] = math.sqrt((w ** 2).sum())
            self.R[h], self.S[h] = R, S
        self.known = {h: np.arange(n) + h + self.L for h in HS}
        self.x = np.maximum(np.abs(np.nan_to_num(self.r, nan=1e-4)), 1e-4)
        self.volume = np.full(n, np.nan)
        lam, v = 0.5 ** (1 / 20), np.nan
        self.ewma = np.full(n, np.nan)
        for m, q in enumerate(rk):
            if np.isfinite(q):
                v = q * q if v != v else lam * v + (1 - lam) * q * q
            self.ewma[m] = math.sqrt(v) if v == v else np.nan
        self.sd30 = np.array([np.nanstd(rk[max(0, m - 29):m + 1]) if m >= 29 else np.nan for m in range(n)])
        self.score = np.array([dt.date(2003, 7, 1) <= d <= dt.date(2013, 12, 31) for d in self.day])
        self.events()

    def events(self):
        from zoneinfo import ZoneInfo
        ny = ZoneInfo("America/New_York")
        nxt = {self.cd[i]: self.cd[i + 1] for i in range(self.n - 1)}
        trading = set(self.cd)
        rel = {}
        for name, typ in (("e_fomc_release", "FOMC"), ("e_cpi_release", "CPI"), ("e_nfp_release", "NFP")):
            for r in pit.series(name):
                d = pit.parse(r["t"]).astimezone(ny).date().isoformat()
                if typ == "FOMC":
                    if d not in nxt:
                        continue
                    d = nxt[d]
                elif d not in trading:
                    continue
                rel.setdefault(d, set()).add(typ)
        self.rel = rel
        self.set_calendar(set(rel))


def run_mag1b():
    R = RowsLH()
    M = {h: m1(R, h) for h in HS}
    Ev = add_event(R, 1, M[1], M[1])
    sc = R.score
    t14 = compare(R, 1, Ev, M[1], sc & R.pre, 10)
    d = {"A_event (pre-event rows)": describe(R, 1, Ev, sc & R.pre), "M1 (pre-event rows)": describe(R, 1, M[1], sc & R.pre),
         "M1 (all rows)": describe(R, 1, M[1], sc)}
    real = set(R.cal)
    R.set_calendar(R.placebo_dates())
    pl = compare(R, 1, add_event(R, 1, M[1], M[1]), M[1], sc & R.pre, 10)
    R.set_calendar(real)
    k2 = Ev["k2"][sc]
    return dict(test=t14, placebo=pl, describe=d, k2_range=[float(np.min(k2)), float(np.max(k2))], k2_last=float(k2[-1]),
                done=done_frac(R, M), rows_scored=int(sc.sum()))


TEST_ORDER = [("gold", "M1 vs B_ewma h1"), ("btc", "M1 vs B_ewma h1"), ("gold", "M1 vs B_ewma h5"), ("btc", "M1 vs B_ewma h5"),
              ("gold", "M1 vs B_mint h1"), ("btc", "M1 vs B_mint h1"),
              ("gold", "A_event vs M1 h1 (pre-event rows)"), ("btc", "A_event vs M1 h1 (pre-event rows)"),
              ("gold", "A_post vs M1 h5 (post-event rows)"), ("btc", "A_post vs M1 h5 (post-event rows)"),
              ("gold", "A_iv vs M1 h5 (IV rows)"), ("btc", "A_iv vs M1 h5 (IV rows)"), ("btc", "A_liq vs M1 h1")]


def cov_ok(d, h):
    c = d.get("cov90")
    if c is None:
        return False
    return (0.87 <= c <= 0.93) if h == 1 else (0.85 <= c <= 0.95)


def gate(results):
    pv = {f"T{i + 1} {a} {t}": results[a]["tests"][t]["p"] for i, (a, t) in enumerate(TEST_ORDER)}
    adj = C.holm(pv)
    table = {}
    for i, (a, t) in enumerate(TEST_ORDER):
        key = f"T{i + 1} {a} {t}"
        r = results[a]["tests"][t]
        h = 5 if "h5" in t else 1
        d = results[a]["describe"][f"h{h}"]
        cand = {"M1 vs B_ewma h1": "M1", "M1 vs B_ewma h5": "M1", "M1 vs B_mint h1": "M1",
                "A_event vs M1 h1 (pre-event rows)": "A_event (pre-event rows)",
                "A_post vs M1 h5 (post-event rows)": "A_post (post-event rows)",
                "A_iv vs M1 h5 (IV rows)": "A_iv (IV rows)", "A_liq vs M1 h1": "A_liq"}[t]
        cov = d[cand].get("cov90")
        ok_cov = cov_ok(d[cand], h)
        placebo_ok = True
        if t.startswith("A_event"):
            placebo_ok = results[a]["placebo"]["A_event h1"]["p"] >= 0.05
        if t.startswith("A_post"):
            placebo_ok = results[a]["placebo"]["A_post h5"]["p"] >= 0.05
        table[key] = dict(asset=a, test=t, p=r["p"], p_holm=adj[key], gain_pct=r["gain_pct"], n=r["n"],
                          cov90=cov, coverage_ok=ok_cov, placebo_ok=placebo_ok,
                          passed=bool(adj[key] < 0.05 and ok_cov and placebo_ok))
    return table


def nominate(results, table, models, Rs):
    nom = {}
    for a in ("gold", "btc"):
        t1 = table[[k for k in table if table[k]["asset"] == a and table[k]["test"] == "M1 vs B_ewma h1"][0]]["passed"]
        t3 = table[[k for k in table if table[k]["asset"] == a and table[k]["test"] == "M1 vs B_ewma h5"][0]]["passed"]
        if not (t1 and t3):
            nom[a] = dict(model="B_ewma", addons=[], reason="M1 did not pass both T1 and T3")
            continue
        add = [table[k]["test"].split()[0] for k in table if table[k]["asset"] == a and table[k]["passed"]
               and table[k]["test"].startswith("A_")]
        nom[a] = dict(model="M1", addons=add, reason="M1 passed T1 and T3")
        if add:
            nom[a]["note"] = "combination check required (prereg section 6)"
    return nom


def write_csv(asset, R, mods, nominated):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"forecasts_{asset}.csv")
    cols = ["date", "model"] + [f"{q}_{h}" for h in HS for q in ("q05", "q25", "q50", "q75", "q95")] + \
           [f"{q}_{h}" for h in HS for q in ("absq25", "absq50", "absq75", "absq90")] + ["event_id", "done_frac"]
    M = mods["M"]
    sel_models = {"B_ewma": mods["B"], "M1": M, "M1_frozen": mods["Mf"], "M1_aci": mods["A"]}
    nm = nominated["model"]
    sel_models[f"nominated_{nm}" + ("+" + "+".join(nominated["addons"]) if nominated["addons"] else "")] = \
        mods["B"] if nm == "B_ewma" else M
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for name, mod in sel_models.items():
            for m in range(R.n):
                if not np.isfinite(mod[1]["sig"][m]):
                    continue
                row = [R.day[m].isoformat(), name]
                for h in HS:
                    row += [f"{v:.6f}" if np.isfinite(v) else "" for v in mod[h]["q"][m]]
                for h in HS:
                    row += [f"{v:.6f}" if np.isfinite(v) else "" for v in mod[h]["aq"][m]]
                ev = ""
                if R.pre[m]:
                    ev = "+".join(sorted(R.rel.get(R.first_sess[m], ()))) + " " + R.first_sess[m]
                df = ""
                if R.post[m] and np.isfinite(M[5]["aq"][m, 1]):
                    df = f"{abs(R.r[m]) / (abs(R.r[m]) + M[5]['aq'][m, 1]):.3f}"
                w.writerow(row + [ev, df])
    return path


def main():
    results, mods, Rs = {}, {}, {}
    for a in ("gold", "btc"):
        Rs[a], results[a], mods[a] = run_asset(a)
        print(a, "done", flush=True)
    table = gate(results)
    b = run_mag1b()
    pv = {k: v["p"] for k, v in table.items()}
    pv["T14 gold A_event corrected FOMC (2003-2013)"] = b["test"]["p"]
    adj = C.holm(pv)
    cov = b["describe"]["A_event (pre-event rows)"].get("cov90")
    b["p_holm_14"] = adj["T14 gold A_event corrected FOMC (2003-2013)"]
    b["passed"] = bool(b["p_holm_14"] < 0.05 and cov is not None and 0.87 <= cov <= 0.93 and b["placebo"]["p"] >= 0.05)
    for k in table:
        table[k]["p_holm_with_T14"] = adj[k]
    print("T14", json.dumps({k: b[k] for k in ("test", "placebo", "p_holm_14", "passed", "k2_last")}, default=float))
    nom = nominate(results, table, mods, Rs)
    files = {a: write_csv(a, Rs[a], mods[a], nom[a]) for a in ("gold", "btc")}
    out = dict(prereg="research/v3/magnitude/MAGNITUDE_PREREG.md (MAG-1, commit 37e5da50c)", family_size=13,
               gate=table, mag1b=b, nominated=nom, assets=results, files={a: os.path.relpath(p, ROOT) for a, p in files.items()})
    json.dump(out, open(os.path.join(OUT, "results.json"), "w"), indent=1, default=float)
    for k, v in table.items():
        print(f"{k:50s} n={v['n']:5d} gain {v['gain_pct']:+6.2f}% p {v['p']:.4f} holm {v['p_holm']:.4f} "
              f"cov90 {v['cov90'] if v['cov90'] is None else round(v['cov90'], 3)} placebo_ok {v['placebo_ok']} PASS {v['passed']}")
    print(json.dumps(nom, indent=1))


if __name__ == "__main__":
    main()
