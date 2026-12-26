"""Part 4. Is the record stable, and how much of it is simply Bitcoin's rise? Funding is fixed at 3% here, because real funding would not have stayed the same."""
import sys, json, numpy as np, pandas as pd
from scipy.optimize import brentq
from vec import *
from s3_errors import reserves_daily
def supwald(x, trim=.15, B=1000, L=91, seed=3):
    """Largest shift in the mean at an unknown date; chance from resampling blocks of the series with no shift."""
    x = np.asarray(x, float); T = len(x); k = np.arange(int(trim * T), int((1 - trim) * T), 5)
    def st(X): c = np.cumsum(X, -1)[..., k - 1]; t = X.sum(-1)[..., None]; return np.abs(c / k - (t - c) / (T - k)) * np.sqrt(k * (T - k)) / T
    s = st(x); g = np.random.default_rng(seed); d = x - x.mean(); X = np.stack([d[blocks(g, T, L)] for _ in range(B)]); i = s.argmax(); return dict(p=round(float((st(X).max(1) >= s.max()).mean()), 3), at=int(k[i]), before=float(x[:k[i]].mean()), after=float(x[k[i]:].mean()))
def summary(D, idx, P, fixed_size=True, **kw):
    x, W = run(D, P, idx, "fixed", **kw); days = x.index; o = {}
    for nm, w in (("2015-2025", LONG), ("2020-2025", SHORT)):
        b = e.bill_daily(D["tbill"], days, e.BASE)[w[0]:w[1]].to_numpy()[:, None]; z = x[w[0]:w[1]]; m = np.repeat((days >= w[0]) & (days <= w[1]), 4); a = W[m].mean(0)
        c = run(D, P, idx, "fixed", always=a)[0][w[0]:w[1]].to_numpy(); z = z.to_numpy()
        o[nm] = dict(growth=growth(z), fall=fall(z), sharpe=sharpe(z - b), constant_growth=growth(c), constant_fall=fall(c), size=100 * a)
    return o
one = lambda o: {k: {a: round(float(v[0]), 2) for a, v in q.items()} for k, q in o.items()}
if __name__ == "__main__":
    R = {}; g = np.random.default_rng(4); f = [supwald(g.standard_t(5, 2500), B=200, seed=i)["p"] < .05 for i in range(100)]; h = [supwald(g.standard_t(5, 2500) + .25 * (np.arange(2500) > 1300), B=200, seed=i)["p"] < .05 for i in range(60)]
    R["validation: break test false alarms at 5%, and planted break found"] = [float(np.mean(f)), float(np.mean(h))]
    s = pd.read_csv("/tmp/ext/series_daily.csv", index_col=0, parse_dates=True)[LONG[0]:]; assert s.index.max() < e.CUT; D = data(); G = grid(D); P = G.to_numpy(); idx = G.index; res = reserves_daily()
    bt = (G[idx.hour == 0].shift(-1) / G[idx.hour == 0] - 1).reindex(s.index); R["bitcoin"] = {str(y): dict(growth=round(growth(v), 1), swings=round(float(100 * v.std() * 365**.5), 1)) for y, v in bt.groupby(bt.index.year)}
    R["years"] = {str(y): dict(mint=round(float(100 * ((1 + v.best_mint).prod() - 1)), 1), rule200=round(float(100 * ((1 + v.rule200).prod() - 1)), 1), mint_swings=round(float(100 * v.best_mint.std() * 365**.5), 1)) for y, v in s.groupby(s.index.year)}
    for c in ("best_mint", "rule200"):
        x = s[c] - s.tbill; q = (x.rolling(730).mean() / x.rolling(730).std() * 365**.5).dropna(); R["rolling two-year Sharpe " + c] = dict(lowest=round(q.min(), 2), lowest_ends=str(q.idxmin().date()), middle=round(q.median(), 2), highest=round(q.max(), 2), last=round(q.iloc[-1], 2), below_1_pct_of_time=round(100 * float((q < 1).mean()), 1))
    def br(lab, x, sc): x = x.dropna(); o = supwald(x); R["break"][lab] = dict(p=o["p"], at=str(x.index[o["at"]].date()), before=round(o["before"] * sc, 2), after=round(o["after"] * sc, 2))
    R["break"] = {}; br("MINT above T-bills, points a year", s.best_mint - s.tbill, 36500); br("200-day rule minus MINT, points a year", s.rule200 - s.best_mint, 36500); br("MINT average daily move, %", s.best_mint.abs(), 100); br("Bitcoin average daily move, %", bt.abs(), 100); br("crypto reserve extra", res.crypto, 36500); br("regulated reserve extra", res.regulated, 36500)
    lr = np.r_[0, np.diff(np.log(P))]; days = idx.normalize(); inw = (idx >= LONG[0]) & (idx < e.CUT) & (idx.hour == 0)
    def shift(sc, target, base=lr):
        """Scale the swings by sc, then add a constant so that the average daily return is `target` a year."""
        def path(c): return np.exp(np.cumsum(sc * (base - base.mean()) + c))
        def avg(c): p = path(c)[idx.hour == 0]; m = inw[idx.hour == 0]; r = p[1:] / p[:-1] - 1; return r[m[:-1]].mean() * 365 - target
        return path(brentq(avg, -.01, .01))
    r0 = P[idx.hour == 0]; r0 = (r0[1:] / r0[:-1] - 1)[inw[idx.hour == 0][:-1]]; real = float(r0.mean() * 365); R["bitcoin average daily return a year, simple, %"] = round(100 * real, 1); T = {}
    cases = [("as it was", 1, real), ("average 40%", 1, .4), ("average 20%", 1, .2), ("average 10%", 1, .1), ("average 0%", 1, 0.), ("average -20%", 1, -.2), ("half the swings, same average", .5, real), ("half the swings, half the average", .5, real / 2), ("half the swings, average 20%", .5, .2), ("half the swings, average 10%", .5, .1)]
    for lab, sc, tg in cases:
        p = shift(sc, tg)[:, None]; pp = pd.Series(p[:, 0], idx)[LONG[0]:]; T[lab] = dict(bitcoin_growth=round(float(100 * ((pp.iloc[-1] / pp.iloc[0])**(365 / (len(pp) / 4)) - 1)), 1), mint=one(summary(D, idx, p)), rule200=one(summary(D, idx, p, ma200=True)))
    R["bitcoin_changed"] = T
    # order of days destroyed: no trends, no volatility clusters; and order of 20-day blocks destroyed: short trends stay
    n0 = np.flatnonzero(idx.hour == 0)[0]; nd = (len(P) - n0) // 4; day = lr[n0 + 1:n0 + 1 + 4 * ((len(P) - n0 - 1) // 4)].reshape(-1, 4); K = 200; g = np.random.default_rng(8); R["shuffled"] = {}
    act = {t: T[l]["mint"]["2015-2025"] for t, l in ((None, "as it was"), (.1, "average 10%"))}
    for lab, L, tg in (("single days shuffled, same average", 1, None), ("20-day blocks shuffled, same average", 20, None), ("single days shuffled, average 10%", 1, .1)):
        Q = np.empty((len(P), K)); base = np.diff(np.log(shift(1, tg)), prepend=np.log(shift(1, tg)[0])) if tg is not None else lr; dd = base[n0 + 1:n0 + 1 + day.size].reshape(-1, 4)
        for k in range(K):
            m = len(dd) // L; o = (g.permutation(m)[:, None] * L + np.arange(L)).ravel(); o = np.r_[o, np.arange(m * L, len(dd))]; z = base.copy(); z[n0 + 1:n0 + 1 + day.size] = dd[o].ravel(); Q[:, k] = np.exp(np.cumsum(z))
        q = summary(D, idx, Q)["2015-2025"]; ex = q["growth"] - q["constant_growth"]; a = act[tg]; R["shuffled"][lab] = dict(mint_growth_mean=round(float(q["growth"].mean()), 1), range90=np.percentile(q["growth"], [5, 95]).round(1).tolist(), over_constant_mean=round(float(ex.mean()), 2), actual_growth=a["growth"], actual_over_constant=round(a["growth"] - a["constant_growth"], 2), share_of_shuffles_with_as_much_over_constant=round(float((ex >= a["growth"] - a["constant_growth"]).mean()), 3), fall_middle=round(float(np.median(q["fall"])), 1))
    json.dump(R, open(sys.argv[1], "w"), indent=1); print(json.dumps(R))
