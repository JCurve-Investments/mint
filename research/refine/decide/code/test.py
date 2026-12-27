"""Corrections against MINT's rule, market by market. python test.py old | A | B"""
from model import *
import sys
TC = dict(coin=dict(c0=.0015, c1=0.), other=dict(c0=.0005, c1=0.)); BASE = dict(coin=COIN, other=GOLD); PL = dict(coin=(40, 1.5, .3, .04), other=(80, .5, .3, .02)); _t = {}
def tab(g, H, s, m, ga):
    if (g, H, s, m, ga) not in _t: _t[g, H, s, m, ga] = dp(BASE[g], "W", H, s, m, ga)
    return _t[g, H, s, m, ga]
def planner(r, v, g, mult=1., H=None, s=None, m=None):
    H0, s0, m0, ga = PL[g]; H, s, m = H or H0, s or s0, m or m0; K = BASE[g]; x = np.zeros_like(r); x[1:] = np.clip(r[1:] / np.maximum(v[:-1], 1e-6), -4, 4); sd = np.sqrt(np.r_[1., (np.cumsum(x[1:] ** 2, 0) / np.arange(1, len(x))[:, None])[:, 0]]); x = x / np.maximum(pd.Series(sd).where(np.arange(len(sd)) > 100, 1.).values[:, None], .3)      # scale known so far only
    B = belief(x, K["ppy"], "W", H, s, m); a, u, P = tab(g, H, s, m, ga); c = TC[g]; o, W = runP(r, v, B, a, u, P, K["tgt"] / K["ppy"] ** .5, K["cap"], K["fund"] / K["ppy"], c["c0"] * mult, 0., K["lag"], .1); return o, W, B + m / K["ppy"] ** .5
def rule(r, v, g, f=0., mult=1., brake=(.15, .5), always=False):
    K = dict(BASE[g], c0=TC[g]["c0"] * mult, c1=0.); s = np.ones_like(r) if always else f + (1 - f) * signal(r, K); return mintrule(r, v, K, sig=s, brake=brake)
def block(D, ppy_of, w, B=3000, L=91, seed=9):
    """D: name -> (daily difference in risk units, group). Average Sharpe difference by group and the weighted mean, all markets redrawn together in 91-day blocks."""
    cols = {}
    for g in ("coin", "other"):
        X = [d * ppy_of[g] ** .5 / len(d) for d, h in D.values() if h == g]
        if X: cols[g] = pd.concat(X, axis=1).fillna(0).sum(axis=1) / len(X)
    X = pd.concat(cols, axis=1); X = X.reindex(pd.date_range(X.index[0], X.index[-1])).fillna(0); out = {}
    for g in list(cols) + ["both"]:
        z = X[g] if g != "both" else sum(w[k] * X[k] for k in cols); z = z.loc[z.ne(0).idxmax():z[::-1].ne(0).idxmax()].values if g != "both" else z.values; n = len(z)
        if g == "both" and len(cols) == 2: out[g] = [out["coin"][0] * .5 + out["other"][0] * .5, (.25 * out["coin"][1] ** 2 + .25 * out["other"][1] ** 2 + .5 * cov) ** .5]; continue
        if g == "both": continue
        rng = np.random.default_rng(seed); C = np.r_[0, np.cumsum(z)]; a = rng.integers(0, n - L + 1, (B, n // L)); q = (C[a + L] - C[a]).sum(1) * n / (n // L * L); out[g] = [float(z.sum()), float(q.std())]
        if len(cols) == 2 and g == "other": Y = X[["coin", "other"]].values; m = len(Y) // L; S = np.add.reduceat(Y[:m * L], np.arange(0, m * L, L)); S = S[(S != 0).all(1)]; cov = float((S - S.mean(0))[:, 0] @ (S - S.mean(0))[:, 1])
    from math import erf
    return {k: dict(diff=v[0], se=v[1], p=.5 * (1 - erf(v[0] / v[1] / 2 ** .5))) for k, v in out.items()}
def run(MK, name, full=True):
    PP = dict(coin=365, other=252); C = {"PLANNER": lambda r, v, g, q: planner(r, v, g, q)[0], "FLOOR": lambda r, v, g, q: rule(r, v, g, .5, q)[0], "constant risk held": lambda r, v, g, q: rule(r, v, g, 0, q, (9., 1.), True)[0]}
    if full:
        for k, a in (("half-life half", dict(H=.5)), ("half-life double", dict(H=2.)), ("spread low", dict(s=2 / 3)), ("spread high", dict(s=4 / 3)), ("premium half", dict(m=.5)), ("premium double", dict(m=2.))): C["PLANNER " + k] = lambda r, v, g, q, a=a: planner(r, v, g, q, **{z: PL[g]["Hsm".index(z)] * y for z, y in a.items()})[0]
        C["FLOOR .25"] = lambda r, v, g, q: rule(r, v, g, .25, q)[0]; C["FLOOR .75"] = lambda r, v, g, q: rule(r, v, g, .75, q)[0]; C["FLOOR no brake"] = lambda r, v, g, q: rule(r, v, g, .5, q, (9., 1.))[0]
    if full == "old": C["MINT no brake"] = lambda r, v, g, q: rule(r, v, g, 0., q, (9., 1.))[0]
    D = {k: {} for k in C}; D2 = {k: {} for k in C}; F = {k: [] for k in C}; off, sl, sub = {}, {}, {}
    for n, (s, g, sb) in MK.items():
        r = s.values[:, None].astype(float); v = np.maximum(vols(r), 1e-6); K = BASE[g]; p = PP[g]
        for q, DD in ((1., D), (2., D2)):
            b = rule(r, v, g, 0., q)[0][250:, 0]; sb_ = b.std()
            if sb_ < 1e-9: break
            for k, fn in C.items():
                a = fn(r, v, g, q)[250:, 0]; sa = a.std()
                if sa < 1e-9: a = b * 0; sa = 1.
                DD[k][n] = (pd.Series(a / sa - b / sb_, s.index[250:]), g)
                if q == 1.: t = .10 / p ** .5; F[k].append((g, 100 * float(mdd(a / sa * t)), 100 * float(mdd(b / sb_ * t)), a.mean() / sa * p ** .5, b.mean() / sb_ * p ** .5))
        L = K["lag"]; x = np.zeros(len(r)); x[1:] = np.clip(r[1:, 0] / v[:-1, 0], -4, 4); sig = signal(r, K)[:, 0]; B = planner(r, v, g)[2][:, 0]; i = np.arange(250, len(r) - 1 - L); z = pd.Series(np.where(sig[i] == 0, x[i + 1 + L], np.nan), s.index[i]).dropna(); off[n] = (z, g); sl[n] = (B[i], x[i + 1 + L], s.index[i], g); sub[n] = sb
    O = {k: dict(**{"cost x1": block(D[k], PP, dict(coin=.5, other=.5)), "cost x2": block(D2[k], PP, dict(coin=.5, other=.5))}, fall_equal_risk={g: [float(np.mean([f[1] for f in F[k] if f[0] == g])), float(np.mean([f[2] for f in F[k] if f[0] == g]))] for g in PP}, sharpe={g: [float(np.mean([f[3] for f in F[k] if f[0] == g])), float(np.mean([f[4] for f in F[k] if f[0] == g]))] for g in PP}, better=float(np.mean([f[3] > f[4] for f in F[k]]))) for k in C}
    O["clue FLOOR: yearly reward for risk on days the signal is off"] = block(off, PP, dict(coin=.5, other=.5))
    cl = {}
    for g in PP:
        Q = [(b, x, d) for b, x, d, h in sl.values() if h == g]
        if not Q: continue
        P_ = pd.concat([pd.DataFrame(dict(b=b, x=x, bb=1.), d) for b, x, d in Q]); P_["xy"], P_["xx"] = P_.b * P_.x, P_.b ** 2; G = P_.groupby(P_.index.to_period("Q"))[["xy", "xx", "x", "b", "bb"]].sum().values; f = lambda S: (S[..., 0] / S[..., 1], (S[..., 0] - S[..., 2] * S[..., 3] / S[..., 4]) / (S[..., 1] - S[..., 3] ** 2 / S[..., 4])); j = np.random.default_rng(5).integers(0, len(G), (2000, len(G))); a, b = f(G.sum(0)); ab, bb = f(G[j].sum(1)); cl[g] = dict(slope_through_zero=[float(a), float(ab.std())], slope_with_level=[float(b), float(bb.std())])
    O["clue PLANNER: slope of next return on belief"] = cl; subs = sorted(set(sub.values())); O["by kind"] = {k: {u: [float(np.mean([x[0].mean() * PP[x[1]] ** .5 for n, x in D[k].items() if sub[n] == u])), sum(sub[n] == u for n in D[k])] for u in subs} for k in ("PLANNER", "FLOOR", "constant risk held")}
    O["markets"] = {g: sum(x[1] == g for x in D["FLOOR"].values()) for g in PP}
    save(f"test_{name}", O); print(name, O["markets"])
    f = lambda b: " ".join(f"{g} {x['diff']:+.3f}({x['se']:.3f}) p{x['p']:.3f}" for g, x in b.items())
    for k in C: print(f"{k:26s} x1 {f(O[k]['cost x1'])} | x2 both {O[k]['cost x2'].get('both', {'diff': 0})['diff']:+.3f} | fall {clean(O[k]['fall_equal_risk'])} Sharpe {clean(O[k]['sharpe'])} better {O[k]['better']:.2f}")
    for k in O:
        if k.startswith("clue") or k == "by kind": print(k, json.dumps(clean(O[k])))
    return O
if __name__ == "__main__":
    w = sys.argv[1]
    if w == "old":
        import fit
        MK = {}
        for k, (s, ppy, kd) in fit.old().items(): r = s.pct_change().dropna(); MK[k] = ((r - (0 if kd == "coin" else .015 / 252)).replace([np.inf, -np.inf], 0), "coin" if kd == "coin" else "other", kd)
        run({k: x for k, x in MK.items() if len(x[0]) > 400}, "old", "old")
    elif w == "null":
        rng = np.random.default_rng(int(sys.argv[2])); H, s = float(sys.argv[3]), float(sys.argv[4]); m = float(sys.argv[5]); MK = {}
        for g, n, T, vol in (("coin", 40, 1300, 1.), ("other", 80, 4000, .2)): K = dict(BASE[g]); r, _ = world(dict(K, vol=vol), "W", H, s, m, yrs=T // K["ppy"] + 1, n=n, seed=int(rng.integers(1e6)), vol=vol); ix = pd.date_range("2017-07-01" if g == "coin" else "2009-01-01", periods=len(r), freq="D" if g == "coin" else "B"); MK.update({f"{g}{i}": (pd.Series(r[:, i], ix), g, g) for i in range(n)})
        run(MK, "world_" + "_".join(sys.argv[2:]), False)
    else: import unused; O, d = unused.load(); run(unused.half(O, 0 if w == "A" else 1), "unused_" + w)
