"""FINAL-109 combined comparison at equal risk. usage: combine.py [draws] -> ../out/combined.json
Same engine as RESOLVE-153 (with its audit repair); accounts replaced by the new ones where an idea was measured again."""
import glob, json, os, sys
from scipy import optimize, stats
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [f"{H}/..", f"{H}/../../resolve153"]; import res; from res import np, pd; b = res.b
B_ = int(sys.argv[1]) if len(sys.argv) > 1 else 200; PF = "/mnt/project-files/final109"; NEW = f"{b.RAW}/f109"
V = {r["code"]: r for r in json.load(open(f"{H}/../../resolve153/out/verdicts.json"))["rows"]}; M = b.mint()["best"]; m = M.values; ix = M.index; yr = ix.year.values; X, SRC = {}, {}
for c, r in V.items():
    if r["inside"] and c != "TM-CARRY" or c in ("FUND-MOMENTUM", "CARRY-K1K4", "ORDERS-PATIENT"): continue
    for f, src in ((f"{NEW}/{c}.parquet", "this study"), (f"{res.SER}/{c}.parquet", "RESOLVE-153"), (f"{b.RAW}/p226/{c}.parquet", "Project 226")):
        if not os.path.exists(f): continue
        s = pd.read_parquet(f); s = s["r"] if "r" in s else s.iloc[:, 0]; d = (s - M.reindex(s.index)).dropna(); q = d.std() / M.reindex(d.index).std()
        if q < 1e-6: continue
        X[c] = (d * min(1., .2 / q)).reindex(ix); SRC[c] = src; break
fm = pd.read_csv(f"{PF}/fund_momentum.csv", index_col=0, parse_dates=True); ro = pd.read_csv(f"{PF}/resting_orders.csv", index_col=0, parse_dates=True)
X["FUND-MOMENTUM"] = (fm.mint_plus_book - fm.mint).reindex(ix); SRC["FUND-MOMENTUM"] = "share-strength thread"
pair = lambda k: (ro[k] - ro.best_mint).reindex(ix); X["CARRY-K1K4"] = pair("pair_resting_entry_fees"); X["ORDERS-PATIENT"] = (ro.best_version_assumed_fees - ro.pair_resting_assumed_fees).reindex(ix)
for c in ("CARRY-K1K4", "ORDERS-PATIENT"): SRC[c] = "resting-order thread"
C = list(X); A = pd.DataFrame(X); S = A.notna().values; Z = A.fillna(0).values; fam = np.array([V[c]["family"] for c in C]); t = yr >= 2019; i0 = np.asarray(ix >= "2020-07-01")
print(len(C), {k: sum(v == k for v in SRC.values()) for k in set(SRC.values())}, "check MINT", float((ro.best_mint - M.reindex(ro.index)).abs().max()), float((fm.mint - M.reindex(fm.index)).abs().max()))
def alpha(d, y):
    be = np.cov(d, y)[0, 1] / y.var(); e = d - be * y; n = len(e) // 91; k = e[:n * 91].reshape(n, 91).mean(1); return 36500 * e.mean(), 36500 * k.std(ddof=1) / n ** .5, e.std()
def engine(Z, S, y, first=2019, cap=.3):
    """Each January, earlier days only: per family the idea with the best shrunken gain whose own past t is above 1 and that traded on 20 days or more; half the growth-optimal size, added risk at most 30% of MINT's."""
    out = np.zeros(len(y)); P = {}
    for Y in range(first, 2026):
        past = yr < Y; L = {}
        for j in range(Z.shape[1]):
            i = past & S[:, j]
            if i.sum() < 730 or Z[i, j].std() < 1e-9 or (np.abs(Z[i, j]) > 1e-9).sum() < 20: continue
            a, se, sd = alpha(Z[i, j], y[i])
            if se <= 0 or a / se <= 1.: continue
            h = a / (1 + se * se)
            if fam[j] not in L or h > L[fam[j]][0]: L[fam[j]] = (h, j, sd)
        P[Y] = [j for _, j, _ in L.values()]
        if not L: continue
        g = 36500 * y[past].mean() / (y[past].var() * 36500); w = {j: min(3., .5 * (h / 36500) / sd ** 2 / g) for h, j, sd in L.values()}; d = sum(w[j] * Z[:, j] for j in w); i = past & (d != 0); q = d[i].std() / y[i].std() if i.sum() > 100 else 1.; now = yr == Y; out[now] = d[now] * min(1., cap / q)
    return out, P
def rep(d, i):
    e = b.evaluate(pd.Series(m + d, ix)[i]); f = m[i].std() / (m + d)[i].std(); y = lambda x: 100 * float(np.prod(1 + x) ** (365 / len(x)) - 1)
    return {q: e[q] for q in ("window", "eq_pp", "se", "lo", "hi", "p", "sharpe_mint", "sharpe_new", "worst_fall_mint", "worst_fall_new", "by_market", "kept_best_months")} | dict(return_mint=y(m[i]), return_new_equal_risk=y((m + d)[i] * f), fall_new_equal_risk=100 * b.drawdown((m + d)[i] * f), link_with_mint=float(np.corrcoef(d[i], m[i])[0, 1]) if d[i].std() > 0 else 0.)
def eg(d, y, i): x, n = y[i], (y + d)[i]; return 36500 * float((n * x.std() / n.std() - x).mean())
O = dict(series=len(C), source=SRC); d, P = engine(Z, S, m); O["fair_yearly_choice"] = rep(d, t) | dict(picks={y: [C[j] for j in J] for y, J in P.items()}); base = O["fair_yearly_choice"]["eq_pp"]
col = lambda c: Z[:, C.index(c)]; both_as = np.nan_to_num(pair("best_version_assumed_fees").values); both_en = np.nan_to_num(pair("best_version_entry_fees").values)
MIX = {"supported_only": col("ORDERS-PATIENT"), "orders_all_entry_fees": both_en, "orders_all_assumed_fees": both_as, "share_strength": col("FUND-MOMENTUM"), "both_leads_entry_fees": col("FUND-MOMENTUM") + both_en, "both_leads_assumed_fees": col("FUND-MOMENTUM") + both_as, "both_leads_plus_funding_gap_after_looking": col("FUND-MOMENTUM") + both_as + col("FG-XFUND")}
for k, x in MIX.items(): O[k] = rep(x, i0)
Z0 = Z.copy()
for j in range(Z.shape[1]): i = S[:, j]; Z0[i, j] -= Z[i, j].mean() - np.cov(Z[i, j], m[i])[0, 1] / m[i].var() * m[i].mean()
g = np.random.default_rng(1090); F = []
for _ in range(B_): q = np.concatenate([np.arange(a, a + 91) for a in g.integers(0, len(m) - 91, len(m) // 91 + 1)])[:len(m)]; y = m[q]; F.append(eg(engine(np.where(S & S[q], Z0[q], 0.), S, y)[0], y, t))
F = np.array(F); O["no_skill_copies"] = dict(draws=B_, average=float(F.mean()), sd=float(F.std()), share_as_good=float((F >= base).mean()))
# the group as a whole: what spread of true gains explains the 109 measured ones?
E = {e["code"]: e for e in (json.load(open(f)) for f in glob.glob(f"{H}/../teams/*/entries/*.json"))}; q = np.array([(e["est"], max(e["se"], .02)) for e in E.values() if isinstance(e.get("est"), (int, float)) and e.get("se")]); nll = lambda p: -stats.norm.logpdf(q[:, 0], p[0], np.hypot(np.exp(p[1]), q[:, 1])).sum(); f = optimize.minimize(nll, [-.3, -.5], method="Nelder-Mead"); mu, sd = f.x[0], np.exp(f.x[1]); w = sd ** 2 / (sd ** 2 + q[:, 1] ** 2); pm = mu + w * (q[:, 0] - mu); ps = np.sqrt(w) * q[:, 1]
O["group"] = dict(ideas=len(q), mean_true_gain=float(mu), spread_true=float(sd), measured_positive=int((q[:, 0] > 0).sum()), expected_above={str(k): float(stats.norm.sf((k - pm) / ps).sum()) for k in (0., .1, .25, .5, 1.)})
json.dump(b.clean(O), open(f"{H}/../out/combined.json", "w"), indent=1)
for k, v in O.items():
    if k != "source": print(k, {a: (round(z, 3) if isinstance(z, float) else z) for a, z in v.items() if a not in ("by_market",)} if isinstance(v, dict) else v)
