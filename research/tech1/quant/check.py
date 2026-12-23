"""Sanity checks before any result: accounting, causality, made-up worlds."""
from qlib import *
import warnings; warnings.filterwarnings("ignore")
R = {}; p = px6(); g = gold_px()
a = btc_books(p)[0]; b = btc_run(p, lambda q, h: ref(q, True)); e = books(p); R["btc_vs_btc_books_max_diff"] = (a - b).abs().max(); R["btc_vs_engine"] = dict(max_diff=(e - b).abs().max(), corr=float(np.corrcoef(e, b)[0, 1]), per_year_gap=float((b - e).mean() * 36500))
R["gold_vs_gold_book_max_diff"] = float((gold_book(g, np.ones(len(g)))[0] - gold_run(g, lambda c, h: ref(c, False))).abs().max())
FN = dict(q1=lambda c, b: fdr(c, b)[1], q2=jump, q3=valmom, q5=fip, q6=high52, q7=experts, ref=ref)
E_ = markets("e"); S = {"btc": (p[p.index.hour == 0], True), "gold": (g, False), "EWZ": (E_["EWZ"], False), "PL": (E_["PL=F"], False)}; bad = {}
for n, fn in FN.items():
    for s, (c, bt) in S.items():
        full = np.asarray(fn(c, bt), float)
        for cut in ("2019-03-13", "2021-12-31", "2024-08-07"): k = c[:cut]; d = np.abs(np.asarray(fn(k, bt), float) - full[:len(k)]).max(); bad[n] = max(bad.get(n, 0), float(d))
R["future_leak_max_change"] = bad; R["rules_in_universe"] = rules(E_["EWZ"]).shape[1]
# made-up worlds, 24 markets x 16 years each; first 6 years warm-up
rng = np.random.default_rng(960001); ix = pd.bdate_range("2003-01-01", "2018-12-31"); T = len(ix); ser = lambda r: pd.Series(100 * np.exp(np.cumsum(r)), ix)
def world(kind):
    e = rng.standard_t(5, T) / (5 / 3) ** .5 * .01
    if kind == "noise": return ser(e)
    if kind == "slow trend": s = np.zeros(T); u = rng.standard_normal(T); 
    if kind == "slow trend":
        for t in range(1, T): s[t] = .99 * s[t - 1] + (1 - .99 ** 2) ** .5 * u[t]
        return ser(e + .0012 * s)
    st_ = np.zeros(T, int); q = (.004, .02)
    for t in range(1, T): st_[t] = st_[t - 1] ^ (rng.random() < q[st_[t - 1]])
    return ser(np.where(st_ == 1, -.0025 + 2.0 * e, .0007 + .8 * e))
W = {}
for k in ("noise", "slow trend", "regimes"):
    L = [world(k) for _ in range(24)]; z = {n: [] for n in ("ref", "q1", "q2", "q7", "equal", "foresight", "late")}; kept = []
    for c in L:
        inf = []; sg = dict(ref=ref(c, False), q1=fdr(c, False, info=inf)[1], q2=jump(c, False), q7=experts(c, False), equal=experts(c, False, eta=0.)); kept += [d["kept"] / d["rules"] for d in inf]; r = c.pct_change().shift(-2).fillna(0).values; sg["foresight"] = (pd.Series(r).rolling(5).sum().shift(-4).fillna(0).values > 0).astype(float); sg["late"] = np.r_[0, sg["ref"][:-1]]
        for n, f in sg.items(): z[n].append(pan_run(c, f, .0005)["2009-01-01":])
    B = {n: pd.concat(v, axis=1).mean(axis=1) for n, v in z.items()}; W[k] = dict(sharpe={n: S252(b) for n, b in B.items()}, gain={n: months_boot(B["ref"], b) for n, b in B.items() if n != "ref"}, q7_over_equal=months_boot(B["equal"], B["q7"]), share_of_rules_kept=float(np.mean(kept)))
R["made_up_worlds"] = W; save("checks", R)
