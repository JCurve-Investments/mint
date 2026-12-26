"""Part 1 map. map.py plan|past|worldtrend|worldnone"""
from eng import *
from scipy import stats as st
mode = sys.argv[1]; REP = 40; RHO = [.02, .05, .1, .15, .2, .3, .4, .5, .7, 1.]
def fakebtc(seed, spread, H=40, mu=.5):
    """made-up Bitcoin with real daily swings order, drift that wanders: half-life H days, yearly Sharpe spread"""
    M = real(); g = np.random.default_rng(seed); n = 4 * M.n; v = np.nan_to_num(btc_vol(M), nan=.04) / 2; a = .5 ** (1 / (4 * H)); d = np.zeros(n); x = g.standard_normal() * spread; e = g.standard_normal(n)
    for i in range(n): x = a * x + (1 - a * a) ** .5 * spread * e[i]; d[i] = x
    r = v * ((d + mu) / 1460 ** .5 + g.standard_t(4, n) / 2 ** .5); p = 300 * np.exp(np.r_[0, np.cumsum(r - v * v / 2)]); return make(p, M.t6, M.pg, M.dec, M.ir, .03, "real")
def ahead(p, sd, H, lag=0):
    """standardised log move over the next H days (6-hour marks), starting `lag` days ago"""
    l = np.log(p); n = len(l) - 1; h = int(4 * H); a = np.arange(n) - int(4 * lag); ok = (a >= 0) & (a + h <= n); y = np.full(n, np.nan); y[ok] = l[a[ok] + h] - l[a[ok]]; return y / (sd * H ** .5)
def px_of(s): return s.px[0] * np.r_[1., np.cumprod(1 + s.r6)]
def setup(level, M=None):
    s = Sim(M or real(), level); s.P = px_of(s); k = np.repeat(s.S, 4); on = (s.sig > 0) & k; q = s.r6 / (s.sb / 2); s.Son = max(q[on].mean() * 1460 ** .5, .3); go = s.S & (s.wg0 > 0) & s.M.dec; s.Gon = max((s.rg / s.sg)[go].mean() * 252 ** .5, .3); return s
def auc(c, y):
    ok = np.isfinite(y); c, y = c[ok][::7], y[ok][::7]; hi = y > np.median(y); return float(st.mannwhitneyu(c[hi], c[~hi]).statistic / hi.sum() / (~hi).sum())
def ctl(S, j, nt):
    """what the wider no-trade band alone does to MINT without any clue: taken off every column, so only the information counts"""
    b = TILT[j][1] if nt == len(TILT) else .2; S.ct = getattr(S, "ct", {})
    if b not in S.ct:
        x = S.run(S.btc(S.sig * .4 / (S.sb * 365 ** .5), b), S.gold(S.gsig * .12 / (S.sg * 252 ** .5), b)) if b != .2 else S.base; z = np.array(S.score(x)) - np.array(S.score(S.base)); S.ct[b] = z
    return S.ct[b]
def table(S, fn, qs, extra=None):
    """fn(s, q, rng) -> list of candidate daily series (tilts); the tilt with the best average over the draws is kept"""
    out = {}
    for q in qs:
        X = [fn(S, q, np.random.default_rng([7, i])) for i in range(REP if q not in (1., "perfect") else 1)]; nt = len(X[0]); sw = [np.mean([36500 * (scale(x[j], S.cash, S.sd0 / x[j].std(), 0.) - S.base).mean() for x in X]) for j in range(nt)]; sw = [a - ctl(S, j, nt)[1] for j, a in enumerate(sw)]; j = int(np.argmax(sw)); C = ctl(S, j, nt); Z = np.array([S.score(x[j]) for x in X]) - C; o = dict(zip(COL, Z.mean(0))); o["spread"] = float(Z[:, 0].std()); o["tilt"] = j; out[str(q)] = o
    return out
def need(T, S, qs):
    q = np.array(qs, float); f = lambda c, L: at(q, np.array([T[str(z)][c] for z in qs]), L); g = 100 * S.g0; o = {f"+{L}": f("gain_fall", L) for L in (0, 1, 2, 5)}; o |= {"30% at own fall": f("gain_fall", 30 - g), "12% with fall 10": f("ret_at10", g), "12% with fall 5": f("ret_at5", g), "12% with fall 1": f("ret_at1", g), "30% with fall 10": f("ret_at10", 30), "30% with fall 5": f("ret_at5", 30), "30% with fall 1": f("ret_at1", 30), "provable in 10 years": f("ir", 2.49 / 10 ** .5)}; o["ceiling"] = T[str(qs[-1])]; return o
def at(q, y, L):
    i = np.flatnonzero(y >= L)
    if not len(i): return None
    i = i[0]
    if i == 0: return float(q[0]) if L > 0 else float(q[0])
    return float(np.interp(L, [y[i - 1], y[i]], [q[i - 1], q[i]]))
TILT = ((.25, .2), (.5, .2), (1., .2), (.5, .45), (1., .45))      # share of the right tilt, no-trade band
def direction(H, lag=0, conf=1., gate=False, ask=None):
    def fn(s, rho, g):
        key = (H, lag); s.z = getattr(s, "z", {})
        if key not in s.z: y = ahead(s.P, s.sb, H, lag); y[~np.repeat(s.S, 4)] = np.nan; s.z[key] = nrank(y)
        c = rho * s.z[key] + (1 - rho * rho) ** .5 * sticky(g, len(s.sig), int(4 * H)); left = max(H - lag, 0) / H
        if ask: i = (np.arange(len(c)) // (4 * ask)) * 4 * ask; c = c[i]
        e = conf * rho * c * (365 / H) ** .5; o = []
        for t, b in (TILT if conf == 1. else TILT[2:3]):
            w = (s.sig * (1 + t * e / s.Son)) if gate else (s.sig + t * e / s.Son); o.append(s.run(s.btc(w * .4 / (s.sb * 365 ** .5), b)))
        return o
    return fn
def golddir(H=7):
    def fn(s, rho, g):
        if getattr(s, "Hg", 0) != H: s.Hg = H; l = np.log(np.cumprod(1 + s.rg)); y = np.full(s.n, np.nan); y[1:-H - 1] = l[H + 2:] - l[2:-H]; y = y[:s.n]; y[~s.S] = np.nan; s.zg = nrank(y / s.sg)       # starts after the one-session wait
        c = rho * s.zg + (1 - rho * rho) ** .5 * sticky(g, s.n, H); e = rho * c * (365 / H) ** .5; return [s.run(wg=s.gold((s.gsig + t * e / s.Gon) * .12 / (s.sg * 252 ** .5), b)) for t, b in TILT]
    return fn
def both(H=5):
    a, b = direction(H), golddir()
    def fn(s, rho, g):
        a(s, rho, np.random.default_rng(1)); b(s, rho, np.random.default_rng(1)); h1, h2 = int(4 * H), 7; c = rho * s.z[(H, 0)] + (1 - rho * rho) ** .5 * sticky(g, len(s.sig), h1); d = rho * s.zg + (1 - rho * rho) ** .5 * sticky(g, s.n, h2)
        return [s.run(s.btc((s.sig + t * rho * c * (365 / H) ** .5 / s.Son) * .4 / (s.sb * 365 ** .5), b), s.gold((s.gsig + t * rho * d * (365 / 7) ** .5 / s.Gon) * .12 / (s.sg * 252 ** .5), b)) for t, b in TILT]
    return fn
def spells(s):
    o = []
    for h in range(4):
        i = np.arange(h, len(s.sig), 4); q = s.sig[i]; e = np.flatnonzero(np.diff(np.r_[0, q]) == 1); x = np.flatnonzero(np.diff(np.r_[q, 0]) == -1) + 1; e = i[e]; x = np.minimum(np.r_[i, len(s.sig)][x], len(s.sig)); r = np.array([np.log(s.P[b] / s.P[a]) for a, b in zip(e, x)]); o.append((e, x, r / s.sb[e] - .0016 / s.sb[e]))
    return o
def fresh(rule):
    def fn(s, rho, g):
        s.sp = getattr(s, "sp", None) or spells(s); m = g.standard_normal(len(s.sig) // 40 + 2); w = s.sig * s.size; au = []
        for h, (e, x, y) in enumerate(s.sp):
            z = nrank(y); sd = max((1 - rho * rho) ** .5, .02); c = rho * z + sd * m[e // 40]; W = np.exp(-.5 * ((c[:, None] - rho * z[None]) / sd) ** 2); W /= W.sum(1, keepdims=True); ev = W @ y; pl = W @ (y < 0); go = ev > 0 if rule == "ev" else pl < .5; lose = y < 0; au.append(st.mannwhitneyu(c[~lose], c[lose]).statistic / lose.sum() / (~lose).sum())
            for a, b, ok in zip(e, x, go):
                if not ok: w[a:b:4] = 0
        s.au = float(np.mean(au)); return [s.run(s.btc(w))]
    return fn
def warn(s, rec, fa, g, D=5, F=.10, days_out=5):
    n = len(s.sig); mn = np.full(n, np.inf); 
    for k in range(1, 4 * D + 1): mn[:n - k] = np.minimum(mn[:n - k], s.P[k:n])
    ev = mn / s.P[:n] - 1 <= -F; st_ = np.flatnonzero(np.diff(np.r_[0, ev.astype(int)]) == 1); keep = []; last = -99
    for a in st_:
        if a - last > 4 * D: keep.append(a); last = a
    keep = np.array(keep); hit = keep[g.random(len(keep)) < rec]; nf = g.poisson(fa * n / 1460); f = g.integers(0, n, nf); out = np.zeros(n, bool)
    for a in np.r_[hit, f].astype(int): out[a:a + 4 * days_out] = True
    x = s.run(s.btc(np.where(out, 0, s.sig * s.size))); return x, len(keep) / (n / 1460), len(hit) / max(len(hit) + nf, 1), int((s.sig[keep] > 0).sum())
def volmix(H):
    def fn(s, q, g):
        r = pd.Series(s.r6 ** 2); fv = (r[::-1].rolling(4 * H, min_periods=2).mean()[::-1].shift(0).values * 4) ** .5; fv = np.where(fv > 0, fv, s.sb); e = np.exp(q * np.log(fv) + (1 - q) * np.log(s.sb)); k = np.repeat(s.S, 4); s.lk = float(np.corrcoef(np.log(e[k]), np.log(fv[k]))[0, 1]); s.lk0 = float(np.corrcoef(np.log(s.sb[k]), np.log(fv[k]))[0, 1]); return [s.run(s.btc(s.sig * np.minimum(.4 / (e * 365 ** .5), 1)))]
    return fn
def avgtab(Ts):
    o = {}
    for q in Ts[0]: o[q] = {c: float(np.mean([T[q][c] for T in Ts])) for c in Ts[0][q]}
    return o
if __name__ == "__main__":
    t0 = time.time(); O = {}
    if mode.startswith("world"):
        REP = 5; R = []
        for i in range(12): s = setup(None, fakebtc(100 + i, 2. if mode == "worldtrend" else 0., mu=.5 if mode == "worldtrend" else 0.)); K = {"5 days": table(s, direction(5), [.05, .1, .2, .3, 1.]), "persist": table(s, direction(20, gate=True, ask=5), [.05, .1, .2, .3, 1.]), "fresh": table(s, fresh("ev"), [.1, .2, .3, .5, 1.])}; K["lead"] = {str(L): dict(zip(COL, s.score(s.run(books(s.px, np.roll(s.sig, -int(4 * L)) * s.size))))) for L in (-1, .25, 1, 3)}; K["base"] = dict(zip(COL, s.score(s.base))); R.append(K)
        O = {k: (avgtab([r[k] for r in R]) if k != "base" else {c: float(np.mean([r[k][c] for r in R])) for c in COL}) for k in R[0]}; save("map_" + mode, O)
        for k in O: print(k, {q: (round(v["gain_fall"], 1) if isinstance(v, dict) else round(v, 2)) for q, v in O[k].items()})
        sys.exit()
    s = setup(.12 if mode == "plan" else None); O["base"] = dict(zip(COL, s.score(s.base))) | dict(Son=s.Son, Gon=s.Gon); print(O["base"]); C = {}
    for nm, f in {"1 day": direction(1), "5 days": direction(5), "20 days": direction(20), "gold 7 days": golddir(), "gold 20 days": golddir(20), "both 5 days": both(), "trend persists": direction(20, gate=True, ask=5)}.items():
        C[nm] = table(s, f, RHO); O[nm] = dict(curve=C[nm], need=need(C[nm], s, RHO)); print(nm, {q: round(v["gain_fall"], 1) for q, v in C[nm].items()}, clean({k: v for k, v in O[nm]["need"].items() if k != "ceiling"}), round(time.time() - t0), flush=True)
    s2 = setup(.12); s2.cg0 = .0005; s2.base = s2.run(); s2.sd0 = s2.base.std(); s2.f0 = fallmed(s2.base, s2.cash, 1., s2.st, 91, .015); s2.g0 = cagr(s2.base); T = table(s2, golddir(), RHO); O["gold 7 days, futures cost"] = dict(curve=T, need=need(T, s2, RHO)); print("gold cheap", {q: round(float(v["gain_fall"]), 1) for q, v in T.items()})
    O["auc of link"] = {str(r): auc(r * s.z[(5, 0)] + (1 - r * r) ** .5 * sticky(np.random.default_rng(3), len(s.sig), 20), s.z[(5, 0)]) for r in RHO}; O["auc formula"] = {str(r): float(2 * st.multivariate_normal([0, 0], [[1, r / 2 ** .5], [r / 2 ** .5, 1]]).cdf([0, 0])) if r < 1 else 1. for r in RHO}
    C2 = table(s, direction(5, conf=3.), RHO); O["5 days, three times too sure"] = C2; print("oversure", {q: round(v["gain_fall"], 1) for q, v in C2.items()})
    # a user who believes link .1 although it is 0
    z0 = [s.run(s.btc((s.sig + .1 * sticky(np.random.default_rng([8, i]), len(s.sig), 20) * 73 ** .5 / s.Son * t) * .4 / (s.sb * 365 ** .5))) for t in (1.,) for i in range(REP)]; O["believes .1, truth 0"] = dict(zip(COL, np.mean([s.score(x) for x in z0], 0))); print("false belief", O["believes .1, truth 0"]["gain_fall"])
    for rl in ("ev", "vote"):
        T = {}
        for r in RHO: q = []; T |= table(s, fresh(rl), [r]); [q.append((fresh(rl)(s, r, np.random.default_rng([9, i])), s.au)[1]) for i in range(8)]; T[str(r)]["auc"] = float(np.mean(q))
        O["new trends fail, " + rl] = dict(curve=T, need=need(T, s, RHO)); print("fresh", rl, {q: (round(v["auc"], 2), round(v["gain_fall"], 1)) for q, v in T.items()}, clean({k: v for k, v in O["new trends fail, " + rl]["need"].items() if k != "ceiling"}))
    y = np.concatenate([a[2] for a in s.sp]); O["trades"] = dict(n=len(y) / 4, won=float((y > 0).mean())); G = {}
    for F in (.10, .20):
        for rec in (.25, .5, .75, 1.):
            for fa in (0, 2, 6, 12, 24): R = [warn(s, rec, fa, np.random.default_rng([4, i]), F=F) for i in range(25)]; Z = np.mean([s.score(r[0]) for r in R], 0); G[f"{int(100*F)}% fall, recall {rec}, false {fa}"] = dict(zip(COL, Z)) | dict(events_a_year=R[0][1], precision=float(np.mean([r[2] for r in R])), while_invested=R[0][3])
    O["warning"] = G
    for k, v in G.items(): print(k, clean({c: v[c] for c in ("gain_fall", "gain_swing", "precision", "events_a_year", "while_invested", "ret_at10", "ret_at5")}))
    L = {}
    for d in (-3, -1, -.25, 0, .25, 1, 3): L[str(d)] = dict(zip(COL, s.score(s.run(books(s.px, np.roll(s.sig, -int(4 * d)) * s.size)))))
    O["own signal known d days earlier"] = L; print("lead", {k: round(v["gain_fall"], 2) for k, v in L.items()})
    h = pd.concat([pd.read_csv(f"/tmp/ext/{f}", index_col=0, parse_dates=True).close.astype(float) for f in ("coinbase_btcusd_1h.csv",)]); h.index += pd.Timedelta(hours=1); h = h[(h.index <= END) & ~h.index.duplicated()]; g6 = s.M.t6[:-1]; p0 = h.reindex(g6, method="ffill").values; dw = np.diff(s.wb0, prepend=0.); O["same orders filled earlier, hours"] = {}
    for hh in (1, 2, 6, 24): p1 = h.reindex(g6 - pd.Timedelta(hours=hh), method="ffill").values; x = np.nan_to_num(.5 * dw * (p0 / p1 - 1)); q = s.run() + np.add.reduceat(x, np.arange(0, 4 * s.n, 4))[s.S]; O["same orders filled earlier, hours"][str(hh)] = dict(zip(COL, s.score(q)))
    print("orders earlier", {k: round(v["gain_fall"], 2) for k, v in O["same orders filled earlier, hours"].items()})
    A = {}
    for lag in (0, .25, 1, 2, 3, 4): A[str(lag)] = table(s, direction(5, lag=lag), [.05, .1, .2, .3, .5]); print("late", lag, {q: round(v["gain_fall"], 1) for q, v in A[str(lag)].items()}, flush=True)
    O["5-day clue, days late"] = A
    for H in (1, 20):
        T = {}
        for q in (0, .25, .5, .75, 1.): x = volmix(H)(s, q, None)[0]; T[str(q)] = dict(zip(COL, s.score(x))) | dict(link=s.lk)
        O[f"volatility next {H} days"] = T; print("vol", H, {q: (round(v["link"], 2), round(v["gain_fall"], 2), round(v["gain_swing"], 2)) for q, v in T.items()})
    O["cost"] = {str(m): dict(zip(COL, s.score(s.run(mult=m)))) for m in (0, .25, .5, .75, 1, 1.5, 2, 4)}; print("cost", {k: round(v["gain_fall"], 2) for k, v in O["cost"].items()})
    save("map_" + mode, O); print(round(time.time() - t0))
