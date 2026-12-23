"""INTEL-1 part 4. usage: profit.py map | choose | exam"""
from perfect import *
import signals as Sg
from sklearn.ensemble import HistGradientBoostingRegressor as HG
def map():
    """Extra profit a year, at 10% yearly risk, of a signal with its own long and short positions. Formula: link x sqrt(independent bets a year) less costs; checked by simulation. sd a day 1.2% (futures), held 5 days; markets' bets linked 0.05."""
    O = {}; g = np.random.default_rng(951000)
    def f(rho, c, N, H=5, sd=.012, yr=252): B_ = N / (1 + .05 * (N - 1)); ir = (rho - 1.128 * c / (sd * H ** .5)) * (B_ * yr / H) ** .5; return 10 * ir, ir
    for nm, N, sd, yr, costs in (("21 futures", 21, .012, 252, (.0004, .0002, .0001)), ("Bitcoin and gold", 2, .02, 300, (.0006, .0002, .0001))):
        O[nm] = {f"strength {r}": {f"cost {100 * c:.2f}%": round(f(r, c, N, 5, sd, yr)[0], 2) for c in costs} for r in (.014, .017, .03, .05, .1)}; O[nm]["years to prove (80%)"] = {f"strength {r}": {f"cost {100 * c:.2f}%": (None if f(r, c, N, 5, sd, yr)[1] <= 0 else round((2.49 / f(r, c, N, 5, sd, yr)[1]) ** 2, 1)) for c in costs} for r in (.014, .017, .03, .05, .1)}
    for H in (1, 5, 21, 63): O.setdefault("21 futures, strength .014, cost 0.04%, by days held", {})[H] = round(f(.014, .0004, 21, H)[0], 2)
    sim = {}
    for r, c in ((.014, .0004), (.03, .0004), (.03, .0002), (.05, .0002)):
        G = []
        for _ in range(60): W = 520; x = .5 ** .5 * g.standard_normal((W, 1)) + .5 ** .5 * g.standard_normal((W, 21)); e = .1 ** .5 * g.standard_normal((W, 1)) + .9 ** .5 * g.standard_normal((W, 21)); y = r * x + (1 - r * r) ** .5 * e; q = (x * y * .012 * 5 ** .5).mean(1) - c * np.abs(np.diff(x, axis=0, prepend=0)).mean(1); G.append(10 * q.mean() / q.std() * 50.4 ** .5)
        sim[f"{r}, {100 * c:.2f}%"] = [np.mean(G), np.std(G) / 60 ** .5]
    O["simulated check, 21 futures"] = sim; save("profit_map", O)
def tree(P, Y, first=6):
    """Small boosted trees on all clues, refitted yearly on the past."""
    X = Sg.stack(P); y = Y.values; T, n, m = X.shape; o = np.full((T, n), np.nan)
    for yr in range(Y.index[0].year + first, 2026):
        i = Y.index.year == yr; tr = np.flatnonzero(Y.index < pd.Timestamp(f"{yr}-01-01"))[:-1]; A_ = X[tr].reshape(-1, m); b = y[tr].reshape(-1); k = np.isfinite(b)
        if i.any(): o[i] = HG(max_iter=60, learning_rate=.03, max_leaf_nodes=4, min_samples_leaf=400, l2_regularization=50, random_state=0).fit(A_[k], np.clip(b[k], -3, 3)).predict(X[i].reshape(-1, m)).reshape(-1, n)
    return o
def slow(o, k): return pd.DataFrame(o).rolling(k, min_periods=1).mean().values                    # each week's view stays in the book k weeks, a k-th of the money each
def book2(o, Y, V, a, b, skip=0., cost=Sg.COST):
    s = pd.DataFrame(o, Y.index, Y.columns); u = s.abs().stack().groupby(level=0).mean().expanding(26).mean().shift(1).reindex(s.index); w = (s.div(u, axis=0).clip(-2, 2) * .1 / 52 ** .5 / 21 ** .5 * .55 / V).fillna(0).values.copy().copy()
    if skip:
        h = np.zeros(w.shape[1]); lim = skip * np.abs(w).mean()
        for t in range(len(w)): ch = np.abs(w[t] - h) > lim; h = np.where(ch, w[t], h); w[t] = h
    w = pd.DataFrame(w, s.index, s.columns); to = (w - w.shift(1).fillna(0)).abs().sum(axis=1); r = (w * Y * V).sum(axis=1); return (r - cost * to)[a:b][:-1], r[a:b][:-1], 52 * float(to[a:b].mean())
def variants(P, Y): v = Sg.scores("trend votes", P, Y); a = Sg.scores("all votes", P, Y); t = tree(P, Y); return {"trend votes": (v, 0), "all votes": (a, 0), "S1 trees": (t, 0), "S2 all votes, held 4 weeks": (slow(a, 4), 0), "S2 all votes, held 13 weeks": (slow(a, 13), 0), "S3 all votes, skip small changes": (a, .75), "S2+S3 held 4 weeks, skip small": (slow(a, 4), .75), "S1+S2 trees, held 4 weeks": (slow(t, 4), 0)}
def report(R, Y, V, a, b, names):
    O = {}; B = {}
    for n in names: o, sk = R[n]; x, g, to = book2(o, Y, V, a, b, sk); y, _, _ = book2(o, Y, V, a, b, sk, Sg.COST / 2); B[n] = x; O[n] = dict(per_year=5200 * x.mean(), risk=100 * x.std() * 52 ** .5, sharpe=sh(x, 52), before_costs=5200 * g.mean(), at_half_cost=5200 * y.mean(), turnover=to, link=Sg.tlink(pd.DataFrame(o, Y.index, Y.columns), Y, a, b))
    return O, B
def choose(): P, Y, V = Sg.panel(); R = variants(P, Y); O, _ = report(R, Y, V, "2006-01-01", "2012-12-31", R); f = max([n for n in R if n[0] == "S"], key=lambda n: O[n]["sharpe"]); O["finalist"] = f; json.dump(f, open(f"{I_}/profit_finalist.json", "w")); save("profit_practice", O)
def exam(): P, Y, V = Sg.panel(); R = variants(P, Y); f = json.load(open(f"{I_}/profit_finalist.json")); O, B = report(R, Y, V, "2013-01-01", "2025-06-30", ["trend votes", "all votes", f]); O["S against all votes"] = test(scaled(B["all votes"], B[f]), 52); O["S against trend votes"] = test(scaled(B["trend votes"], B[f]), 52); O["S alone"] = test(B[f], 52); save("profit_exam", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
