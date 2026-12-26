"""Parts 5 and 6. What could the tests have seen, and what do the many small ideas add up to?"""
import sys, json, numpy as np, pandas as pd
from scipy.stats import norm
def fit(y, s, trunc, mus=np.linspace(-3, 3, 121), taus=np.linspace(0, 3, 61)):
    """Weights over (mean, spread) of true effects, flat prior; trunc: only positive past gains were listed."""
    v = np.sqrt(taus[None, :, None]**2 + s**2); m = mus[:, None, None]; l = norm.logpdf(y, m, v)
    if trunc: l = l - norm.logcdf(m / v)
    l = l.sum(-1); w = np.exp(l - l.max()); i = np.unravel_index(l.argmax(), l.shape); return mus, taus, w / w.sum(), (float(mus[i[0]]), float(taus[i[1]]))
def draw(y, s, trunc, rho=0., n=4000, seed=1):
    """True effects given the past, uncertainty of mean and spread included."""
    g = np.random.default_rng(seed); mus, taus, w, ml = fit(y, s, trunc); k = g.choice(w.size, n, p=w.ravel()); M, Q = mus[k // len(taus)], np.maximum(taus[k % len(taus)], 1e-3); K = len(y); th = np.empty((n, K)); S = np.outer(s, s) * (rho + (1 - rho) * np.eye(K))
    for q in np.unique(Q):
        c = Q == q; A = q * q * np.linalg.inv(q * q * np.eye(K) + S); C = q * q * np.eye(K) - A * q * q; L = np.linalg.cholesky(C + 1e-10 * np.eye(K)); m = M[c][:, None]; th[c] = m + (y - m) @ A.T + g.standard_normal((c.sum(), K)) @ L.T
    return th, ml, (float(M.mean()), float(M.std()), float(Q.mean()))
def holm(p, a=.05): o = np.argsort(p); ok = np.cumprod(p[o] <= a / np.arange(len(p), 0, -1)).astype(bool); r = np.zeros(len(p), bool); r[o] = ok; return r
def bh(p, q): o = np.argsort(p); k = np.flatnonzero(p[o] <= q * np.arange(1, len(p) + 1) / len(p)); r = np.zeros(len(p), bool); r[o[:k.max() + 1 if len(k) else 0]] = True; return r
if __name__ == "__main__":
    R = {"validation": {}, "power": {}, "many": {}}; g = np.random.default_rng(1); r = lambda v, n=2: round(float(v), n)
    # validation of the shrinkage, with and without listing only winners; true mean .1, spread .5
    e1, e2, cov, bk = [], [], [], []
    for i in range(150):
        s = g.uniform(.5, 1.5, 400); t = g.normal(.1, .5, 400); y = t + s * g.standard_normal(400); c = np.flatnonzero(y > 0)[:60]; a = draw(y[c], s[c], False, n=500, seed=i)[0].mean(1); b = draw(y[c], s[c], True, n=500, seed=i)[0].mean(1); tr = t[c].mean(); e1.append(a.mean() - tr); e2.append(b.mean() - tr); cov.append(np.quantile(b, .05) < tr < np.quantile(b, .95)); bk.append(y[c].mean() - tr)
    R["validation"]["average error of a 60-idea basket when only winners are listed: raw, shrunk without correction, shrunk with correction, share of 90% ranges that hold the truth"] = [r(np.mean(bk)), r(np.mean(e1)), r(np.mean(e2)), r(np.mean(cov))]
    fa = np.mean([[holm(p).any(), bh(p, .1).any()] for p in g.random((4000, 29))], 0); R["validation"]["false alarm anywhere, no true effects: Holm 5%, false discovery 10%"] = [r(x, 3) for x in fa]
    # power
    C = json.load(open("s3.json"))["claims"]; z = norm.ppf(.95) + norm.ppf(.8)
    for k, c in C.items():
        se = c["se"]["circular 91"]; lo, hi = c["se_range"]; R["power"][k] = dict(estimate=c["estimate"], error=se, smallest_gain_seen_80pct=r(z * se), range=[r(z * lo), r(z * hi)], chance_of_seeing={d: r(norm.sf(1.645 - d / se)) for d in (.5, 1, 2, 3, 5)})
    def yrs(se, T, d): return r((z * se * T**.5 / d)**2, 1)
    Y = {}
    for k, gains in (("200-day rule over MINT at equal risk 2015-2025", dict(past=1.74, half=.87, recent=.62)), ("crypto reserve over T-bills, since 2022", dict(past_since_2022=1.52, rebuild_expectation=1.0, half=.76)), ("crypto reserve over T-bills, all", dict(past_all=8.62, rebuild_expectation=1.0)), ("regulated reserve over T-bills, all", dict(past=1.38, rebuild_expectation=.7, half=.69)), ("regulated reserve over T-bills, since 2022", dict(past=.91, half=.46)), ("MINT over constant size 2015-2025", dict(past=7.67, half=3.8)), ("MINT over T-bills 2015-2025", dict(past=24.8, plan_on_14=10.5))):
        c = C[k]; Y[k] = {a: dict(gain=d, years=yrs(c["se"]["circular 91"], c["years"], d), range=[yrs(c["se_range"][0], c["years"], d), yrs(c["se_range"][1], c["years"], d)]) for a, d in gains.items()}
    R["power"]["years_of_new_days_until_an_80pct_chance_of_a_decision"] = Y
    # many tests
    a = pd.read_csv("/mnt/project-files/track2/track2_29_ideas.csv"); b = pd.read_csv("/mnt/project-files/track1/MINT_faulty25_results.csv", encoding="utf-8-sig")
    A = pd.DataFrame(dict(id=a.id, y=a.past_gain_points_a_year, s=a.error, y2=a.gain_at_doubled_costs, own=a.believable_gain_points_a_year)); gc = [c for c in b if c.startswith("gain")][0]; B = pd.DataFrame(dict(id=b.id, y=b[gc], s=b.error, y2=b["same at doubled costs"], own=np.nan)).dropna(subset=["y", "s"]); B = B[~B.id.isin(["DEADCLUE"])]   # listed twice with SIM1-LEARNER's numbers
    for nm, d, tr in (("29 ideas, all listed with a positive past", A, True), ("25 repaired ideas", B, False), ("25 repaired, without NEWS-SIZE (error .02)", B[B.id != "NEWS-SIZE"], False)):
        y, s = d.y.to_numpy(float), d.s.to_numpy(float); p = norm.sf(y / s); o = dict(n=len(y), raw_mean=r(y.mean()), positive=int((y > 0).sum()), holm=d.id[holm(p)].tolist(), fdr10=d.id[bh(p, .1)].tolist(), fdr20=d.id[bh(p, .2)].tolist(), smallest_p=r(p.min(), 4), single_5pct=d.id[p < .05].tolist(), share_without_effect_storey=r(min(1, (p > .5).mean() / .5)), median_chance_of_seeing_1_point_alone=r(np.median(norm.sf(1.645 - 1 / s))), same_after_holm=r(np.median(norm.sf(norm.isf(.05 / len(y)) - 1 / s))))
        for t in ((True, False) if tr else (False,)):
            th, ml, hy = draw(y, s, t); q = th.mean(0); od = np.argsort(-q); u = dict(mean_spread_most_likely=ml, mean_error_spread_averaged=[r(x) for x in hy], chance_positive_80=int(((th > 0).mean(0) >= .8).sum()), best=[[d.id.iloc[i], r(q[i]), r((th[:, i] > 0).mean())] for i in od[:6]], baskets={})
            for bn, ix in (("all", np.arange(len(y))), ("past winners", np.flatnonzero(y > 0)), ("top 10", od[:10]), ("top 5", od[:5])):
                u["baskets"][bn] = dict(n=len(ix), raw=r(y[ix].mean()), corrected=r(q[ix].mean()), extra_for_doubled_costs=r(np.nanmean(d.y2.to_numpy(float)[ix] - y[ix])), by_link={rho: [r(np.quantile(v, .05)), r(np.quantile(v, .95)), r((v > 0).mean())] for rho in (0, .1, .3) for v in [draw(y, s, t, rho)[0][:, ix].mean(1)]})
            lo = [draw(np.delete(y, i), np.delete(s, i), t, n=800)[0].mean() for i in range(len(y))]; u["all-basket when one idea is left out"] = [r(min(lo)), r(max(lo))]; o["winners-only correction" if t else "no correction"] = u
        R["many"][nm] = o
    # what each way of judging would earn if true effects are spread as estimated (cautious and generous cases), errors as in the 29 ideas
    s = A.s.to_numpy(); W = {}
    for lab, mu, tau in (("mean 0, spread .3", 0, .3), ("mean .2, spread .3", .2, .3), ("mean 0, spread .7", 0, .7)):
        q = {k: [] for k in ("Holm 5%", "false discovery 10%", "false discovery 20%", "chance above 80%", "all ideas")}
        for _ in range(4000):
            t = g.normal(mu, tau, 29); y = t + s * g.standard_normal(29); p = norm.sf(y / s); k = tau**2 / (tau**2 + s**2); post = norm.cdf((mu + k * (y - mu)) / (np.sqrt(k) * s))
            for n, c in zip(q, (holm(p), bh(p, .1), bh(p, .2), post > .8, np.ones(29, bool))): q[n].append([c.sum(), t[c].mean() if c.any() else 0, (c & (t < 0)).sum(), (t > .5).sum(), (c & (t > .5)).sum()])
        W[lab] = {n: dict(chosen=r(np.mean([x[0] for x in v])), true_gain_of_basket=r(np.mean([x[1] for x in v])), share_of_useful_ideas_found=r(np.sum([x[4] for x in v]) / np.sum([x[3] for x in v]), 3), wrong_sign_share=r(np.sum([x[2] for x in v]) / max(np.sum([x[0] for x in v]), 1))) for n, v in q.items()}
    R["many"]["ways_of_judging"] = W; json.dump(R, open(sys.argv[1], "w"), indent=1); print(json.dumps(R))
