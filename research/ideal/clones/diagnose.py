"""After the exam, descriptive only: why did the training gains not carry over? No rule is chosen or changed here."""
import json
import numpy as np
import worlds as Wd, policy as Po, exam as Ex
F, W0 = Wd.F, Wd.W0; T = Ex.T; R = {}
util = lambda o: o[:, 0] - .5 * o[:, 1]; push = Wd.push
def smooth(rng, r, dec, a, z, X):
    t = np.arange(r.shape[1])[None]; m = (t >= a[:, None]) & (t < z[:, None]) & dec; e = np.log1p(r); g = m / m.sum(1, keepdims=True)
    return np.expm1(e + g * (X - (e * m).sum(1))[:, None])
for wk, half, fn in (("training weeks", 0, push), ("test weeks", 1, push), ("training weeks, smooth pushes", 0, smooth), ("test weeks, smooth pushes", 1, smooth)):
    Wd.push = fn; P = Wd.futures(Wd.source(half), 4000, 555000 + half); R[wk] = {}
    for a in ("btc", "gold"):
        Q = Po.prep(a, *Wd.asset(P, a)); k = P["kind"][a]; o, m = Po.run(Q, Po.OLD), Po.run(Q, list(T[a]["all at once"]["settings"].values()))
        A = util(m) - util(o); R[wk][a] = dict(score_gain=round(100 * A.mean(), 2), se=round(100 * A.std() / 4000 ** .5, 2), by_future={n: round(100 * A[k == j].mean(), 2) for j, n in enumerate(Wd.KINDS)},
            mean_return_change=round(100 * float((np.exp(m[:, 0]) - np.exp(o[:, 0])).mean()), 2), fall_change=round(100 * float((m[:, 1] - o[:, 1]).mean()), 2))
Wd.push = push
# old MINT simply betting less, matched to trained MINT's average fall, on the exam's futures
P = Wd.futures(Wd.source(1), 4000, 777001); D = {"btc": P["db"], "gold": P["dg"]}; acc = {}
for w in ("old", "M2"): acc[w] = sum(.5 * F.realised(a, Ex.trade(Po.prep(a, *Wd.asset(P, a)), w)[1], D[a])[:, W0:] for a in D)
sc = min(np.arange(.5, 1.01, .01), key=lambda s: abs(F.maxdd(s * acc["old"]).mean() - F.maxdd(acc["M2"]).mean()))
R["old MINT betting less"] = dict(scale=round(float(sc), 2), **Ex.stats(sc * acc["old"])); R["trained"] = Ex.stats(acc["M2"])
# same on real markets: old MINT scaled to trained MINT's volatility, by group (Sharpe-equivalent comparison)
M = json.load(open(f"{Wd.HERE}/out/exam_real.json"))["markets"]
for g, L in (("crypto", Ex.Fr.G1), ("other", Ex.Fr.G2)): R[f"real average sharpe, {g}"] = {w: round(float(np.mean([M[m][w]["sharpe"] for m in L])), 2) for w in ("old", "M1", "M2")}
json.dump(R, open(f"{Wd.HERE}/out/diagnose.json", "w"), indent=1); [print(k, v) for k, v in R.items()]
