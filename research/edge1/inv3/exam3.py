"""EDGE-1 inv3: exam, extra tables, simulated worlds. Called through run3.py."""
from run3 import *
OFF = "HE LE ZO ZT SB ZC".split(); COSTS = dict(GC=.0005, BTC=.001)
def frozen(n, d, mk=None, pen=None): return fit(n, d, np.flatnonzero(d.yr < 2013)[:-1], ix(POOL) if mk is None else mk, pen)
def eq(b, c): return c * b.std() / c.std() - b
def solo(d, s, w, m): r, g, _ = book(s, d.y[np.ix_(w, m)], d.V[np.ix_(w, m)], cost=COSTS[ALL[m[0]]]); return dict(points=pts(r), **link(d, s, w, m), whole_link=link(d, s, w, m, False)["link"])
def holm(p): k = sorted(p, key=p.get); o, c = {}, 0.; n = len(k); [o.__setitem__(a, c := max(c, min(1., p[a] * (n - i)))) for i, a in enumerate(k)]; return o
def exam():
    F = json.load(open(f"{OUT}/finalists.json")); d = load(); R = {}; dn, on, an = F["direction"], F["other"], F["adaptive"]; w13, new, pool, both = np.flatnonzero(d.yr >= 2013), ix(NEW), ix(POOL), ix(POOL + NEW); fd, fo, f1 = frozen(dn, d), frozen(on, d), frozen("D1", d); w05 = np.flatnonzero((d.yr >= 2005) & (d.yr <= 2012)); wall = np.flatnonzero(d.yr >= 2005); P = {}
    for nm, w, m in (("new 2013-25", w13, new), ("pool 2013-25", w13, pool), ("new 2005-12", w05, new), ("new 2005-25", wall, new)):
        R[nm] = {n: row(d, frozen(n, d)(w, m), w, m, n == "V1") for n in NAMES if n[0] != "A"}
        for n in ("A1", "A2"): s = frozen("D1" if n == "A1" else "A2", d)(np.arange(len(d.yr)), m); a = adaptive_run(n, d, d.yr, 2013, pool, m); s[w13] = a[w13]; R[nm][n] = row(d, s[w], w, m)
        for k, s in bench(d, w, m).items(): R[nm][k] = row(d, s, w, m)
    P["E1"], P["E2"] = R["new 2013-25"][dn]["p"], R["pool 2013-25"][dn]["p"]
    b = book(bench(d, w13, new)["trend"], d.y[np.ix_(w13, new)], d.V[np.ix_(w13, new)])[0]; c = book(fo(w13, new), d.y[np.ix_(w13, new)], d.V[np.ix_(w13, new)], on == "V1")[0]; x = eq(b, c); e, P["E3"] = boot(x); R["E3"] = dict(gain_points=520 * x.mean() / b.std() / 52 ** .5, se=520 * e / b.std() / 52 ** .5)
    b = book(f1(w13, both), d.y[np.ix_(w13, both)], d.V[np.ix_(w13, both)])[0]; c = book(adaptive_run(an, d, d.yr, 2013, pool, both)[w13], d.y[np.ix_(w13, both)], d.V[np.ix_(w13, both)])[0]; x = eq(b, c); e, P["E4"] = boot(x); R["E4"] = dict(gain_points=520 * x.mean() / b.std() / 52 ** .5, se=520 * e / b.std() / 52 ** .5, frozen=pts(b), adaptive=pts(c))
    g, bt = ix(["GC"]), ix(["BTC"]); w15 = np.flatnonzero(d.yr >= 2015)
    for nm, w, m in (("gold 2013-25", w13, g), ("bitcoin 2015-25", w15, bt), ("gold 2005-12", w05, g)): R[nm] = {k: solo(d, f(w, m), w, m) for k, f in ((dn, fd), (on, fo))}; R[nm].update({k: solo(d, s, w, m) for k, s in bench(d, w, m).items()})
    P["E5"], P["E6"] = R["gold 2013-25"][dn]["p"], R["bitcoin 2015-25"][dn]["p"]; R["p"] = P; R["holm"] = holm(P); save("exam", R)
def robust():
    F = json.load(open(f"{OUT}/finalists.json")); R = {}
    for n in (F["direction"], F["other"]):
        q = R[n] = {}
        def go(k, d, mk=None, pen=None, m=NEW, yr=None): w = np.flatnonzero((d.yr >= 2013) & (d.yr != yr)); q[k] = row(d, frozen(n, d, mk, pen)(w, ix(m)), w, ix(m))
        d = load(); go("main", d); go("one day later", load("later")); go("contract jumps left in", load("raw")); go("without worst offenders", d, ix([m for m in POOL if m not in OFF]), None, [m for m in NEW if m not in OFF])
        if n[0] != "W" or n == "W1": go("penalty 100", d, None, 100.); go("penalty 1000", d, None, 1000.)
        by = {y: link(d, frozen(n, d)(np.flatnonzero(d.yr == y), ix(NEW)), np.flatnonzero(d.yr == y), ix(NEW))["link"] for y in range(2013, 2026)}; best = max(by, key=by.get); q["by_year"] = by; go(f"without best year {best}", d, yr=best); go("without near copies (YM RTY ZF ZT BZ RB KE)", d, m=[m for m in NEW if m not in "YM RTY ZF ZT BZ RB KE".split()]); w = np.flatnonzero(d.yr >= 2013); q["market averages removed"] = link(d, frozen(n, d)(w, ix(NEW)), w, ix(NEW), demean=True)
    save("robust", R)
def extra():
    F = json.load(open(f"{OUT}/finalists.json")); d = load(); R = {}; w = np.flatnonzero(d.yr >= 2013); wall = np.flatnonzero(d.yr >= 2005); new, pool = ix(NEW), ix(POOL); e = lambda q: [round(q["link"], 4), round(q["se"], 4)]
    for n in (F["direction"], F["other"]):
        f = frozen(n, d); q = R[n] = {}
        q["group, new, 2013-25"] = {g: e(link(d, f(w, ix(M)), w, ix(M))) for g in dict.fromkeys(GROUP[m] for m in NEW) for M in [[m for m in NEW if GROUP[m] == g]]}; q["group, new, 2005-25"] = {g: e(link(d, f(wall, ix(M)), wall, ix(M))) for g in dict.fromkeys(GROUP[m] for m in NEW) for M in [[m for m in NEW if GROUP[m] == g]]}
        q["period, new"] = {f"{a}-{b}": e(link(d, f(v, new), v, new)) for a, b in ((2005, 2008), (2009, 2012), (2013, 2016), (2017, 2020), (2021, 2025)) for v in [np.flatnonzero((d.yr >= a) & (d.yr <= b))]}
        s = f(w, new); C = d.C[np.ix_(w, new)]; tr = np.abs(C[..., :3].mean(2)); vix = np.repeat(d.mac[w][:, 4:5], len(new), 1)
        for k, z in (("own volatility rising", C[..., 3] > np.median(C[..., 3])), ("own volatility falling", C[..., 3] <= np.median(C[..., 3])), ("strong trend", tr > np.median(tr)), ("weak trend", tr <= np.median(tr)), ("market fear high", vix > 0), ("market fear low", vix <= 0)): q[k] = e(link(d, np.where(z, s, np.nan), w, new))
        y = d.y[np.ix_(w, new)]; k = np.isfinite(y); z = s / np.sqrt((s[k] ** 2).mean()); hi, lo = np.nanpercentile(y, [90, 10]); q["size of position on"] = dict(all=z[k].mean(), largest_rises=z[k & (y >= hi)].mean(), largest_falls=z[k & (y <= lo)].mean()); x = np.sign(z); q["share right"] = float((x[k] == np.sign(y[k])).mean()); q["share right, always long"] = float((y[k] > 0).mean())
    # independent bets
    def neff(s, w, m): p = np.where(np.isfinite(d.y[np.ix_(w, m)]), s * d.y[np.ix_(w, m)], np.nan); c = pd.DataFrame(p).corr(min_periods=100).fillna(0).values.copy(); np.fill_diagonal(c, 1); N = len(m); return dict(markets=N, mean_corr=(c.sum() - N) / N / (N - 1), bets=N * N / c.sum(), spread=N * N / (c ** 2).sum())
    fd = frozen(F["direction"], d); fo = frozen(F["other"], d); B = R["independent bets 2013-25"] = {}
    for nm, m in (("pool", pool), ("new", new), ("both", np.r_[pool, new])): B[nm] = {F["direction"]: neff(fd(w, m), w, m), F["other"]: neff(fo(w, m), w, m), "long": neff(np.ones((len(w), len(m))), w, m), **{c: neff(d.X[np.ix_(w, m)][..., k], w, m) for k, c in enumerate(CLUES) if c in ("oi_own", "oi_class", "link", "macro")}}
    # after the exam, diagnosis: never-used markets 2005-12 when the years are unseen too (refit forward by year on the pool)
    w5 = np.flatnonzero((d.yr >= 2005) & (d.yr <= 2012)); R['new markets 2005-12, years seen / unseen'] = {n: [e(link(d, frozen(n, d)(w5, new), w5, new)), e(link(d, adaptive_run(n, d, d.yr, 2005, pool, new)[w5], w5, new))] for n in NAMES if n[0] != 'A'}
    # learning curve
    g = np.random.default_rng(960004); L = R["learning curve"] = {}; w0 = np.flatnonzero((d.yr >= 2005) & (d.yr <= 2012))
    for n in ("D1", F["direction"], "W1"):
        for k in (1, 5, 10, 19):
            a, b, c_ = [], [], []
            for _ in range(30 if k < 19 else 1): f = frozen(n, d, np.sort(g.choice(pool, k, replace=False)), 300.); a.append(link(d, f(w, new), w, new)["link"]); b.append(link(d, f(w0, new), w0, new)["link"]); c_.append(link(d, f(w, pool), w, pool)["link"])
            L[f"{n} {k}"] = dict(new_2013=np.mean(a), spread=np.std(a), new_2005_12=np.mean(b), pool_2013=np.mean(c_))
    R["clues alone, new 2013-25"] = {c: e(link(d, d.X[np.ix_(w, new)][..., k], w, new)) for k, c in enumerate(CLUES)}; R["clues alone, pool 2013-25"] = {c: e(link(d, d.X[np.ix_(w, pool)][..., k], w, pool)) for k, c in enumerate(CLUES)}
    fr = frozen("R1", d); R["regime slopes"] = [dict(zip(CLUES, np.round(b, 4))) for b in fr.slopes]; R["regime share"] = float(fr.state[w].mean()); save("extra", R)
def world(k, seed, dies=False, T=1150, N=41, TR=600):
    """Weekly simulated panel: 41 markets in 4 classes, fat tails, changing volatility, common crashes, markets that die. Clue 0 is real (strength k), clue 1 echoes the past price, the rest are noise."""
    g = np.random.default_rng([960100, seed]); c = np.arange(N) % 4; ar = lambda sh, p: (lambda e: [e.__setitem__(t, p * e[t - 1] + (1 - p * p) ** .5 * e[t]) for t in range(1, len(e))] and e)(g.standard_normal(sh)); t4 = lambda sh: np.clip(g.standard_t(4, sh) / 2 ** .5, -8, 8)
    x = (ar((T, 4, 7), .95)[:, c] + ar((T, N, 7), .95)) / 2 ** .5; e = .35 * t4((T, 1)) + .4 * t4((T, 4))[:, c] + (1 - .35 ** 2 - .4 ** 2) ** .5 * t4((T, N)); v = np.exp(.35 * ar((T, 1), .97) + .2 * ar((T, N), .97)); on = np.ones(T); on[TR if dies else T:] = 0; y = e + k * on[:, None] * x[..., 0]; y -= 3.5 * (g.random((T, 1)) < .004) * np.where(c == 3, 1, .5); y = y + .04 * (c == 3); r = y * v; s = np.cumsum(np.vstack([np.zeros((1, N)), r]), 0)[:-1]; vol = np.sqrt(pd.DataFrame(np.vstack([np.ones((1, N)), r ** 2])[:-1]).ewm(halflife=8).mean().values); m = lambda n: np.nan_to_num((s - np.roll(s, n, 0)) / vol / n ** .5) * (np.arange(T) >= n)[:, None]; x[..., 1] = (.7 * np.clip(m(4), -3, 3) + .7 * x[..., 1]); C = np.stack([m(4), m(13), m(52), np.log(v / vol)], 2); Y = r / vol; dead = g.choice(N, 4, replace=False)
    for j in dead: Y[g.integers(300, T):, j] = np.nan
    Y[:52] = np.nan; d = Data({q: np.clip(z, -3, 3) for q, z in zip(CLUES + CTRL, np.concatenate([x, C], 2).transpose(2, 0, 1))}, Y, ar((T, 5), .97), ["commodity", "currency", "bond", "share"] * 10 + ["commodity"]); d.yr = 2001 + (np.arange(T) - TR) // 52 + 12; d.V = vol * .025; return d
def worlds():
    K = {"none": (0, 0), "link .02": (.02, 0), "link .05": (.05, 0), "dies": (.05, 1)}; kind = sys.argv[2].replace("_", " "); n0 = 25; A = {n: [] for n in NAMES + ["raw_clues"]}; tr = np.arange(19); nw = np.arange(19, 41)
    for i in range(n0):
        d = world(*[K[kind][0], 1000 * list(K).index(kind) + i, K[kind][1]]); w = np.flatnonzero(d.yr >= 2013); w0 = np.flatnonzero(d.yr < 2013)[:-1]
        for n in A:
            s = d.X[np.ix_(w, nw)].sum(2) if n == "raw_clues" else adaptive_run(n, d, d.yr, 2013, tr, nw)[w] if n[0] == "A" else fit(n, d, w0, tr)(w, nw); q = link(d, s, w, nw); r = book(s, d.y[np.ix_(w, nw)], d.V[np.ix_(w, nw)], n == "V1")[0]; X = d.X[np.ix_(w, nw)]; cc = lambda j: np.corrcoef(s.ravel(), X[..., j].ravel())[0, 1]; h = len(w) // 2; A[n].append([q["link"], q["p"] < .05, pts(r), cc(0), abs(cc(1)), np.abs(s[-52:]).mean() / np.abs(s[:52]).mean()])
    save("worlds_" + sys.argv[2], {n: dict(zip("link found points on_real_clue on_misleading size_end_vs_start".split(), np.mean(v, 0))) for n, v in A.items()})
