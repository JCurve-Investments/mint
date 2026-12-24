"""Shadow Clone: rival learners practise on worlds made from real 60-day blocks, settings are frozen, then one exam on another world maker (wild, shock; seeds from 7,100,001).
Eight clues, one of them (or none) real. Every learner sees only finished outcomes. usage: learners_lab.py practice | exam"""
from core import *
from sklearn.ensemble import HistGradientBoostingRegressor
N = b.T_ + b.WARM; K = 8; S0 = b.WARM + 1000; OUT = "/tmp/work/mind/lab"; HALF = b.WARM + 1000 + (N - b.WARM - 1000) // 2; os.makedirs(OUT, exist_ok=True)
SCN = {"strong": .15, "moderate": .07, "weak": .03, "none": 0., "reversing": .15, "fading": .15, "dies": .15, "strong in crashes": .15}
def beta_(nm, k):
    t = np.arange(N); v = SCN[nm] * np.ones(N)
    if nm == "reversing": v[t >= HALF] = -.15
    if nm == "dies": v[t >= HALF] = 0.
    if nm == "fading": v = .15 * np.clip(1 - (t - S0) / (N - S0), 0, 1)
    return v * k
def world(gen, nm, n, seed, markets):
    """Returns of the markets with clue 0 planted; clues [market][world, day, 8]."""
    g = np.random.default_rng(seed); phi = .5 ** (1 / 5); k = 5 ** .5 * (1 - phi) / (1 - phi ** 5); be = beta_(nm, k); q = lambda r: pd.DataFrame(r.T).ewm(halflife=20, min_periods=5).std().shift(1).bfill().values.T; R, X, V = [], [], []; gold = None
    for m in range(markets):
        rb, rg = b.worlds(gen, n, seed + 1 + 31 * m); gold = rg if m == 0 else gold; r = (rb, rg)[m % 2]; x = np.stack([b._clue(np.random.default_rng(seed + 977 * m + 7 * c + 5), n, N, 5, 1.)[0] for c in range(K)], 2).astype(np.float32); s = q(r); y = r.copy(); y[:, 1:] += be[1:] * x[:, :-1, 0] * s[:, 1:]; y = np.clip(y, -.6, .6); R.append(y); X.append(x); V.append(q(y))
    return R, X, V, gold
def outcomes(R, V):
    Y = []
    for r, v in zip(R, V): c = np.cumsum(r, 1); y = np.full(r.shape, np.nan); y[:, :-5] = (c[:, 5:] - c[:, :-5]); vn = np.c_[v[:, 1:], v[:, -1:]]; y = np.clip(y / (np.maximum(vn, 1e-4) * 5 ** .5), -3, 3); Y.append(np.nan_to_num(y - np.nanmean(y[:, :S0 - 10], 1, keepdims=True)))      # average move of the first years removed
    return Y
LAGY = 6
def stats_(X, Y):
    c = sum((x * y[..., None]) for x, y in zip(X, Y)); s2 = sum((x * y[..., None]) ** 2 for x, y in zip(X, Y)); z = lambda a: np.concatenate([np.zeros((a.shape[0], LAGY, K)), a[:, :-LAGY]], 1); return z(c) / 5, z(s2) / 5           # /5: overlapping five-day outcomes
def hold_(w, every): i = (np.arange(N) // every) * every; return w[:, i]
def weights(kind, c, s2, M, p, X=None, Y=None, V=None):
    """Weights [world, day, 8] (known before the day's bet). M markets give M/5 independent observations a day."""
    n = c.shape[0]; cnt = np.arange(N)[None, :, None] * M / 5.; pen = p.get("pen", 300.); C = np.cumsum(c, 1); e = 21
    if kind == "frozen": w = np.repeat((C[:, S0:S0 + 1] / (cnt[:, S0:S0 + 1] + pen)), N, 1); return w
    if kind == "monthly": return hold_(C / (cnt + pen), e)
    if kind in ("forget", "rls"):
        lam = .5 ** (1 / p["hl"]) if kind == "forget" else p["lam"]; pen = pen if kind == "forget" else 10.; from_ = pd.DataFrame(c.transpose(1, 0, 2).reshape(N, -1)).ewm(alpha=1 - lam, adjust=False).mean().values.reshape(N, n, K).transpose(1, 0, 2) / (1 - lam); ct = (1 - lam ** np.arange(N))[None, :, None] / (1 - lam) * M / 5.; w = from_ / (ct + pen); return hold_(w, e) if kind == "forget" else w
    if kind == "gate": t = C / np.sqrt(np.cumsum(s2, 1) * 1.0 + 1e-9) ; t = t; w = C / (cnt + pen); return hold_(np.where(np.abs(t) > p["t"], w, 0.), e)
    if kind == "detector":                                                              # monthly fit; a clue whose last year disagrees with its record at t < -limit loses its older past
        w = np.zeros((n, N, K)); st0 = np.zeros((n, K), int); C0 = np.concatenate([np.zeros((n, 1, K)), C], 1); S = np.concatenate([np.zeros((n, 1, K)), np.cumsum(s2, 1)], 1); I, J = np.indices((n, K))
        for t in range(0, N, e):
            if t > 400: rec = C0[:, t] - C0[:, t - 250]; tt = rec / np.sqrt(S[:, t] - S[:, t - 250] + 1e-9); old = C0[:, t - 250] - C0[I, np.minimum(st0, t - 250), J]; hit = (tt * np.sign(old) < -p["limit"]) & (st0 < t - 250); st0 = np.where(hit, t - 250, st0)
            w[:, t:t + e] = ((C0[:, t] - C0[I, np.minimum(st0, t), J]) / ((t - np.minimum(st0, t)) * M / 5. + pen))[:, None]
        return w
    if kind in ("experts", "bandit"):                                                   # each clue in both directions is an expert; result = its own daily bet
        g = c * 5 / M ** .5; G = np.concatenate([g, -g], 2)
        if kind == "bandit": q = np.cumsum(G, 1); q = q - np.concatenate([np.zeros((n, 90, 2 * K)), q[:, :-90]], 1); u = p["eta"] / 90 ** .5 * q / 5 ** .5; u = np.exp(u - u.max(2, keepdims=True)); W = u / u.sum(2, keepdims=True)
        else:
            W = np.zeros((n, N, 2 * K)); u = np.full((n, 2 * K), 1 / (2 * K))
            for t in range(N): u = u * np.exp(p["eta"] * np.clip(G[:, t], -4, 4) / 5); u = u / u.sum(1, keepdims=True); u = (1 - 1 / 250) * u + 1 / 250 / (2 * K); W[:, t] = u
        return W[..., :K] - W[..., K:]
    if kind == "vote": return np.ones((n, N, K)) / K
    if kind == "true clue known": w = np.zeros((n, N, K)); w[..., 0] = 1; return w
def scores(kind, X, Y, V, p, c, s2):
    """One standardised score per market, and the weights."""
    M = len(X)
    if kind == "regime":                                                                # separate weights for calm and stormy days of each market, pulled to the common ones
        reg = [np.nan_to_num(v > np.median(v[:, :S0], 1, keepdims=True)) * 1. for v in V]; w0 = weights("monthly", c, s2, M, p); O = []; W = []
        for g in (0, 1): k = [r if g else 1 - r for r in reg]; cg = stats_([x * q[..., None] for x, q in zip(X, k)], Y)[0]; ng = np.cumsum(sum(k), 1)[..., None] / 5.; W.append(hold_((np.cumsum(cg, 1) + p["pen"] * w0) / (ng + p["pen"]), 21))
        return [unit((x * np.where(r[..., None] > 0, W[1], W[0])).sum(2), W[0]) for x, r in zip(X, reg)], (W[0] + W[1]) / 2
    if kind == "trees":
        n = X[0].shape[0]; S = [np.zeros((n, N)) for _ in X]; step = 1 if M == 1 else 5
        for i in range(n):
            for t0 in range(S0, N, 365):
                tr = np.arange(0, t0 - LAGY, step); A = np.concatenate([x[i, tr] for x in X]); yy = np.concatenate([y[i, tr] for y in Y]); m = HistGradientBoostingRegressor(max_iter=p["rounds"], learning_rate=.03, max_leaf_nodes=4, min_samples_leaf=max(20, len(yy) // 40), l2_regularization=50, random_state=0, early_stopping=False).fit(A, yy); sd = m.predict(A).std() + 1e-9; mu = m.predict(A).mean()
                for x, s in zip(X, S): s[i, t0:t0 + 365] = (m.predict(x[i, t0:t0 + 365]) - mu) / sd
        return S, None
    w = weights(kind, c, s2, M, p); return [unit((x * w).sum(2), w) for x in X], w
def unit(s, w): k = np.sqrt((w ** 2).sum(2)); return np.where(k > 1e-12, s / np.maximum(k, 1e-12), 0.)
def account(R, V, S, gold, M):
    rb = R[0]; g = np.random.default_rng(0)
    if M == 1: a = b._account(rb, gold, S[0], "btc", "size", 0, 1., 1, g); base, new = a[0][:, S0:], a[1][:, S0:]
    else:
        base = b._account(rb, gold, S[0], "btc", "stream", 0, 1., M, g)[0][:, S0:]; P = 0.
        for r, v, s in zip(R, V, S): z = np.c_[np.zeros((len(s), 1)), s[:, :-1]]; w = np.clip(np.clip(z, -2.5, 2.5) * .10 / 365 ** .5 / np.maximum(v, 1e-4), -1.5, 1.5); w = pd.DataFrame(w.T).ewm(halflife=2).mean().values.T; P = P + w * r - np.abs(np.diff(w, axis=1, prepend=0)) * .0004
        P = P[:, S0:]; k = .2 * base.std(1, keepdims=True) / np.maximum(P.std(1, keepdims=True), 1e-9); new = base + np.where(P.std(1, keepdims=True) > 1e-9, np.minimum(k, 3.), 0) * P
    sb, sn = base.std(1), np.maximum(new.std(1), 1e-9); d = new * (sb / sn)[:, None] - base; T = d.shape[1]; q = d[:, :T // 91 * 91].reshape(len(d), -1, 91).mean(2); return 36500 * d.mean(1), q.mean(1) / np.maximum(q.std(1), 1e-12) * q.shape[1] ** .5, 36500 * d[:, HALF - S0:].mean(1)
def drop(w):
    """Months after the clue dies until the share of the bet on it has halved; 78 or more = never inside the world."""
    s = np.abs(w[..., 0]) / np.maximum(np.sqrt((w ** 2).sum(2)), 1e-12); s0 = s[:, HALF - 1]; a = s[:, HALF:] < .5 * s0[:, None]; k = np.where(a.any(1), a.argmax(1), N - HALF); return float(np.median(k[s0 > .3])) / 30.4 if (s0 > .3).sum() > 3 else None
def run(kinds, scn, gen, n, seed, M, verbose=True):
    O = {}
    for j, nm in enumerate(scn):
        R, X, V, gold = world("shock" if nm == "strong in crashes" else gen, nm, n, seed + 5000 * j, M); Y = outcomes(R, V); c, s2 = stats_(X, Y)
        for lab_, (kind, p) in kinds.items():
            S, w = scores(kind, X, Y, V, p, c, s2); G, t, G2 = account(R, V, S, gold, M); o = dict(gain=float(G.mean()), se=float(G.std() / n ** .5), looks_significant=float((t > 1.67).mean()), worlds_better=float((G > 0).mean()), after_the_change=float(G2.mean()))
            if w is not None: q = np.abs(w[:, S0:]); o["bet_on_useless_clues"] = float((q[..., 1:].sum(2) / np.maximum(q.sum(2), 1e-12)).mean()) if nm != "none" else float((q.sum(2) > 1e-12).mean()); o["months_to_halve"] = drop(w) if nm in ("dies", "reversing") else None
            O.setdefault(lab_, {})[nm] = o
    return O
GRID = {"monthly": [dict(pen=p) for p in (100., 300., 1000.)], "forget": [dict(pen=p, hl=h) for p in (100., 300.) for h in (365, 1095, 2190)], "rls": [dict(lam=l) for l in (.995, .998, .999)], "regime": [dict(pen=p) for p in (100., 300., 1000.)], "detector": [dict(pen=300., limit=q) for q in (1., 1.5, 2.)], "gate": [dict(pen=300., t=t) for t in (1., 2., 3.)], "experts": [dict(eta=e) for e in (.05, .2, .8)], "bandit": [dict(eta=e) for e in (1., 3., 10.)], "trees": [dict(rounds=q) for q in (30, 60)]}
def practice():
    F = {}
    for M in (1, 12):
        K_ = {f"{k}|{json.dumps(p)}": (k, p) for k, P in GRID.items() for p in P if k != "trees" or M == 1}; O = run(K_, ["strong", "moderate", "none", "reversing"], "blocks", 60 if M == 1 else 40, 6100001 + 100 * M, M); best = {}
        for a, o in O.items(): k, p = a.split("|"); v = np.mean([x["gain"] for x in o.values()]); print(M, a, round(v, 2), flush=True); best.setdefault(k, []).append((v, p))
        F[str(M)] = {k: json.loads(max(v)[1]) for k, v in best.items()}
    F["12"]["trees"] = F["1"]["trees"]; json.dump(F, open(f"{OUT}/learner_settings.json", "w"), indent=1); print(F)
def exam(M):
    F = json.load(open(f"{OUT}/learner_settings.json"))[str(M)]; K_ = {k: (k, p) for k, p in F.items()} | {"frozen": ("frozen", F["monthly"]), "vote": ("vote", {}), "true clue known": ("true clue known", {})}; tr = K_.pop("trees"); n = 100 if M == 1 else 60; O = run(K_, list(SCN), "wild", n, 7100001 + 1000000 * (M > 1), M); O |= run({"trees": tr}, list(SCN), "wild", 40 if M == 1 else 16, 7100001 + 1000000 * (M > 1), M); json.dump(b.clean(dict(settings=F, results=O, markets=M)), open(f"{OUT}/learner_exam_{M}.json", "w"), indent=1); f = lambda x: "  -  " if x is None else f"{x:5.1f}"
    print("markets", M); print(f"{'':16s}" + " ".join(f"{s[:9]:>10s}" for s in SCN) + "  false  bet none | months dies/reverse")
    for k, o in O.items(): print(f"{k:16s}" + " ".join(f"{o[s]['gain']:+5.1f}({o[s]['se']:.1f})" for s in SCN), f"{o['none']['looks_significant']:.2f}", o["none"].get("bet_on_useless_clues"), f(o["dies"].get("months_to_halve")), f(o["reversing"].get("months_to_halve")), "after change: rev %+.1f dies %+.1f" % (o["reversing"]["after_the_change"], o["dies"]["after_the_change"]))
if __name__ == "__main__": practice() if sys.argv[1] == "practice" else exam(int(sys.argv[2]))
