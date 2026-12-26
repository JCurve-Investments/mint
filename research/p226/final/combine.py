"""Combined test, as registered (PREREG.md, amendment 1). usage: combine.py -> out/combined.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); from bench import *
V = {r["code"]: r for r in json.load(open(f"{H}/../out/verdicts.json"))["rows"]}; M = mint()["best"]; b = M.values; ix = M.index; yr = ix.year.values; X = {}
for c, r in V.items():
    f = f"{RAW}/p226/{c}.parquet"
    if r["inside"] or not r["traded"] or not os.path.exists(f): continue
    s = pd.read_parquet(f).r; w = r["real"].get("window"); s = s[w[0]:w[1]].dropna(); d = (s - M.reindex(s.index)).dropna(); k = .2 / r["real"]["added_risk"] if "added_risk" in r["real"] else 1.; X[c] = (d * k).reindex(ix)
X["FUNDING-PARK"] = X["FUNDING-PARK"] - .32 / 36500                  # review a: T-bill interest that MINT's own version is not credited with (+.76 to +.44)
A = pd.DataFrame(X); C = A.columns.tolist(); S = A.notna().values; Z = A.fillna(0).values; fam = np.array([V[c]["family"] for c in C]); print(len(C), "series")
def quick(d, i):
    """Equal-risk gain and error of MINT + d on the days i (block means of 91 days)."""
    x, y = b[i], b[i] + d[i]; e = (y * x.std() / y.std() - x) * 36500; n = len(e) // 91; q = e[:n * 91].reshape(n, 91).mean(1); return e.mean(), q.std(ddof=1) / n ** .5
def engine(Z, S, first=2019, one=True, cap=.3):
    """Each January: only earlier days; one entry a family with the best shrunken gain so far (pulled toward 0, spread 1 point), above 0, at least two years of history."""
    out = np.zeros(len(b)); picks = {}
    for y in range(first, 2026):
        past = yr < y; L = {}
        for j in range(Z.shape[1]):
            i = past & S[:, j]
            if i.sum() < 730 or Z[i, j].std() < 1e-9: continue
            g, se = quick(Z[:, j], i); h = g / (1 + se * se)
            if h > 0 and (fam[j] not in L or h > L[fam[j]][0]): L[fam[j]] = (h, j)
        J = [j for _, j in L.values()]; picks[y] = J
        if not J: continue
        d = Z[:, J].mean(1); i = past & S[:, J].any(1); q = d[i].std() / b[i].std(); k = min(len(J), cap / q) if q > 0 else 0; now = yr == y; out[now] = k * d[now]
    return out, picks
def report(d, i): 
    ev = evaluate(pd.Series(b + d, ix)[i]); return {k: ev[k] for k in ("window", "raw_pp", "raw_se", "eq_pp", "se", "lo", "hi", "p", "sharpe_mint", "sharpe_new", "worst_fall_mint", "worst_fall_new", "by_year", "by_market", "kept_best_months", "without_best_year_pp", "chance_of_seeing")} | dict(added_risk=float(d[i].std() / b[i].std()), return_mint=100 * float(np.prod(1 + b[i]) ** (365 / i.sum()) - 1), return_new=100 * float(np.prod(1 + (b + d)[i]) ** (365 / i.sum()) - 1))
t = yr >= 2019; d, P = engine(Z, S); O = dict(honest=report(d, t) | dict(picks={y: [C[j] for j in J] for y, J in P.items()})); base = O["honest"]["eq_pp"]; print("honest", O["honest"])
g = np.random.default_rng(226); F = []; I = np.flatnonzero(t)
for _ in range(200):
    Q = np.zeros_like(Z)
    for j in range(Z.shape[1]):
        k = np.flatnonzero(S[:, j]); n = len(k); Q[k, j] = np.roll(Z[k, j], g.integers(min(200, n // 3), max(n - 200, n // 3 + 1)))
    e, _ = engine(Q, S); x, y = b[I], (b + e)[I]; F.append(36500 * float((y * x.std() / y.std() - x).mean()))
F = np.array(F); O["placebo"] = dict(draws=200, average=float(F.mean()), sd=float(F.std()), q05=float(np.quantile(F, .05)), q95=float(np.quantile(F, .95)), share_as_good=float((F >= base).mean()), honest_minus_placebo=base - float(F.mean())); print("placebo", O["placebo"])
# amendment 2: a fairer copy. Every difference first loses its return beyond its link with MINT (so nothing in it helps), then MINT and all differences are redrawn together in 91-day blocks: same links, same risks, same engine, no intelligence
Z0 = Z.copy()
for j in range(Z.shape[1]):
    i = S[:, j]; c = 0.
    if Z[i, j].std() < 1e-9: continue
    v_ = np.cov(Z[i, j], b[i]); Z0[i, j] -= Z[i, j].mean() - v_[0, 1] / v_[1, 1] * b[i].mean()                       # no return beyond its link with MINT
F2, W, W2 = [], [], []; i0 = np.asarray(ix >= "2020-07-01"); b_real = b
def hind(Zx, Sx):
    G = [quick(Zx[:, j], Sx[:, j])[0] for j in range(Zx.shape[1])]; J = [j for j in range(Zx.shape[1]) if 0 < G[j] <= 3]; dd = Zx[:, J].sum(1); dd = dd * min(1., .3 / (dd[i0].std() / b[i0].std())); x, y = b[i0], (b + dd)[i0]; return 36500 * float((y * x.std() / y.std() - x).mean()), len(J)
real_h = hind(Z, S)
for _ in range(200):
    q = np.concatenate([np.arange(a, a + 91) for a in g.integers(0, len(b) - 91, len(b) // 91 + 1)])[:len(b)]; b = b_real[q]; Zq = np.where(S, Z0[q], 0) * 1.; Zq = np.where(S & ~S[q], 0., Zq); e, _p = engine(Zq, S); x, y = b[I], (b + e)[I]; F2.append(36500 * float((y * x.std() / y.std() - x).mean())); W.append(hind(Zq, S)[0])
b = b_real; F2 = np.array(F2); O["placebo_no_skill"] = dict(draws=200, average=float(F2.mean()), sd=float(F2.std()), q05=float(np.quantile(F2, .05)), q95=float(np.quantile(F2, .95)), share_as_good=float((F2 >= base).mean()), honest_minus_placebo=base - float(F2.mean())); print("no-skill copy", O["placebo_no_skill"])
def fixed(codes, start="2020-07-01"):
    J = [C.index(c) for c in codes if c in C]; i = np.asarray(ix >= start); one = {C[j]: quick(Z[:, j], i & S[:, j])[0] for j in J}; dd = Z[:, J].sum(1); q = dd[i].std() / b[i].std(); k = min(1., .3 / q); s = pd.DataFrame(Z[:, J], columns=[C[j] for j in J])[i].resample("ME").sum() if False else pd.DataFrame(Z[i][:, J], ix[i], [C[j] for j in J]).resample("ME").sum(); c = s.corr().fillna(0).values; l = np.linalg.eigvalsh(c); l = l[l > 0]
    return dict(entries=len(J), codes=[C[j] for j in J], sum_of_single_gains=float(sum(one.values())), joint_full_size=report(dd, i), joint_capped=report(dd * k, i), scale_used=float(k), sum_scaled=float(sum(one.values()) * k), average_link=float((c.sum() - len(c)) / max(1, len(c) * (len(c) - 1))), independent_bets=float(l.sum() ** 2 / (l ** 2).sum()), link_with_mint=float(np.corrcoef(dd[i], b[i])[0, 1]))
z = lambda n: [c for c in C if V[c]["zone"][0] in n]; pos = z("23"); bf = {}
for c in sorted(pos, key=lambda c: -V[c]["shrunk"]): bf.setdefault(V[c]["family"], c)
O["hindsight_all_positive"] = fixed(pos); O["hindsight_one_per_family"] = fixed(list(bf.values())); O["zone2_only"] = fixed(z("2")); O["all_not_rejected"] = fixed(z("2345"))
O["hindsight_luck"] = dict(what="picking the same way in hindsight among entries that have no return beyond their link with MINT", average=float(np.mean(W)), q95=float(np.quantile(W, .95)), same_rule_real=real_h[0], picked=real_h[1], share_as_good=float((np.array(W) >= real_h[0]).mean()))
json.dump(clean(O), open(f"{H}/../out/combined.json", "w"), indent=1)
for k in ("hindsight_all_positive", "hindsight_one_per_family", "zone2_only", "all_not_rejected"): o = O[k]; print(k, o["entries"], "sum", round(o["sum_of_single_gains"], 2), "joint full", round(o["joint_full_size"]["eq_pp"], 2), round(o["joint_full_size"]["se"], 2), "risk", round(o["joint_full_size"]["added_risk"], 2), "capped", round(o["joint_capped"]["eq_pp"], 2), round(o["joint_capped"]["se"], 2), "sum scaled", round(o["sum_scaled"], 2), "link", round(o["average_link"], 2), "bets", round(o["independent_bets"], 1))
print(O["hindsight_luck"])
