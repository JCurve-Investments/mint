"""The laboratory: made-up Bitcoin and gold markets (dd.make objects), and one score for every candidate. It can show weakness, never prove an edge. Paper research.
world(cond, seed) -> market M; score(fn) -> dict per condition. Costs that differ by day (condition 9) are charged by acct(), which equals dd.account when no day is stressed."""
import sys, os, time; sys.path.insert(0, "/home/user/mint/research/dd")
from dd import *
import dd, warnings; warnings.filterwarnings("ignore", category=RuntimeWarning)
WARM, YEARS = 260, 4; N = WARM + 365 * YEARS; HERE_LAB = os.path.dirname(os.path.abspath(__file__)); DAY0 = pd.Timestamp(START) - pd.Timedelta(days=WARM); T6 = pd.date_range(DAY0, periods=4 * N + 1, freq="6h"); assert T6[-1] < END
# ---------------------------------------------------------------- the base world (all drifts and volatilities per day)
BASE = dict(vb=.0338, slow=.33, fast=.40, volx=1., vovx=1., dfb=4,         # Bitcoin volatility, size of its slow (120-day) and fast (6-day) waves, tails
            up=.0070, down=-.0048, flat=0., lu=40., ld=34., lf=28.,           # drift and mean length in days of up, down, flat stretches
            pull=0.,                                                         # pull back to a fixed level (sideways world)
            Lbull=360., Lbear=240., bull=(.60, .12), bear=(.24, .48),        # long phases; chance of up, down stretch in each (rest flat)
            phase=-1,                                                        # -1 both phases, 0 only bull, 1 only bear
            vg=.0092, gslow=.24, gup=.00060, gdn=-.00020, gLu=420., gLd=190., gpull=0.,   # gold
            rho=.04, crash=0., rebound=0., gcrash=0., joint=0., jb=-.012, jg=-.0042, jrho=.75, jvol=1.4, fair=0)
WORLDS = {  # condition: what is changed against the base world
 "0 base": {}, "1 real blocks": "blocks",
 "2 bull": dict(phase=0, bull=(.72, .08)),
 "3 bear": dict(phase=1, bear=(.12, .66)),
 "4 sideways": dict(phase=0, bull=(.5, .5), up=.011, down=-.011, lu=18., ld=18., lf=1., pull=.02, gup=.0009, gdn=-.0009, gLu=45., gLd=45., gpull=.01),
 "5 crashes": dict(crash=2., gcrash=1.),
 "6 crash and recovery": dict(crash=2., gcrash=1., rebound=1.),
 "7 fall together": dict(joint=2.),
 "8 extreme volatility": dict(volx=1.6, vovx=1.4),
 "9 illiquid": dict(liq=1), "10 adverse funding": dict(badfund=1),
 "11 no edge": dict(fair=1)}
@njit(cache=True)
def _gen(n, zb, zs, zf, zg, zgs, U, dow, P):
    """Returns 6-hour Bitcoin returns and daily gold returns (0 on closed days are set by the caller through dow)."""
    vb, slow, fast, volx, vovx, up, down, flat, lu, ld, lf, pull, Lbull, Lbear, b0, b1, e0, e1, phase, vg, gslow, gup, gdn, gLu, gLd, gpull, rho, crash, rebound, gcrash, joint, jb, jg, jrho, jvol, fair = P
    rb = np.zeros(4 * n); rg = np.zeros(n); ks, kf, kg = .5 ** (1 / 120), .5 ** (1 / 6), .5 ** (1 / 90); s = zs[0]; f = zf[0]; q = zgs[0]; hrs = np.array([.97, .95, 1.10, .98]); shock = 0.
    ph = 0 if U[0, 0] < Lbull / (Lbull + Lbear) else 1
    if phase >= 0: ph = int(phase)
    leg = -1; left = 0.; gu = U[0, 1] < gLu / (gLu + gLd); lp = 0.; lg = 0.; cl = 0; cs = 0.; rl = 0.; rt = 0.; jl = 0.; last = 1
    for i in range(n):
        if phase < 0 and U[i, 2] < 1 / (Lbull if ph == 0 else Lbear): ph = 1 - ph
        if left <= 0:
            a, b = (b0, b1) if ph == 0 else (e0, e1); u = U[i, 3]; new = 0 if u < a else 1 if u < a + b else 2
            if a + b >= 1: new = 1 - last; last = new
            leg = new; left = -np.log(max(U[i, 4], 1e-9)) * .75 * (lu, ld, lf)[leg] + .25 * (lu, ld, lf)[leg]
        left -= 1; mu = (up, down, flat)[leg] - pull * lp
        if U[i, 5] < 1 / (gLu if gu else gLd): gu = not gu
        mg = (gup if gu else gdn) * 365 / 251 - gpull * lg
        s = ks * s + (1 - ks * ks) ** .5 * zs[i]; f = kf * f + (1 - kf * kf) ** .5 * zf[i]; q = kg * q + (1 - kg * kg) ** .5 * zgs[i]; shock *= .87
        sd = vb * volx * np.exp(vovx * (slow * s + fast * f) - .5 * vovx ** 2 * (slow ** 2 + fast ** 2) + shock) * (.80 if dow[i] >= 5 else 1.07); sg = vg * volx * np.exp(gslow * vovx * q - .5 * (gslow * vovx) ** 2); r = rho
        if joint > 0 and jl <= 0 and U[i, 6] < joint / 365: jl = 5 + 15 * U[i, 7]
        if jl > 0: jl -= 1; mu += jb; mg += jg; sd *= jvol; sg *= jvol; r = jrho
        if crash > 0 and U[i, 8] < crash / 365 and rl <= 0: cl = 1 + int(3 * U[i, 9]); cs = -(.12 + .23 * U[i, 10]) / cl; rt = -cs * cl; shock = .8; rl = 5 + 10 * U[i, 11] if rebound > 0 else 0.; rt = rebound * -np.log(1 - rt) / max(rl, 1)
        t = 0.
        for h in range(4):
            x = zb[4 * i + h] * sd * hrs[h] / 2; t += zb[4 * i + h] / 2
            if fair < 1:
                x += mu / 4
                if cl > 0: x = cs; cl -= 1
                elif rl > 0 and rebound > 0: x += rt / 4
            x = min(max(x, -.35), .35); rb[4 * i + h] = x; lp += np.log(1 + x)
        if rebound > 0 and rl > 0: rl -= 1
        shock = min(shock + .05 * max(abs(t) - 1.5, 0), 1.)
        if dow[i] < 5 and U[i, 12] > .035:
            y = (r * min(max(t, -4), 4) + (1 - r * r) ** .5 * zg[i]) * sg
            if fair < 1:
                y += mg
                if gcrash > 0 and U[i, 13] < gcrash / 251: y = -(.04 + .04 * U[i, 14])
            y = min(max(y, -.12), .12); rg[i] = y; lg += np.log(1 + y)
        else: rg[i] = np.nan
    return rb, rg
def _rate(g):
    a = np.zeros(N); a[0] = g.uniform(0, .04); e = g.normal(0, .00055, N)
    for i in range(1, N): a[i] = min(max(a[i - 1] + e[i], 0), .053)
    return a
_R = None
def _blocks(g):
    """Condition 1: real 6-hour Bitcoin and same-day gold moves, T-bill rate, in blocks; funding 3% as in the bench of mean 120 days that start on the right weekday."""
    global _R
    if _R is None: _R = dd.real(); _R.rg = np.r_[0., _R.pg[1:] / _R.pg[:-1] - 1]
    n = _R.n; dw = _R.days.dayofweek.values; idx = np.zeros(N, int); j = -1
    for i in range(N):
        if j < 0 or j + 1 >= n or g.random() < 1 / 120: j = g.choice(np.flatnonzero(dw == T6[4 * i].dayofweek))
        else: j += 1
        idx[i] = j
    return _R.r6.reshape(-1, 4)[idx].ravel(), _R.rg[idx], _R.dec[idx], _R.ir[idx], np.full(N, .03)
def world(cond, seed, **over):
    """One market of one condition; the same seed gives the same luck in every condition."""
    ch = WORLDS[cond]; g = np.random.default_rng([seed, 77])
    if ch == "blocks": rb, rg, dec, ir, fund = _blocks(g)
    else:
        P = BASE | ch | over; liq, bad = P.pop("liq", 0), P.pop("badfund", 0); df = P.pop("dfb"); zb = np.clip(g.standard_t(df, 4 * N) / (df / (df - 2)) ** .5, -12, 12); zg = g.standard_t(5, N) / (5 / 3) ** .5; zs, zf, zgs = g.normal(size=(3, N)); U = g.random((N, 16)); rate = _rate(g); nf = g.normal(size=N); ub = g.random((N, 2)); b = P.pop("bull"); e = P.pop("bear")
        ks = list(P); order = ("vb slow fast volx vovx up down flat lu ld lf pull Lbull Lbear b0 b1 e0 e1 phase vg gslow gup gdn gLu gLd gpull rho crash rebound gcrash joint jb jg jrho jvol fair").split(); P |= dict(b0=b[0], b1=b[1], e0=e[0], e1=e[1])
        rb, rg = _gen(N, zb, zs, zf, zg, zgs, U, T6[:-1:4].dayofweek.values, tuple(float(P[k]) for k in order)); dec = np.isfinite(rg); rg = np.nan_to_num(rg); ir = rate / 365
        if P["fair"]: rate[:] = .02; ir = rate / 365; fund = np.full(N, .04); rb = rb + .04 / 1460; rg = np.where(dec, rg, 0) + 0.; gap = np.diff(np.r_[-1, np.flatnonzero(dec)]); rg[dec] += (.02 + .004) / 365 * gap   # buyers of futures pay 4%, price drifts 4%; (.75 x 4% - 1%) = T-bills 2%; gold drifts T-bills + fund fee
    p6 = 20000 * np.cumprod(np.r_[1., 1 + rb])
    if ch != "blocks" and not P["fair"]:
        l = np.log(p6[:-1:4]); r30 = l - np.r_[np.full(30, l[0]), l[:-30]]; a = np.zeros(N); x = 0.
        for i in range(N): x = .93 * x + (1 - .93 ** 2) ** .5 * nf[i]; a[i] = x
        fund = np.clip(.02 + .35 * r30 + .08 * a, -.3, 1.2)
        if bad:   # sellers pay 40% a year in spells of 2 to 6 months (about half of the time); buyers pay 60% whenever MINT could be a net buyer (trend up and yearly volatility below 53%); otherwise never above 3%
            left = 0.; on = np.zeros(N, bool); d = np.diff(p6[::4]) / p6[:-1:4]; calm = np.r_[False, ewsd(d)[:-1] * 365 ** .5 < .53]
            for i in range(N):
                if left <= 0 and ub[i, 0] < 1 / 120: left = 60 + 120 * ub[i, 1]
                on[i] = left > 0; left -= 1
            fund = np.where((r30 > 0) & calm, .60, np.where(on, -.40, np.minimum(fund, .03)))
    M = make(p6, T6, 1200 * np.cumprod(1 + rg), dec, ir, fund, name=f"{cond}/{seed}"); M.stress = np.zeros(N, bool)
    if ch != "blocks" and liq: M.stress = stressed(M)
    return M
def stressed(M):
    """Days when Bitcoin moved more than 2 of its usual (20-day) daily moves, and the two days after."""
    d = np.diff(M.p6[::4]) / M.p6[:-1:4]; v = np.r_[.04, ewsd(d)[:-1]]; s = np.abs(d) > 2 * v; return s | np.r_[False, s[:-1]] | np.r_[False, False, s[:-2]]
def acct(M, c, mult=1., liqx=5., **k):
    """dd.account; on stressed days trading costs liqx times as much and Bitcoin orders are filled 6 hours later."""
    st = getattr(M, "stress", None)
    if st is None or not st.any(): return account(M, c, mult, **k)
    s6 = np.repeat(st, 4); w = np.asarray(c["wb"], float).copy(); w[1:] = np.where(s6[1:], w[:-1], w[1:])   # an order of a stressed step is filled one step later
    c = dict(c, wb=w); return _acc(M, c, np.where(st, liqx, 1.) * mult, **k)
def _acc(M, c, md, start=START, end=None, funding=None):
    """dd.account written again with a cost multiple per day (md)."""
    wb, wg = np.asarray(c["wb"], float), np.asarray(c["wg"], float); m6 = np.repeat(md, 4); sb = np.nan_to_num(btc_vol(M), nan=.04); sg = np.nan_to_num(gold_vol(M), nan=.01); f6 = np.repeat(M.fund if funding is None else np.full(M.n, funding), 4) / 1460; cb = (.0008 + .02 * sb) * m6; cg = (.0032 + .02 * sg) * md
    pw = np.r_[0., wg[:-1]]; rg = np.r_[0., M.pg[1:] / M.pg[:-1] - 1]; rb1 = M.r6.reshape(-1, 4).sum(1); wd = wb[::4]; R = .5 * wd * rb1 + .5 * pw * rg
    six = .5 * wb * M.r6 - .5 * np.abs(np.diff(wb, prepend=0.)) * cb + .5 * (-(wb - .75) * f6 - .01 / 1460)
    six[3::4] += .5 * pw * rg - .5 * np.abs(np.diff(wg, prepend=0.)) * cg + .5 * ((1 - pw) * np.maximum(M.ir, 0) - pw * .004 / 365) - .5 * np.abs(wd * (rb1 - R)) * cb[::4] - .5 * np.abs(pw * (rg - R)) * cg * M.dec + (np.nan_to_num(c["extra"]) if c.get("extra") is not None else 0.)
    return pd.Series(np.prod(1 + six.reshape(-1, 4), 1) - 1, M.days)[slice(start, end)]
# ---------------------------------------------------------------- score
SEEDS = range(5000000, 5000060); _W, _B = {}, {}
def get(cond, seed):
    if (cond, seed) not in _W: M = world(cond, seed); _W[cond, seed] = M; M.base = mint(M); _B[cond, seed] = acct(M, M.base).values
    return _W[cond, seed], _B[cond, seed]
def _rpf(x, c): return (np.log1p(x).mean() - np.log1p(c).mean()) * 365 / max(mdd(x), .01)
def one(a, b, r, mo):
    sa = (a - r).std(); kv = (b - r).std() / sa if sa > 1e-9 else 1.; br = scale(b, r, 1 / kv, 0.); av = scale(a, r, kv, 0.); A, Q = np.bincount(mo, av), np.bincount(mo, b); t = np.argsort(Q)[-max(3, len(Q) // 5):]
    return dict(ret=100 * cagr(a), ret_mint=100 * cagr(b), ret_resized=100 * cagr(br), fall=100 * mdd(a), fall_mint=100 * mdd(b), fall_resized=100 * mdd(br), vol=100 * a.std() * 365 ** .5, vol_mint=100 * b.std() * 365 ** .5, over_cash=36500 * (a - r).mean(), over_cash_mint=36500 * (b - r).mean(), rpf=_rpf(a, r), rpf_mint=_rpf(b, r), d_rpf=_rpf(a, r) - _rpf(br, r), evol=36500 * (av - b).mean(), kept=100 * A[t].sum() / Q[t].sum())
MO = np.unique(T6[:-1:4][WARM:].to_period("M").astype("int64"), return_inverse=True)[1]
def paths(fn, cond, seeds=SEEDS):
    O = []
    for s in seeds: M, b = get(cond, s); r = rf(M).values; a = acct(M, fn(M)).values; o = one(a, b, r, MO); k = o["vol"] / o["vol_mint"]; h = acct(M, dict(wb=k * M.base["wb"], wg=k * M.base["wg"])).values; k *= (a - r).std() / (h - r).std(); h = acct(M, dict(wb=k * M.base["wb"], wg=k * M.base["wg"])).values; O.append(o | dict(d2=o["rpf"] - _rpf(h, r), ev2=36500 * (a - h).mean() * o["vol_mint"] / o["vol"]))
    return pd.DataFrame(O)
def summary(t):
    q = lambda k, p: float(np.quantile(t[k], p)); n = len(t) ** .5
    return dict(ret_median=[q("ret", .5), q("ret_mint", .5), q("ret_resized", .5)], fall_median=[q("fall", .5), q("fall_mint", .5), q("fall_resized", .5)], fall_95=[q("fall", .95), q("fall_mint", .95), q("fall_resized", .95)], worst_path_fall=[float(t.fall.max()), float(t.fall_mint.max()), float(t.fall_resized.max())], worst_path_ret=[float(t.ret.min()), float(t.ret_mint.min()), float(t.ret_resized.min())], rpf=[float(t.rpf.mean()), float(t.rpf_mint.mean())], d_rpf=float(t.d_rpf.mean()), d_rpf_se=float(t.d_rpf.std() / n), better=float((t.d_rpf > 0).mean()), d2_rpf=float(t.d2.mean()), d2_rpf_se=float(t.d2.std() / n), better2=float((t.d2 > 0).mean()), ev2_pts=float(t.ev2.mean()), ev2_se=float(t.ev2.std() / n), equal_vol_pts=float(t.evol.mean()), equal_vol_se=float(t.evol.std() / n), smaller_fall_than_resized=float((t.fall < t.fall_resized).mean()), kept_best_months=float(t.kept.median()), vol=[q("vol", .5), q("vol_mint", .5)], over_cash=[float(t.over_cash.mean()), float(t.over_cash.std() / n)], over_cash_mint=float(t.over_cash_mint.mean()))
def score(fn, conds=None, seeds=SEEDS):
    """Every condition, same paths for every candidate. d2, ev2 (Amendment 2): the same against MINT with every HOLDING multiplied so that its volatility equals the candidate's (the hedge book stays). In lists the order is [candidate, MINT, MINT resized to the candidate's volatility]."""
    t0 = time.time(); O = {}; D = []
    for c in conds or WORLDS:
        t = paths(fn, c, seeds); O[c] = summary(t)
        if c[:2] not in ("0 ", "11"): D.append((t.d_rpf.mean(), t.d_rpf.std() / len(t) ** .5, t.evol.mean(), t.evol.std() / len(t) ** .5)); O[c]["_d"] = t[["d_rpf", "evol", "d2", "ev2"]].values
    if D:   # the paths of the ten conditions share their luck, so the error is taken over seeds
        X = np.mean([O[c].pop("_d") for c in O if "_d" in O[c]], 0); m, s = X.mean(0), X.std(0, ddof=1) / len(X) ** .5; bad = [c for c in O if c[:2] not in ("0 ", "11") and O[c]["d_rpf"] < -3 * O[c]["d_rpf_se"] and O[c]["equal_vol_pts"] < 0]
        O["all ten"] = dict(d_rpf=m[0], d_rpf_se=s[0], equal_vol_pts=m[1], equal_vol_se=s[1], paths_better=float((X[:, 0] > 0).mean()), clearly_worse_in=bad, harmful=bool(m[0] < -2 * s[0] or bad))
        bad2 = [c for c in O if c != "all ten" and c[:2] not in ("0 ", "11") and O[c]["d2_rpf"] < -.01 and O[c]["d2_rpf"] < -3 * O[c]["d2_rpf_se"] and O[c]["ev2_pts"] < 0]; O["all ten"] |= dict(d2_rpf=m[2], d2_rpf_se=s[2], ev2_pts=m[3], ev2_se=s[3], clearly_worse_in_2=bad2, harmful_2=bool(m[2] < min(-2 * s[2], -.01) or bad2))
    O["seconds"] = time.time() - t0; return O
