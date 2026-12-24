"""M3b: does the forecast reach the account, and which past conclusions change under the corrected method?"""
from mlib import *
z = np.load("/tmp/work/method/m2.npz", allow_pickle=True); codes = list(z["codes"]); A = pd.DataFrame(dict(an=z["an"], ag=z["ag"], se=z["se"]), codes)
E = {}
for f in glob.glob("/home/user/mint/research/p226/teams/*/entries/*.json"): e = json.load(open(f)); E[e["code"]] = e
F = {}
for f in glob.glob("/home/user/mint/research/resolve153/teams/*/entries/*.json"): e = json.load(open(f)); F[e["code"]] = e
V = {r["code"]: r for r in json.load(open("/home/user/mint/research/p226/out/verdicts.json"))["rows"]}; W = {r["code"]: r for r in json.load(open("/home/user/mint/research/resolve153/out/verdicts.json"))["rows"]}
num = lambda x: float(x) if isinstance(x, (int, float)) else np.nan
A["tf"] = [st.norm.isf(np.clip(num((E[c].get("forecast") or {}).get("p")), 1e-6, 1 - 1e-6)) for c in codes]; A["tn"] = A.an / A.se; A["tg"] = A.ag / A.se; A["zone"] = [V[c]["zone"][0] for c in codes]; A["gn"] = [V[c]["gain"] for c in codes]; A["eq_se"] = [V[c]["se"] for c in codes]
A["fmt"] = [(E[c].get("lab") or {}).get("format") or "?" for c in codes]; A["h"] = [num((E[c].get("lab") or {}).get("horizon_days")) for c in codes]; O = {}
q = A.dropna(subset=["tf"]); q = q[q.tf.abs() < 4.7]
def rel(d, y): 
    x, v = d.tf.values, d[y].clip(-5, 5).values; s = np.polyfit(x, v, 1); r = st.spearmanr(x, v); g = np.random.default_rng(1); bs = [np.polyfit(x[i], v[i], 1)[0] for i in g.integers(0, len(x), (1000, len(x)))]; return dict(n=len(d), slope=float(s[0]), slope_se=float(np.std(bs)), start=float(s[1]), rank_link=float(r[0]), p=float(r[1]))
O["forecast_to_account"] = {"gross": rel(q, "tg"), "net": rel(q, "tn")} | {f: dict(gross=rel(d, "tg"), net=rel(d, "tn")) for f, d in q.groupby("fmt") if len(d) >= 12}
sg = q[q.tf > 1.645]; O["significant_forecasts"] = dict(n=len(sg), mean_t_forecast=float(sg.tf.mean()), mean_t_gross=float(sg.tg.mean()), mean_t_net=float(sg.tn.mean()), net_above_0=int((sg.tn > 0).sum()), net_above_1645=int((sg.tn > 1.645).sum()), mean_bench_gain=float(sg.gn.astype(float).mean()), mean_net_alpha=float(sg.an.mean())); print(json.dumps(b.clean(O), indent=0))
r = [];                                                      # RESOLVE-153 translated books: same clues, own book instead of an overlay
for c in W:
    o = F[c].get("own") if isinstance(F[c].get("own"), dict) else {}
    if c in A.index and num(o.get("gross_pp")) == num(o.get("gross_pp")) and num(o.get("se")) > .01: r.append(dict(code=c, old=float(A.gn[c]), new=o["eq_pp"], gross=o["gross_pp"], se=o["se"], fmt=A.fmt[c]))
r = pd.DataFrame(r); O["translated"] = {k: dict(n=len(d), old=float(d.old.mean()), new=float(d.new.mean()), gross=float(d.gross.mean()), better=float((d.new > d.old).mean()), diff_se=float((d.new - d.old).std() / len(d) ** .5)) for k, d in [("all", r)] + [(k, d) for k, d in r.groupby("fmt") if len(d) >= 5]}; print(json.dumps(O["translated"]))
# re-judging lists, by the rule in PLAN.md
bh = lambda p: (lambda o: pd.Series(np.minimum(1, np.minimum.accumulate((np.sort(p.values) * len(p) / np.arange(1, len(p) + 1))[::-1])[::-1]), o))(p.index[np.argsort(p.values)])
nb = {c: [x for x in (F.get(c, {}).get("new_evidence") or []) if isinstance(x, dict) and num(x.get("sr")) == num(x.get("sr")) and num(x.get("se")) > 0] for c in codes}
FN = A[(A.tf > 1.645) & ~(A.gn.astype(float) / A.eq_se.astype(float) > 1.645)].copy(); FN["p"] = st.norm.sf(FN.tn); FN["fdr"] = bh(FN.p); FN["p_gross"] = st.norm.sf(FN.tg); FN["fdr_gross"] = bh(FN.p_gross); yrs = {c: (pd.Timestamp(E[c]["real"]["window"][1]) - pd.Timestamp(E[c]["real"]["window"][0])).days / 365 for c in codes}
def pooled(c):
    x, s = A.tn[c] / yrs[c] ** .5, 1 / yrs[c] ** .5; L = [(x, s)] + [(num(q["sr"]), np.hypot(num(q["se"]), .15)) for q in nb[c] if q.get("net") is not False]; w = np.array([1 / s_ ** 2 for _, s_ in L]); m = float((w * [x_ for x_, _ in L]).sum() / w.sum()); return m, float(w.sum() ** -.5), len(L) - 1
def judge(d):
    d = d.copy(); P = [pooled(c) for c in d.index]; d["sr"], d["sr_se"], d["others"] = zip(*P); d["chance"] = chance(d.sr.values, d.sr_se.values); return d
FN = judge(FN); print("possible false negatives", len(FN)); print(FN.sort_values("p")[["fmt", "h", "tf", "gn", "eq_se", "an", "ag", "se", "tn", "tg", "fdr", "fdr_gross", "sr", "sr_se", "others", "chance"]].round(2).to_string())
FP = judge(A[[(V[c]["zone"][0] in "23") or (c in W and W[c]["cls"] == 2) for c in codes]]); FP["p"] = st.norm.sf(FP.tn); FP["fdr"] = bh(FP.p); print("possible false positives", len(FP)); print(FP.sort_values("p")[["gn", "eq_se", "an", "ag", "se", "tn", "fdr", "sr", "sr_se", "others", "chance"]].round(2).to_string())
full = A.assign(p=st.norm.sf(A.tn)); full["fdr_all"] = bh(full.p); print("net alpha over all 215 with FDR<.10:", full[full.fdr_all < .1][["an", "se", "tn", "fdr_all"]].round(3).to_string())
O["false_negative_list"] = {c: {k: FN.loc[c, k] for k in ("tf", "gn", "eq_se", "an", "se", "tn", "fdr", "sr", "sr_se", "others", "chance")} for c in FN.index}; O["false_positive_list"] = {c: {k: FP.loc[c, k] for k in ("gn", "eq_se", "an", "se", "tn", "fdr", "sr", "sr_se", "others", "chance")} for c in FP.index}; O["fdr_pass_all"] = {c: float(full.fdr_all[c]) for c in full.index[full.fdr_all < .1]}
O["changed"] = dict(new_passes=FN.index[FN.fdr < .1].tolist(), positives_that_fail=FP.index[FP.chance < .8].tolist(), positives_kept=FP.index[FP.chance >= .8].tolist()); print(O["changed"])
# spread of true values without the carry family; new-market evidence of RESOLVE-153
sN = 1.08; y = np.array([yrs[c] for c in codes]); k = np.array([not c.startswith(("CARRY", "FUND", "ORDERS", "TRENDFUND")) for c in codes])
def eb(t, y):
    x, s = t / y ** .5, sN / y ** .5; L = {(m, t_): st.norm.logpdf(x, m, np.hypot(s, t_)).sum() for m in np.arange(-.8, .81, .025) for t_ in np.arange(0, .8, .025)}; m, ta = max(L, key=L.get); top = max(L.values()); ok = [q for q in L if L[q] > top - 1.35]; return dict(mean=float(m), spread=float(ta), spread_90=[float(min(q[1] for q in ok)), float(max(q[1] for q in ok))], share_above_0=float(st.norm.sf(0, m, max(ta, 1e-6))), share_above_03=float(st.norm.sf(.3, m, max(ta, 1e-6))), share_above_05=float(st.norm.sf(.5, m, max(ta, 1e-6))), best_of_35=float(m + ta * 2.1))
O["spread_without_carry"] = dict(gross=eb(A.tg.values[k], y[k]), net=eb(A.tn.values[k], y[k]), all_net=eb(A.tn.values, y)); print(O["spread_without_carry"])
N = [(c, num(q["sr"]), num(q["se"]), q.get("net")) for c in F for q in (F[c].get("new_evidence") or []) if isinstance(q, dict) and num(q.get("sr")) == num(q.get("sr")) and num(q.get("se")) > .005]; T = pd.DataFrame(N, columns=["code", "sr", "se", "net"]); T["t"] = T.sr / T.se; T["net"] = T.net.astype(str); O["new_markets"] = {k_: dict(n=len(d), ideas=int(d.code.nunique()), mean_t=float(d.t.mean()), median_sr=float(d.sr.median()), above_1645=int((d.t > 1.645).sum()), below=int((d.t < -1.645).sum()), positive=float((d.sr > 0).mean())) for k_, d in T.groupby("net")}; print(O["new_markets"])
save("M3_transfer", O)
