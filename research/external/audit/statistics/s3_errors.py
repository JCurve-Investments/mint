"""Part 3. How far do the error bars move with the assumption behind them?"""
import sys, os, json, numpy as np, pandas as pd
from scipy.stats import norm
from vec import *
sys.path.insert(0, "/home/user/mw/research/external/audit/rebuild_reserves")
def reserves_daily():
    f = "/tmp/ext/statistics/reserves_daily.csv"
    if not os.path.exists(f):
        import reserves as q; D = q.load("/tmp/ext/rebuild_reserves"); c = q.crypto(D)[0]; g = q.regulated(D)[0]
        for z in (c, g): z.index = pd.DatetimeIndex(z.index).tz_localize(None).normalize()
        o = pd.DataFrame({"crypto": c.ret - c.bill, "regulated": (g.ret - g.bill)}); d = pd.date_range(o.index.min(), o.index.max()); o = o.reindex(d)
        o.loc[g.index[0]:, "regulated"] = o.loc[g.index[0]:, "regulated"].fillna(0); o.to_csv(f)
    o = pd.read_csv(f, index_col=0, parse_dates=True); assert o.index.max() < e.CUT; return o
def hac(x, L): x = x - x.mean(); T = len(x); return np.sqrt((x @ x + 2 * sum((1 - k / (L + 1)) * (x[k:] @ x[:-k]) for k in range(1, L + 1))) / T / T)
def moments(N, a, b, eq):
    """Yearly mean of a-b in points; eq: a first brought to the swings of b, redone in every resample."""
    n = N.sum(1); ma, mb = N @ a / n, N @ b / n
    if eq: ma = ma * np.sqrt((N @ b**2 / n - mb**2) / (N @ a**2 / n - ma**2))
    return 36500 * (ma - mb)
def analyse(a, b, days, eq=False, B=2000, seed=5):
    a, b = np.asarray(a, float), np.asarray(b, float); T = len(a); g = np.random.default_rng(seed); th = moments(np.ones((1, T)), a, b, eq)[0]; k = a.std() and (b.std() / a.std() if eq else 1); x = 36500 * (k * a - b); o = dict(estimate=round(float(th), 2), years=round(T / 365, 1), se={}, p={})
    def put(lab, se, p=None): o["se"][lab] = round(float(se), 2); o["p"][lab] = round(float(norm.sf(th / se) if p is None else p), 4)
    for kind in ("circular", "stat"):
        for L in (7, 14, 30, 91, 182, 365):
            N = np.stack([np.bincount(blocks(g, T, L, kind), minlength=T) for _ in range(B)]).astype(float); put(f"{kind} {L}", moments(N, a, b, eq).std())
    for L in (7, 30, 91, 182): put(f"HAC {L}", hac(x, L))
    L = 91; nb = T // L; cs = np.r_[0, np.cumsum(np.r_[x, x[:L]])]; m = (cs[L:L + T] - cs[:T]) / L; y = m[g.integers(0, T, (6000, nb))]; se0 = x[T - nb * L:].reshape(nb, L).mean(1).std(ddof=1) / nb**.5; t = (y.mean(1) - x.mean()) / (y.std(1, ddof=1) / nb**.5); o["studentised_91"] = dict(se=round(float(se0), 2), p=round(float((t >= th / se0).mean()), 4), low90=round(float(th - np.quantile(t, .95) * se0), 2), high90=round(float(th - np.quantile(t, .05) * se0), 2))
    yr = np.asarray(pd.DatetimeIndex(days).year); u = [y for y in np.unique(yr) if (yr == y).sum() > 100]; J = np.array([moments((yr != y).astype(float)[None], a, b, eq)[0] for y in u]); n = len(u); put("by-year jackknife", np.sqrt((n - 1) / n * ((J - J.mean())**2).sum())); o["leave_one_year_out"] = [round(float(J.min()), 2), int(u[J.argmin()]), round(float(J.max()), 2)]
    v = list(o["se"].values()); o["se_range"] = [min(v), max(v)]; q = list(o["p"].values()) + [o["studentised_91"]["p"]]; o["p_range"] = [min(q), max(q)]; return o
def claims():
    D = data(); G = grid(D); P = G.to_numpy()[:, None]; s = pd.read_csv("/tmp/ext/series_daily.csv", index_col=0, parse_dates=True); assert s.index.max() < e.CUT; _, W = run(D, P, G.index); W = pd.Series(W[:, 0], np.repeat(s.index, 4)); out = {}
    for nm, w in (("2015-2025", LONG), ("2020-2025", SHORT)):
        z = s[w[0]:w[1]]; c = run(D, P, G.index, always=float(W[w[0]:w[1]].mean()))[0][0][w[0]:w[1]]; o = z.index
        out[f"MINT over T-bills {nm}"] = (z.best_mint, z.tbill, o, False); out[f"MINT over constant size {nm}"] = (z.best_mint, c, o, False)
        out[f"200-day rule over MINT at equal risk {nm}"] = (z.rule200 - z.tbill, z.best_mint - z.tbill, o, True)
    r = reserves_daily()
    for c in ("crypto", "regulated"):
        x = r[c].dropna(); out[f"{c} reserve over T-bills, all"] = (x, 0 * x, x.index, False); y = x["2022":]; out[f"{c} reserve over T-bills, since 2022"] = (y, 0 * y, y.index, False)
    return out
if __name__ == "__main__":
    R = {}; g = np.random.default_rng(2); C = {}; tab = {k: [] for k in ("circular 7", "circular 30", "circular 91", "circular 365", "HAC 30", "HAC 91", "studentised_91")}   # known answer: AR(1) .9 with zero mean, 10 years
    for i in range(120):
        z = g.standard_normal(3650); 
        for k in range(1, 3650): z[k] += .9 * z[k - 1]
        q = analyse(z, 0 * z, pd.date_range("2015-07-01", periods=3650), B=200, seed=i)
        for k in tab: tab[k].append((q["studentised_91"]["p"] if k == "studentised_91" else q["p"][k]) < .05)
    R["validation: false alarms at 5% on a series with strong links (AR .9), no true gain"] = {k: round(float(np.mean(v)), 3) for k, v in tab.items()}
    R["claims"] = {k: analyse(*v) for k, v in claims().items()}
    json.dump(R, open(sys.argv[1], "w"), indent=1); print(R["validation: false alarms at 5% on a series with strong links (AR .9), no true gain"])
    for k, v in R["claims"].items(): print(k, v["estimate"], v["se_range"], v["p_range"], v["studentised_91"], v["leave_one_year_out"], v["se"])
