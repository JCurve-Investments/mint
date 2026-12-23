"""V1 (risk on target) and V2 (loss limits). usage: risk.py"""
from nv import *
b = frozen(); R = {s: forecasts(s, b) for s in COINS + ["BTC", "GOLD"]}
def v1():
    M = {s: {k: miss(R[s][0], R[s][1][k]) for k in R[s][1]} for s in R}; S0 = {s: ("2022-04" if s in COINS else "2020-01") for s in R}; O = {}
    for s in R: n = M[s]; O[s] = {k: float(v[S0[s]:].abs().mean()) for k, v in n.items()}; O[s]["months"] = len(n["today"][S0[s]:])
    dif = lambda s, k: (M[s]["today"].abs() - M[s][k].abs())[S0[s]:].dropna(); d = pd.DataFrame({s: dif(s, "HAR") for s in COINS}); x = d.mean(axis=1); t = np.mean([O[s]["today"] for s in COINS]); T = mean_test(x, 1, 3); T["mean"] /= 100; T["se"] /= 100; A = dict(V1=dict(T, today=t, har=np.mean([O[s]["HAR"] for s in COINS]), smaller_by_pct=100 * T["mean"] / t, coins_better=int((d.mean() > 0).sum()), leave_one_year_out={int(y): float(x[x.index.year != y].mean()) for y in x.index.year.unique()}), by_market=O)
    for nm, al in (("slow average of hourly moves", 1 - LAM), ("fast average of hourly moves", 1 - .5 ** .2)):
        q = {s: miss(R[s][0], level(R[s][0].v_1.ewm(alpha=al, min_periods=30).mean(), R[s][0].rv)).abs()[S0[s]:] for s in R}; A["check: " + nm] = dict(coins=float(np.mean([q[s].mean() for s in COINS])), BTC=float(q["BTC"].mean()), GOLD=float(q["GOLD"].mean()))
    def close(s, k): d, f = R[s][0], R[s][1][k]; q = d.ret ** 2; g = level(f, q); return miss(d.assign(rv=q), g).abs()[S0[s]:].mean()
    A["check: measured with daily closes"] = {k: dict(coins=float(np.mean([close(s, k) for s in COINS])), BTC=float(close("BTC", k)), GOLD=float(close("GOLD", k))) for k in ("today", "HAR")}
    late = pd.DataFrame({s: miss(R[s][0], R[s][1]["today"].shift(1)).abs() - miss(R[s][0], R[s][1]["HAR"].shift(1)).abs() for s in COINS})["2022-04":].mean(axis=1); A["one_day_late"] = float(late.mean())
    for s in ("BTC", "GOLD"):
        for k in ("HAR", "HAR+option"): q = mean_test(dif(s, k).values, 1, 3); A[f"{s} {k}"] = dict(smaller_by=q["mean"] / 100, se=q["se"] / 100, pct=q["mean"] / O[s]["today"], months=q["n"])
    A["log_error_s"] = {s: {k: float((np.log(R[s][0].rv / R[s][1][k]) / 2)[S0[s]:].std()) for k in R[s][1]} for s in R}
    k0 = {s: {k: float(np.exp((M[s][k] ** 2)[S0[s]:].mean() ** .5)) for k in M[s]} for s in ("BTC", "GOLD")}; A["typical_factor_off"] = k0; save(HERE, "v1", A)
def series(y, f):
    z = y / f ** .5; L = limits(z); s = f.values ** .5; nm = pd.DataFrame(L * s[:, None], y.index, ["v5", "e5", "v1", "e1"]); nc = pd.DataFrame(np.outer(s, [-1.645, -2.063, -2.326, -2.665]), y.index, nm.columns); return nm, nc
def score(y, l): return (fz(y, l.v5, l.e5, .05) + fz(y, l.v1, l.e1, .01)) / 2
def cover(y, l):
    n = len(y); o = {}
    for a, v, e in ((.05, "v5", "e5"), (.01, "v1", "e1")): h = (y <= l[v]).values; w = np.flatnonzero(h[:-1]); o[f"{100 - 100 * a:.0f}%"] = dict(breaches=int(h.sum()), expected=a * n, allowed90=[int(st.binom.ppf(.05, n, a)), int(st.binom.ppf(.95, n, a))], after_a_breach_pct=100 * float(h[1:][w].mean()) if len(w) else 0., loss_over_shortfall=float(y[h].mean() / l[e][h].mean()) if h.any() else np.nan, average_limit_pct=-100 * float(l[v].mean()), beyond_per_year_same_limit=36500 * float(np.maximum(0, l[v] - y).mean()))
    return o
def beyond(y, a, b):
    """Total loss beyond the 99% limit when b is scaled to a's average limit."""
    c = a.v1.mean() / b.v1.mean(); q = lambda v: np.maximum(0, v - y); return float(q(a.v1).sum()), float(q(b.v1 * c).sum()), q(a.v1) - q(b.v1 * c)
def account():
    p = books(); (db, fb), (dg, fg) = R["BTC"], R["GOLD"]; ix = pd.date_range("2020-01-01", "2025-06-29"); wb, wg = .5 * p.btc.reindex(ix).fillna(0), .5 * p.gold.reindex(ix).fillna(0)
    rg = dg.ret.copy(); rg.index = dg.index.to_series().shift(-1).values; rg = rg[rg.index.notna()]; ff = fg.copy(); ff.index = dg.index.to_series().shift(-1).values; ff = ff[ff.index.notna()]; y = wb * db.ret.reindex(ix) + wg * rg.reindex(ix).fillna(0); o = {}
    for k in fb: o[k] = (wb ** 2 * fb[k].reindex(ix) + wg ** 2 * ff[k].reindex(ix).fillna(0))
    h = (o["today"] > 1e-7) & (o["HAR"] > 1e-7) & (o["HAR+option"] > 1e-7) & y.notna(); return y[h], pd.DataFrame(o)[h]
def v2():
    A, G, P, Bd = {}, {}, {}, {}
    for s in COINS + ["BTC", "GOLD", "ACCOUNT"]:
        if s == "ACCOUNT": y, f = account()
        else: d, f = R[s]; y = d.ret; k = y.notna(); y, f = y[k], f[k]
        Z = {k: series(y, f[k]) for k in f}; ok = np.all([np.isfinite(Z[k][0]).all(axis=1) for k in Z], axis=0) & (y.index >= ("2020-01-01" if s not in COINS else "2022-01-01")); yy = y[ok]; q = {k: score(yy, Z[k][0][ok]) for k in Z}; q["today, normal curve"] = score(yy, Z["today"][1][ok]); A[s] = dict(days=int(ok.sum()), first=str(yy.index[0])[:10], score={k: float(v.mean()) for k, v in q.items()}, cover={**{k: cover(yy, Z[k][0][ok]) for k in Z}, "today, normal curve": cover(yy, Z["today"][1][ok])})
        for k in Z:
            if k == "today": continue
            a, bb, dd_ = beyond(yy, Z["today"][0][ok], Z[k][0][ok]); t = mean_test((q["today"] - q[k]).values, 1, 60); A[s][f"{k} against today"] = dict(score_gain=t["mean"] / 100, se=t["se"] / 100, beyond_limit_smaller_pct=100 * (1 - bb / a))
            if k == "HAR" and s in COINS: G[s] = q["today"] - q[k]; P[s] = (a, bb); Bd[s] = dd_
        t = mean_test((q["today, normal curve"] - q["today"]).values, 1, 60); A[s]["own shape against normal curve"] = dict(score_gain=t["mean"] / 100, se=t["se"] / 100)
    x = pd.DataFrame(G).mean(axis=1); t = mean_test(x.values, 1, 60); a, bb = np.sum(list(P.values()), 0); z = pd.DataFrame(Bd).mean(axis=1); u = mean_test(z.values, 1, 60)
    head = dict(gain=t["mean"] / 100, se=t["se"] / 100, p=t["p"], days=len(x), coins_better=int(sum(v.mean() > 0 for v in G.values())), beyond_limit_smaller_pct=100 * (1 - bb / a), beyond_se_pct=100 * u["se"] / 100 / (z.mean() / (1 - bb / a)) if a != bb else np.nan, without_year={int(y): float(x[x.index.year != y].mean()) for y in x.index.year.unique()}); save(HERE, "v2", dict(V2=head, **A))
if __name__ == "__main__": v1(); v2()
