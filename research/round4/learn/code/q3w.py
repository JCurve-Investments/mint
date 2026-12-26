"""Learners of Q3 in made-up worlds: ten incomes, weekly, 12 years; points a year at a 10% swing (after moving costs of .1% of the money moved)"""
from q3 import *
J = json.load(open(OUT + "/q3_A.json")); ch = {k: eval(v) for k, v in J["chosen"].items()}; O = {}; n = 624; Y = 52
def world(k, g):
    e = g.standard_normal((n, NS)) * .9 + .43 * g.standard_normal((n, 1)); m = np.zeros((n, NS)); s = g.standard_normal(NS)
    if k == "nothing pays": m[:] = 0
    if k == "all pay .5": m[:] = .5
    if k == "all lose .5": m[:] = -.5
    if k == "levels differ, spread 1": m[:] = s
    if k == "levels drawn anew every 3 years": m = np.repeat(g.standard_normal((4, NS)), n // 4, 0)
    if k == "all pay 1, then all die": m[:] = 1; m[n // 2:] = -.5
    if k == "weak spread .3": m[:] = .3 * s
    return e + m / Y ** .5, m
for k in ("nothing pays", "all pay .5", "all lose .5", "weak spread .3", "levels differ, spread 1", "levels drawn anew every 3 years", "all pay 1, then all die"):
    R = {q: [] for q in ("equal", "cash rule", "fitted once (3 years)", "renamed share", *ch)}
    for i in range(60):
        g = np.random.default_rng([12, i]); x, m = world(k, g); L = slice(156, None)
        def mon(P): W = np.vstack([np.ones((1, NS)) / NS, P[:-1]]); r = (W * x).sum(1) - .001 / (.10 / Y ** .5) * 1.0 * np.abs(np.diff(W, axis=0, prepend=W[:1])).sum(1); return r[L] 
        base = mon(np.ones((n, NS)) / NS); sd = base.std(); sc = lambda r: 10 * r.mean() * Y ** .5 / 1.0                                    # gain per unit of own money: no scaling, so cash counts as 0
        R["equal"].append(sc(base)); yr = pd.Series(base).rolling(52).sum().shift(1).fillna(1).values; R["cash rule"].append(sc(np.where(yr < 0, 0, base))); R["fitted once (3 years)"].append(sc(mon(np.repeat(fitz(x[:156])[None], n, 0)))); R["renamed share"].append(sc(mon(share(np.take_along_axis(x, np.array([g.permutation(NS) for _ in range(n)]), 1), *ch["share"]))))
        for q, p in ch.items(): R[q].append(sc(mon(learner(q, x, p))))
    O[k] = {q: [float(np.mean(v)), float(np.std(v) / 60 ** .5)] for q, v in R.items()}; print(k, {q: f"{v[0]:.1f} ({v[1]:.1f})" for q, v in O[k].items()})
save("q3_worlds", O)
