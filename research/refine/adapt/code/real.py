"""Learners on markets. python real.py dev|conf"""
from lib import *
import functools
def placebo(fn, seed=4):
    """evidence of another market of the same group (moved along the list by a random step)"""
    def f(X, g):
        n = X.shape[1]; k = np.random.default_rng(seed).integers(n // 4, 3 * n // 4); return fn(np.where(np.isfinite(X), np.nan_to_num(np.roll(X, k, 1)), np.nan), g)
    return f
def clue(G):
    """slope of the next year's advantage on the advantage so far, by calendar-year blocks, own and pooled"""
    o = {}
    for g, d in G.items():
        D = d["X"] - d["X"][..., F0:F0 + 1]; y = yr(g); keep = [i for i in range(NA) if i != F0]; n = len(D) // 12; A = np.stack([np.nanmean(D[12 * i:12 * i + 12], 0) for i in range(n)]) * y; c = np.stack([np.isfinite(D[12 * i:12 * i + 12, :, 0]).sum(0) for i in range(n)]); A[c < 9] = np.nan; S, Q = [], []
        for i in range(1, n):
            P_ = np.nanmean(A[:i], 0)[:, keep]; N = A[i][:, keep]; ok = np.isfinite(P_).all(1) & np.isfinite(N).all(1)
            if ok.sum() < 3: continue
            a, b = P_[ok], N[ok]; am, bm = a.mean(0), b.mean(0); S.append((((a - am) * (b - bm)).sum(), ((a - am) ** 2).sum())); Q.append(((am * bm).sum(), (am ** 2).sum()))
        r = np.random.default_rng(1); f = lambda Z: Z[..., 0].sum(-1) / Z[..., 1].sum(-1); o[g] = {}
        for k, Z in (("a market's own departure from the group", np.array(S)), ("group average", np.array(Q))): j = r.integers(0, len(Z), (2000, len(Z))); o[g][k] = [float(f(Z)), float(f(Z[j]).std()), len(Z)]
    return o
NB = {"SHRUNK spread .1": functools.partial(shrunk, tau=.1), "SHRUNK spread .4": functools.partial(shrunk, tau=.4), "MIX half rate": functools.partial(mix, eta=.05), "MIX double rate": functools.partial(mix, eta=.2), "MIX no floor": functools.partial(mix, floor=0.), "MIX floor 50%": functools.partial(mix, floor=.5), "FORGET 1 year": functools.partial(mixforget, forget=1.), "FORGET 4 years": functools.partial(mixforget, forget=4.), "ROLLBACK half": functools.partial(rollback, limit=.175), "ROLLBACK double": functools.partial(rollback, limit=.7), "GATE 2 years": functools.partial(gate, mem=2.), "GATE 8 years": functools.partial(gate, mem=8.), "POOLED no margin": functools.partial(pooled, margin=0.), "POOLED margin 2": functools.partial(pooled, margin=2.)}
REF = {"start mix, never learns": lambda X, g: np.broadcast_to(START, X.shape).copy(), "all settings equal, never learns": lambda X, g: np.full(X.shape, 1 / NA)}
def go(MK, name, L=LEARN, nb=True, dbl=True):
    G = prepare(MK); fn = dict(L) | ({'POOLED': pooled, 'GATE v1': gate_v1} if name.startswith('dev') else {}); 
    if nb: fn |= NB | REF | {"PLACEBO " + k: placebo(v) for k, v in L.items()}
    D, R = evaluate(G, fn); T = table(D, R); O = dict(markets={g: len(d["names"]) for g, d in G.items()}, learners=T, clue=clue(G))
    if dbl: D2, R2 = evaluate(prepare(MK, 2.), L, 2.); O["double cost"] = table(D2, R2)
    O["by kind"] = {k: {u: [float(np.mean([D[k][m][0].mean() * PP[D[k][m][1]] ** .5 for m in D[k] if MK[m][2] == u])), sum(MK[m][2] == u for m in D[k])] for u in sorted({MK[m][2] for m in D[k]})} for k in L}
    print(name, O["markets"], json.dumps(clean(O["clue"])))
    for k, o in T.items(): z = lambda b: " ".join(f"{g} {o[g][0]:+.3f}({o[g][1]:.3f})" for g in b if g in o); print(f"{k:32s} {z(['coin','other','both'])} p {o['both'][2]:.3f} raw {clean(o['raw_unscaled'])} fall {clean(o['fall_equal_risk_learner_frozen'])} better {o['better_share']:.2f} turn {o['turnover_ratio']:.2f}" + (f" x2 {O['double cost'][k]['both'][0]:+.3f}" if dbl and k in L else ""))
    save("real_" + name, O); return O
if __name__ == "__main__":
    w = sys.argv[1]
    if w == "dev": go(dev(), "dev" + (sys.argv[2] if len(sys.argv) > 2 else ""))
    elif w == "conf": go(conf(), "conf")
