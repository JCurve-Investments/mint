"""TRACK-2 parts B and C: one posterior for each of the 29, and the combined small-parts book (PREREG.md). usage: together.py -> out/ideas.json, out/together.json, /tmp/t2/parts.parquet"""
import json, os, sys, warnings; warnings.filterwarnings("ignore")
from multiprocessing import Pool
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("E8_RAW", "/tmp/e8/raw"); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{H}/../p226")
from bench import *
N29 = "BE-STOP EXITS TM-LEARN TM-BTCFAC V2-V4V5 HYBD-CRASH ANT-GAP BRK-MONTH BRK-1700 MARKETS1-TIDE BREADTH1 SCALE2 SCALE3 SPIKE-CUT MI1-D1 MI1-D2 HAKI-DIR PLANNER-GOLD TRENDFUND-BTC BTC-DIPS INDEX-DIPS COIN-MOMENTUM WARNING-CUT V2-MONTHEND V2-PREFED CAUSES-COINS NEWS-BURST BIGWIN-BTC Q8-CARRY".split()
V = {r["code"]: r for r in json.load(open(f"{H}/../p226/out/verdicts.json"))["rows"]}; M = mint()["best"]; b_ = M.values; ix = M.index; yr = ix.year.values; X = {}
for c, r in V.items():
    f = f"{RAW}/p226/{c}.parquet"
    if r["inside"] or not r["traded"] or not os.path.exists(f): continue
    s = pd.read_parquet(f).r; w = r["real"].get("window"); d = (s[w[0]:w[1]].dropna() - M.reindex(s.index)).dropna(); d = d - (.32 / 36500 if c == "FUNDING-PARK" else 0); q = d.reindex(ix)
    if q.notna().sum() > 365 and q.std() > 1e-9: X[c] = q / q.std() / 365 ** .5 * .01                 # every part at 1% a year of its own risk
A = pd.DataFrame(X); C = list(A); S = A.notna().values; Z = A.fillna(0).values; J29 = [C.index(c) for c in N29]
def rate(Z, S, b, past=None, L=91):
    """Yearly reward for risk of each part above its link with MINT, and its error (blocks of 91 days, never below 1/root(years))."""
    i = np.ones(len(b), bool) if past is None else past; Z, S, b = Z[i], S[i], b[i]; n = S.sum(0); ok = n >= 730; n1 = np.maximum(n, 1); mb = (S * b[:, None]).sum(0) / n1; mz = Z.sum(0) / n1; bc = (b[:, None] - mb) * S; zc = (Z - mz) * S; be = (bc * zc).sum(0) / np.maximum((bc ** 2).sum(0), 1e-18); al = mz - be * mb; e = (Z - al - be * b[:, None]) * S; sd = np.sqrt((e ** 2).sum(0) / n1); ok &= sd > 1e-9; sd = np.maximum(sd, 1e-12); k = len(b) // L; g = e[:k * L].reshape(k, L, -1).sum(1); se = np.sqrt((g ** 2).sum(0)) / n1
    return al / sd * 365 ** .5, np.maximum(se / sd * 365 ** .5, np.sqrt(365 / n1)), sd, ok
MU, TA = np.meshgrid(np.arange(-1, .31, .05), np.arange(.05, 1.01, .05), indexing="ij")
def prior(a, s): v = TA[..., None] ** 2 + s ** 2; l = (-.5 * np.log(v) - .5 * (a - MU[..., None]) ** 2 / v).sum(-1); i = np.unravel_index(l.argmax(), l.shape); return MU[i], TA[i]
def post(a, s, m, t): w = t * t / (t * t + s * s); return m + w * (a - m), np.sqrt(w) * s
def engine(Z, S, b, first=2019, cap=.3):
    out = np.zeros(len(b)); info = {}
    for y in range(first, 2026):
        p = yr < y; a, s, sd, ok = rate(Z, S, b, p); m, t = prior(a[ok], s[ok]); q = np.where(ok, np.maximum(post(a, s, m, t)[0], 0), 0); w = q / sd / 365 ** .5; now = yr == y; info[y] = dict(prior=[m, t], used=int((q > 0).sum()), risk=0.)
        if q.sum() == 0: continue
        d = Z @ w; r = (q ** 2).sum() ** .5 / 365 ** .5; srm = b[p].mean() / b[p].std() * 365 ** .5; want = min(cap, (q ** 2).sum() ** .5 / srm); k = want * b[p].std() / r; info[y]["risk"] = float(want)
        if want > 0:                                                    # amendment 1: the mix as chosen this January, held to its planned risk by its own last 180 days, two days old
            v = pd.Series(d * k).rolling(180, min_periods=60).std().shift(2).values; vb = pd.Series(b).rolling(365, min_periods=60).std().shift(2).values; out[now] = (np.minimum(1., want * vb / np.maximum(v, 1e-12)) * d * k)[now]
    return out, info
def pts(b, d, i): x, y = b[i], (b + d)[i]; return 36500 * float((y * x.std() / y.std() - x).mean())
t = yr >= 2019; j20 = np.asarray(ix >= "2020-07-01")
Z0 = Z.copy()
for j in range(Z.shape[1]): i = S[:, j]; v = np.cov(Z[i, j], b_[i]); Z0[i, j] -= Z[i, j].mean() - v[0, 1] / v[1, 1] * b_[i].mean()
def pick29(Z, S, b):
    """The 29 of a copy, chosen as Project 226 chose them: whole history, gain between 0 and 3 points at 20% of MINT's risk, the best 29 of them."""
    g = []
    for j in range(Z.shape[1]): i = S[:, j]; g.append(pts(b, Z[:, j] * (.2 * b[i].std() / Z[i, j].std()), i))
    g = np.array(g); o = np.argsort(-np.where((g > 0) & (g <= 3), g, -99)); return o[:29]
def eq(Z, S, b, J, i, cap=.3): d = (Z[:, J] / np.array([Z[S[:, j], j].std() for j in J])).sum(1); return d * cap * b[i].std() / d[i].std()
def copy(seed):
    g = np.random.default_rng(seed); q = np.concatenate([np.arange(a, a + 91) for a in g.integers(0, len(b_) - 91, len(b_) // 91 + 1)])[:len(b_)]; b = b_[q]; Zq = np.where(S & S[q], Z0[q], 0.); J = pick29(Zq, S, b); return pts(b, engine(Zq, S, b)[0], t), pts(b, engine(Zq[:, J], S[:, J], b)[0], t), pts(b, eq(Zq, S, b, J, j20), j20)
def rec(d, i): e = evaluate(pd.Series(b_ + d, ix)[i]); E = np.cumprod(1 + e_(d, i)); return {k: e[k] for k in ("window", "eq_pp", "se", "p", "lo", "hi", "sharpe_mint", "sharpe_new", "worst_fall_mint", "worst_fall_new", "by_year", "by_market")} | dict(added_risk=float(d[i].std() / b_[i].std()), return_mint=ann(b_[i]), return_new=ann(e_(d, i)), fall_new_at_mint_risk=100 * drawdown(e_(d, i)), longest_wait_mint_days=wait(b_[i]), longest_wait_new_days=wait(e_(d, i)))
def e_(d, i): x, y = b_[i], (b_ + d)[i]; return y * x.std() / y.std()
ann = lambda x: 100 * float(np.prod(1 + x) ** (365 / len(x)) - 1)
def wait(x):
    E = np.cumprod(1 + x); u = E < np.maximum.accumulate(E); m = c = 0
    for v in u: c = c + 1 if v else 0; m = max(m, c)
    return int(m)
# evidence elsewhere as (estimate/error, years behind it, words): put on the reward-for-risk scale as t / root(years), with .25 added error because it is another market
ELSE = {"BE-STOP": [(-.413 / .223, 24, "315 other market pieces")], "EXITS": [(-1.715 / .636, 24, "315 other market pieces")], "MARKETS1-TIDE": [(-.158 / .209, 24, "315 other market pieces")], "SCALE2": [(-.463 / .439, 24, "315 other market pieces")], "SCALE3": [(-.250 / .177, 24, "315 other market pieces")], "SPIKE-CUT": [(.013 / .018, 24, "160 markets")], "WARNING-CUT": [(.001 / .016, 24, "160 markets")], "BRK-1700": [(-.356 / 2.612, 6, "10 coins")], "HYBD-CRASH": [(.017 / .0455, 4.5, "136 coins")], "BIGWIN-BTC": [(.0014 / .049, 5.5, "other coins")], "HAKI-DIR": [(-.0058 / .0025, 4.4, "Ethereum")], "BRK-MONTH": [(.0101 / .0147, 24, "21 futures"), (-.004 / .022, 20, "261 shares since 2005")]}
PA = {k: json.load(open(f"{H}/out/{k}.json")) for k in ("a1", "a2", "a3", "a4", "a5")}
k = PA["a1"]["primary"]["kept_pct_a_cycle"]; ELSE["MI1-D2"] = [(k["mean"] / k["se"], 17, "FRESH: 17 option indexes, months kept")]; ELSE["MI1-D1"] = [(-.5 / .4, 17, "16 option indexes, always selling")]
k = PA["a2"]["primary"]; ELSE["V2-MONTHEND"] = [(k["mean"] / k["se"], 25.4, "FRESH: 10 foreign indexes 1977 to 2002"), (-.0527 / .1082, 32.5, "US medium bonds 1970 to 2002")]
k = PA["a3"]["fed_nights"]; ELSE["V2-PREFED"] = [((k["bp"] - 2 - 6) / k["se"], 6, "FRESH: 48 meetings 1994 to 1999, after costs and interest")]
k = PA["a4"]["primary"]; ELSE["Q8-CARRY"] = [(k["sharpe"] / k["se"], 1 / k["se"] ** 2, "FRESH: 16 currencies 1973 to 1985")]
k = PA["a5"]; q1, q2 = k["primary"]["cut_against_same_size_pct_a_year_at_10_risk"], k["coins"]["cut_against_same_size_pct_a_year_at_10_risk"]; ELSE["TRENDFUND-BTC"] = [(q1["mean"] / q1["se"], 24, "FRESH: 20 futures"), (q2["mean"] / q2["se"], 7, "FRESH: 56 coins")]
if __name__ == "__main__":
    a, s, sd, ok = rate(Z, S, b_); m0, t0 = prior(a[ok], s[ok]); print("prior over", ok.sum(), "parts", m0, t0, "| without the 29", prior(a[[j for j in range(len(C)) if ok[j] and j not in J29]], s[[j for j in range(len(C)) if ok[j] and j not in J29]])); I = {}
    for c, j in zip(N29, J29):
        m, e = post(a[j], s[j], m0, t0) if s[j] > 0 else (m0, t0); own = (m, e); w, mm = 1 / e ** 2, m / e ** 2
        for tt, y, _ in ELSE.get(c, []): v = 1 / y + .25 ** 2; w += 1 / v; mm += tt / y ** .5 / v
        M_, E_ = mm / w, w ** -.5; I[c] = dict(own=float(a[j]), own_se=float(s[j]), after_own=own, chance_own=float(st.norm.cdf(own[0] / own[1])), elsewhere=[dict(sr=tt / y ** .5, se=(1 / y) ** .5, what=n) for tt, y, n in ELSE.get(c, [])], post=float(M_), post_se=float(E_), chance=float(st.norm.cdf(M_ / E_)), link_with_mint=float(np.corrcoef(Z[S[:, j], j], b_[S[:, j]])[0, 1]), points_at_20_risk_post=float(100 * .2 * 365 ** .5 * b_.std() * M_))
    rr = rets().reindex(ix).fillna(0); HO = np.c_[np.ones(len(ix)), b_, rr.btc.values, rr.gold.shift(1).fillna(0).values]
    for c, j in zip(N29, J29):
        i = S[:, j]; Q = HO[i]; z = Z[i, j]; B = np.linalg.lstsq(Q, z, rcond=None)[0]; e = z - Q @ B; k = len(e) // 91; al = e[:k * 91].reshape(k, 91).sum(1); I[c]["above_holding"] = float(B[0] / e.std() * 365 ** .5); I[c]["above_holding_se"] = float(max((al ** 2).sum() ** .5 / len(e) / e.std() * 365 ** .5, (365 / len(e)) ** .5))
    print(pd.DataFrame({c: {k: v for k, v in i.items() if isinstance(v, float)} for c, i in I.items()}).T.sort_values("chance", ascending=False).round(2).to_string())
    O = dict(prior=[m0, t0], parts=len(C)); d, inf = engine(Z, S, b_); O["C1_honest"] = rec(d, t) | dict(info=inf); d2, i2 = engine(Z[:, J29], S[:, J29], b_); O["C2_only_29"] = rec(d2, t) | dict(info=i2); d3 = eq(Z, S, b_, J29, j20); O["C3_equal_29"] = rec(d3, j20); R29 = pick29(Z, S, b_); O["same_picking_rule_real"] = dict(codes=[C[j] for j in R29], of_the_29=len(set(R29) & set(J29)), C2=pts(b_, engine(Z[:, R29], S[:, R29], b_)[0], t), C3=pts(b_, eq(Z, S, b_, R29, j20), j20))
    with Pool(4) as p: K = np.array(p.map(copy, range(500), chunksize=10))
    O["skill_free"] = {n: dict(average=float(K[:, i].mean()), sd=float(K[:, i].std()), q95=float(np.quantile(K[:, i], .95)), share_as_good=float((K[:, i] >= v).mean())) for i, (n, v) in enumerate((("C1", O["C1_honest"]["eq_pp"]), ("C2", O["same_picking_rule_real"]["C2"]), ("C3", O["same_picking_rule_real"]["C3"])))}
    Mo = A[N29].resample("ME").sum(min_count=15); c_ = Mo.corr(min_periods=24); cc = c_.fillna(0).values.copy(); np.fill_diagonal(cc, 1); l = np.linalg.eigvalsh(cc); l = l[l > 0]; off = cc[np.triu_indices(29, 1)]; up = [(float(c_.iloc[i, j]), N29[i], N29[j]) for i in range(29) for j in range(i) if abs(c_.iloc[i, j]) > .4]; O["overlap"] = dict(average_link=float(off.mean()), independent_bets=float(l.sum() ** 2 / (l ** 2).sum()), pairs_above_04=sorted(up, reverse=True))
    # C4: expected effect from the posteriors, real monthly links, total added risk 30% of MINT
    P_ = np.array([I[c]["post"] for c in N29]); E = np.array([I[c]["post_se"] for c in N29]); lm = np.array([I[c]["link_with_mint"] for c in N29]); srm = b_.mean() / b_.std() * 365 ** .5; vol_ = 100 * b_.std() * 365 ** .5; g = np.random.default_rng(4); dr = P_ + E * g.standard_normal((20000, 29)); O["C4"] = {}
    for n, mask, srM in (("all 29 at equal risk", np.ones(29, bool), srm), ("only posterior above 0, weighted by it", P_ > 0, srm), ("only chance 80% or more", np.array([I[c]["chance"] >= .8 for c in N29]), srm)):
        if not mask.any(): O["C4"][n] = "none"; continue
        w = np.where(mask, 1. if "equal" in n else np.maximum(P_, 0), 0); w = w / np.sqrt(w @ cc @ w); SR = dr @ w; lk_ = float(np.clip(w @ lm, -.6, .6)); f = lambda k: vol_ * ((srM + k * SR + k * lk_ * srM) / np.sqrt(1 + k * k + 2 * k * lk_) - srM); G = f(.3); O["C4"][n] = dict(ideas=int(mask.sum()), names=[c for c, u in zip(N29, mask) if u] if mask.sum() < 29 else None, expected_points=float(G.mean()), lo=float(np.quantile(G, .05)), hi=float(np.quantile(G, .95)), chance_positive=float((G > 0).mean()), reward_for_risk_of_the_mix=float(SR.mean()), link_with_mint=lk_)
    json.dump(clean(I), open(f"{H}/out/ideas.json", "w"), indent=1); json.dump(clean(O), open(f"{H}/out/together.json", "w"), indent=1); A[N29].to_parquet("/tmp/t2/parts.parquet"); print(json.dumps(clean(O), indent=0)[:9000])
