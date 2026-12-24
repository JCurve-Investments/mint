"""C1 and M2: do all the ideas together hold more than noise?"""
from mlib import *
g = np.random.default_rng(2026); M = b.mint(); C = controls(M); ix = M.index; mb = M.best.values
E = {}
for f in glob.glob("/home/user/mint/research/p226/teams/*/entries/*.json"): e = json.load(open(f)); E[e["code"]] = e
V = {r["code"]: r for r in json.load(open("/home/user/mint/research/p226/out/verdicts.json"))["rows"]}
INSIDE = {"SPLIT1", "GOLD-MA", "TM-BTC1M", "REV1-STATE", "S2-V1", "TM-CARRY", "CARRY-K8"}; D = {}; cost = {}; drop = []
for f in sorted(glob.glob("/tmp/e8/raw/p226/*.parquet")):
    c = os.path.basename(f)[:-8]; r = E[c].get("real") or {}
    if c in INSIDE or not r.get("window"): drop.append(c); continue
    s = pd.read_parquet(f).r; assert s.index.max() < b.END; s = s[r["window"][0]:r["window"][1]].dropna(); d = (s - M.best.reindex(s.index)).dropna()
    if d.std() < 1e-7 or len(d) < 365: drop.append(c); continue
    D[c] = d.reindex(ix); x2 = r.get("x2cost_pp"); cost[c] = np.nan if x2 is None else r["eq_pp"] - x2
D = pd.DataFrame(D); codes = list(D); cost = pd.Series(cost)[codes]; S = D.notna().values; Z = D.fillna(0).values; n, m = Z.shape; print(m, "ideas; dropped", drop, "; no cost figure", int(cost.isna().sum()), "negative cost", int((cost < -.01).sum()))
# all alphas at once: weighted (window-masked) regressions with block-clustered errors
bl = np.minimum(np.arange(n) // 91, n // 91 - 1); G = bl.max() + 1; X = np.c_[np.ones(n), C]
def fit(X, Z, S, resid=False):
    a, se, R = np.empty(m), np.empty(m), np.zeros_like(Z)
    pat = {}
    for j in range(m): pat.setdefault(S[:, j].tobytes(), []).append(j)
    for key, J in pat.items():
        i = np.flatnonzero(S[:, J[0]]); x = X[i]; Q = np.linalg.pinv(x.T @ x); B = Q @ (x.T @ Z[np.ix_(i, J)]); e = Z[np.ix_(i, J)] - x @ B; u = (x @ Q[0])[:, None] * e; s = np.zeros((G, len(J))); bb = bl[i]
        np.add.at(s, bb, u); k = len(np.unique(bb)); a[J] = B[0]; se[J] = np.sqrt((s ** 2).sum(0) * k / (k - 1)); R[np.ix_(i, J)] = e
        if resid: R[np.ix_(i, J)] = Z[np.ix_(i, J)] - B[0]                          # same series, alpha taken out
    return 36500 * a, 36500 * se, R
an, se, Z0 = fit(X, Z, S, True); cg = cost.fillna(0).clip(lower=0).values; ag = an + cg; tn, tg = an / se, ag / se
stat = lambda t: dict(above_1645=int((t > 1.645).sum()), above_2=int((t > 2).sum()), above_3=int((t > 3).sum()), below_m1645=int((t < -1.645).sum()), positive=int((t > 0).sum()), mean=float(t.mean()), spread=float(t.std()), largest=float(t.max()), code=codes[int(t.argmax())])
print("gross", stat(tg)); print("net", stat(tn))
def redraw(B, add=None, seed=1):
    """MINT, controls and all differences redrawn together in 91-day blocks. Each idea keeps its true window through a mask that travels with the days."""
    q = np.random.default_rng(seed); out = []; st_ = np.arange(G) * 91; Y = Z0 if add is None else Z0 + add * S
    for _ in range(B):
        i = np.concatenate([np.arange(a, a + 91) for a in q.integers(0, n - 91, G)]); i = np.r_[i, np.arange(n - len(i))][:n] if len(i) < n else i[:n]
        SS = S[i]; ok = SS.sum(0) >= 300; a, s, _ = fit(X[i], Y[i], SS); t = np.where(ok, a / np.maximum(s, 1e-9), np.nan); out.append(t)
    return np.array(out)
import time; t0 = time.time(); B = int(os.environ.get("B", 2000)); f_ = "/tmp/work/method/null.npy"
if os.path.exists(f_): N0 = np.load(f_)
else: N0 = redraw(B); np.save(f_, N0)
raw_cnt = np.nansum(N0 > 1.645, 1); bad = np.abs(N0) > 12; N0 = np.where(bad, np.nan, N0)                    # own fault, fixed after the first run: redraws that catch almost no active day give a zero error and an endless t
print("degenerate cells removed", int(bad.sum()), "of", bad.size, "p before removal", float((1 + (raw_cnt >= (tg > 1.645).sum()).sum()) / (1 + len(raw_cnt)))); print("null", N0.shape, round(time.time() - t0)); cnt = np.nansum(N0 > 1.645, 1); obs = int((tg > 1.645).sum()); p = float((1 + (cnt >= obs).sum()) / (1 + len(cnt)))
nul = dict(count_1645=[float(x) for x in np.quantile(cnt, [.05, .5, .95])], count_mean=float(cnt.mean()), mean_t=[float(np.nanmean(N0)), float(np.nanmean(N0, 1).std())], spread=[float(x) for x in np.quantile(np.nanstd(N0, 1), [.05, .5, .95])], largest=[float(x) for x in np.quantile(np.nanmax(N0, 1), [.05, .5, .95])])
print("C1: observed", obs, "null", nul, "p", p)
pv = lambda t: dict(p_count_1645=float((np.nansum(N0 > 1.645, 1) >= (t > 1.645).sum()).mean()), p_count_2=float((np.nansum(N0 > 2, 1) >= (t > 2).sum()).mean()), p_mean=float((np.nanmean(N0, 1) >= t.mean()).mean()), p_spread=float((np.nanstd(N0, 1) >= t.std()).mean()), p_largest=float((np.nanmax(N0, 1) >= t.max()).mean()), p_count_negative=float((np.nansum(N0 < -1.645, 1) >= (t < -1.645).sum()).mean()))
print("gross p", pv(tg)); print("net p", pv(tn)); R0 = np.corrcoef(np.nan_to_num(N0).T); ev = np.linalg.eigvalsh(R0); neff = float(ev.sum() ** 2 / (ev ** 2).sum()); print("independent ideas (participation ratio)", neff, "mean link", float((R0.sum() - m) / m / (m - 1)))
np.savez("/tmp/work/method/m2.npz", an=an, ag=ag, se=se, R0=R0, codes=np.array(codes), sd=np.nanstd(np.where(S, Z, np.nan), axis=0) * 365 ** .5 * 100)
# empirical Bayes on the reward-for-risk scale x = t / sqrt(years) (alpha over its own spread)
yrs = S.sum(0) / 365; sN = np.nanstd(N0, 0)
def eb(t):
    """normal mixture on yearly reward for risk: share pi of ideas ~ N(mu1, tau), rest exactly mu0=0 ; and single normal(mu, tau)."""
    x = t / yrs ** .5; s = np.maximum(sN, 1) / yrs ** .5; best = max(((st.norm.logpdf(x, mu, np.sqrt(s ** 2 + ta ** 2)).sum(), mu, ta) for mu in np.arange(-1, 1.001, .025) for ta in np.arange(0, .81, .025)))
    sp = max(((np.log((1 - pi) * st.norm.pdf(x, 0, s) + pi * st.norm.pdf(x, m1, np.sqrt(s ** 2 + .1 ** 2))).sum(), pi, m1) for pi in np.arange(0, 1.001, .025) for m1 in np.arange(.1, 1.21, .1))); w = 1 / (s ** 2 + best[2] ** 2); po = (x * best[2] ** 2 + best[1] * s ** 2) * w if best[2] > 0 else np.full(m, best[1]); return dict(mean=float(best[1]), spread=float(best[2]), share_useful=float(sp[1]) if sp[1] else 0., useful_sr=float(sp[2]), share_above_0=float(st.norm.sf(0, best[1], max(best[2], 1e-6))), share_above_03=float(st.norm.sf(.3, best[1], max(best[2], 1e-6))), best_posterior=float(po.max()), best_code=codes[int(po.argmax())])
EB = dict(gross=eb(tg), net=eb(tn)); nullfits = [eb(np.nan_to_num(t)) for t in N0[:150]]; Q = lambda k: [float(x) for x in np.quantile([q[k] for q in nullfits], [.05, .5, .95])]
EB["null_range"] = {k: Q(k) for k in ("mean", "spread", "share_useful", "share_above_03", "best_posterior")}; print("EB", json.dumps(EB, indent=0))
# control: plant a true reward for risk of .5 in a share of ideas, with the real overlap; add the observed-like estimate by shifting null draws
ctl = {}
for sh in (0, .05, .1, .2, .4):
    q = np.random.default_rng(9); c_, u_, pp = [], [], []
    for t in N0[:150]: k = q.random(m) < sh; tt = np.nan_to_num(t) + k * .5 * yrs ** .5; e_ = eb(tt); c_.append((tt > 1.645).sum()); u_.append(e_["share_useful"]); pp.append((cnt >= c_[-1]).mean() < .05)
    ctl[f"{sh:.2f}"] = dict(count=float(np.mean(c_)), share_estimated=[float(x) for x in np.quantile(u_, [.05, .5, .95])], c1_passes=float(np.mean(pp))); print("control", sh, ctl[f"{sh:.2f}"])
sub = {}
long_ = S.sum(0) >= 1825; carry = np.array([c.startswith(("CARRY", "FUND", "ORDERS", "TRENDFUND")) for c in codes])
for nm, k in (("without carry, funding and order ideas", ~carry), ("five years or more", long_), ("both", long_ & ~carry)):
    c0 = np.nansum(N0[:, k] > 1.645, 1); sub[nm] = dict(ideas=int(k.sum()), gross=int((tg[k] > 1.645).sum()), net=int((tn[k] > 1.645).sum()), null_median=float(np.median(c0)), p_gross=float((c0 >= (tg[k] > 1.645).sum()).mean()), p_net=float((c0 >= (tn[k] > 1.645).sum()).mean()), spread_gross=float(tg[k].std()), spread_null=[float(x) for x in np.quantile(np.nanstd(N0[:, k], 1), [.05, .5, .95])], p_spread=float((np.nanstd(N0[:, k], 1) >= tg[k].std()).mean())); print(nm, sub[nm])
pts = dict(median_gross=float(np.median(ag)), median_cost=float(np.median(cg)), median_net=float(np.median(an)), mean_gross=float(ag.mean()), mean_cost=float(cg.mean()), mean_net=float(an.mean()), median_error=float(np.median(se)), median_equal_risk_gain=float(np.median([V[c]["gain"] for c in codes]))); print(pts)
top = pd.DataFrame(dict(code=codes, a_gross=ag, a_net=an, se=se, t_gross=tg, t_net=tn, cost=cg, zone=[V[c]["zone"][0] for c in codes], eq=[V[c]["gain"] for c in codes])).sort_values("t_gross", ascending=False); print(top.head(20).round(2).to_string())
save("C1_collective", dict(id="C1", kind="confirmatory (used history)", ideas=m, dropped=drop, estimate=obs, null=nul, p=p, gross=stat(tg) | pv(tg), net=stat(tn) | pv(tn), independent_ideas=neff, empirical_bayes=EB, control=ctl, subsets=sub, points=pts, degenerate_cells=int(bad.sum()), p_before_removal=float((1 + (raw_cnt >= obs).sum()) / (1 + len(raw_cnt))), window=["2015-07-20", "2025-06-30"], top=top.head(20).to_dict("records")))
