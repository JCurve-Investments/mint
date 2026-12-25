"""Combined test as registered (PREREG.md, 'Combination'). usage: combine.py [draws] -> out/combined.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{H}/.."); import res; from res import np, pd; b = res.b
B_ = int(sys.argv[1]) if len(sys.argv) > 1 else 200
V = {r["code"]: r for r in json.load(open(f"{H}/../out/verdicts.json"))["rows"]}; M = b.mint()["best"]; m = M.values; ix = M.index; yr = ix.year.values; X = {}; SRC = {}
for c, r in V.items():
    if r["inside"] and c != "TM-CARRY": continue                                  # parts MINT already has; TM-CARRY's file is an extra book
    f = f"{res.SER}/{c}.parquet"; s = pd.read_parquet(f).r if os.path.exists(f) else None; src = "this study"
    if s is None or (s - M.reindex(s.index)).abs().max() < 1e-9: s = res.old_series(c); src = "Project 226"
    if s is None: continue
    d = (s - M.reindex(s.index)).dropna(); q = d.std() / M.reindex(d.index).std()
    if q < 1e-6: continue
    X[c] = (d * min(1., .2 / q)).reindex(ix); SRC[c] = src
X["CARRY-K1K4"] = X["CARRY-K1K4"] * .17 / .30                                     # audit: gain against MINT as recorded
C = list(X); A = pd.DataFrame(X); S = A.notna().values; Z = A.fillna(0).values; fam = np.array([V[c]["family"] for c in C]); print(len(C), "series,", sum(v == "this study" for v in SRC.values()), "from this study")
def alpha(d, y):
    """Yearly gain of d beyond its link with MINT (points), its error (91-day blocks), spread beyond the link."""
    vx = y.var(); be = np.cov(d, y)[0, 1] / vx; e = d - be * y; n = len(e) // 91; k = e[:n * 91].reshape(n, 91).mean(1); return 36500 * e.mean(), 36500 * k.std(ddof=1) / n ** .5, e.std()
def engine(Z, S, y, first=2019, cap=.3, prior=1., tmin=1., mindays=20):
    """Each January, earlier days only: per family the idea with the best shrunken gain whose own past t is above tmin; weights = half the growth-optimal size of the shrunken gains; added risk at most cap of MINT's."""
    out = np.zeros(len(y)); P = {}
    for Y in range(first, 2026):
        past = yr < Y; L = {}
        for j in range(Z.shape[1]):
            i = past & S[:, j]
            if i.sum() < 730 or Z[i, j].std() < 1e-9: continue
            if mindays and (np.abs(Z[i, j]) > 1e-9).sum() < mindays: continue                          # audit: an idea that traded on one day looked riskless
            a, se, sd = alpha(Z[i, j], y[i])
            if se <= 0 or a / se <= tmin: continue
            h = a / (1 + se * se / prior ** 2)
            if fam[j] not in L or h > L[fam[j]][0]: L[fam[j]] = (h, j, sd)
        P[Y] = [j for _, j, _ in L.values()]
        if not L: continue
        g = 36500 * y[past].mean() / (y[past].var() * 36500)                                       # MINT's own gain per unit of variance: the size scale used below
        w = {j: min(3., .5 * (h / 36500) / (sd ** 2) / g) for h, j, sd in L.values()}; d = sum(w[j] * Z[:, j] for j in w); i = past & (d != 0); q = d[i].std() / y[i].std() if i.sum() > 100 else 1.; now = yr == Y; out[now] = d[now] * min(1., cap / q)
    return out, P
def rep(d, i, full=True):
    e = b.evaluate(pd.Series(m + d, ix)[i]); k = {q: e[q] for q in ("window", "raw_pp", "raw_se", "eq_pp", "se", "lo", "hi", "p", "sharpe_mint", "sharpe_new", "worst_fall_mint", "worst_fall_new", "by_year", "by_market", "kept_best_months", "without_best_year_pp", "chance_of_seeing")}; f = m[i].std() / (m + d)[i].std(); y = lambda x: 100 * float(np.prod(1 + x) ** (365 / len(x)) - 1); return k | dict(added_risk=float(d[i].std() / m[i].std()), return_mint=y(m[i]), return_new_equal_risk=y((m + d)[i] * f), fall_new_equal_risk=100 * b.drawdown((m + d)[i] * f))
O = dict(series=len(C), source=SRC); t = yr >= 2019; O["as_first_written"] = {k: v for k, v in rep(engine(Z, S, m, mindays=0)[0], t).items() if k in ("eq_pp", "se", "lo", "hi", "added_risk")}; d, P = engine(Z, S, m); O["honest"] = rep(d, t) | dict(picks={y: [C[j] for j in J] for y, J in P.items()}); base = O["honest"]["eq_pp"]; print("honest", {k: v for k, v in O["honest"].items() if k not in ("by_market", "chance_of_seeing")})
hind = [c for c in C if V[c]["cls"] in (1, 2)]; pos = [c for c in C if V[c]["cls"] in (1, 2, 5) and not V[c]["inside"] and V[c]["gain"] and V[c]["gain"] > 0 and V[c]["cost_ok"]]
i0 = np.asarray(ix >= "2020-07-01")
def mix(Z, codes_idx, y):
    dd = Z[:, codes_idx].sum(1); q = dd[i0].std() / y[i0].std(); return dd * min(1., .3 / q) if q > 0 else dd
def eg(d, y, i): x, n = y[i], (y + d)[i]; return 36500 * float((n * x.std() / n.std() - x).mean())
for nm, L in (("class_2_together", hind), ("all_positive_open", pos)):
    J = [C.index(c) for c in L]; dd = mix(Z, J, m); q = pd.DataFrame(Z[i0][:, J], columns=L).corr().fillna(0).values if len(J) > 1 else np.eye(1); l = np.linalg.eigvalsh(q); O[nm] = rep(dd, i0) | dict(codes=L, average_link=float((q.sum() - len(q)) / max(1, len(q) * (len(q) - 1))), independent_bets=float(l.sum() ** 2 / (l ** 2).sum()), sum_of_single=float(sum(alpha(Z[i0, j], m[i0])[0] for j in J)), link_with_mint=float(np.corrcoef(dd[i0], m[i0])[0, 1])); print(nm, len(J), {k: v for k, v in O[nm].items() if k in ("eq_pp", "se", "lo", "hi", "sum_of_single", "average_link", "independent_bets", "worst_fall_new", "worst_fall_mint", "codes")})
Z0 = Z.copy()
for j in range(Z.shape[1]):
    i = S[:, j]; be = np.cov(Z[i, j], m[i])[0, 1] / m[i].var(); Z0[i, j] -= Z[i, j].mean() - be * m[i].mean()
g = np.random.default_rng(1530); F, W, N = [], [], []
def pickpos(Zq, Sq, y):
    J = [j for j in range(Zq.shape[1]) if alpha(Zq[Sq[:, j], j], y[Sq[:, j]])[0] > 0 and Zq[:, j].std() > 1e-9]; return J
real_same = pickpos(Z, S, m); O["hindsight_same_rule"] = dict(rule="every idea with a positive past gain, together", picked=len(real_same), gain=eg(mix(Z, real_same, m), m, i0))
for _ in range(B_):
    q = np.concatenate([np.arange(a, a + 91) for a in g.integers(0, len(m) - 91, len(m) // 91 + 1)])[:len(m)]; y = m[q]; Zq = np.where(S & S[q], Z0[q], 0.); e, _p = engine(Zq, S, y); F.append(eg(e, y, t)); J = pickpos(Zq, S, y); W.append(eg(mix(Zq, J, y), y, i0)); N.append(len(J))
F, W = np.array(F), np.array(W); O["no_skill_engine"] = dict(draws=B_, average=float(F.mean()), sd=float(F.std()), share_as_good=float((F >= base).mean())); O["hindsight_same_rule"] |= dict(no_skill_average=float(W.mean()), no_skill_q95=float(np.quantile(W, .95)), share_as_good=float((W >= O["hindsight_same_rule"]["gain"]).mean()), no_skill_picked=float(np.mean(N))); print(O["no_skill_engine"], O["hindsight_same_rule"])
R = {}                                                                             # what each idea changes beside MINT on common days (Jul 2020 on), and in the engine
for j, c in enumerate(C):
    i = i0 & S[:, j]
    if i.sum() > 365: a = alpha(Z[i, j], m[i]); R[c] = dict(gain=a[0], se=a[1], link_with_mint=float(np.corrcoef(Z[i, j], m[i])[0, 1]), picked=[y for y, J in P.items() if j in J])
O["marginal"] = R; json.dump(b.clean(O), open(f"{H}/../out/combined.json", "w"), indent=1)
