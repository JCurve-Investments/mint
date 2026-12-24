"""Risk use of the trade-management rules: worst fall and worst 5% of months against MINT's rule at the SAME average holding. New markets (first 60 names a class) and MINT itself."""
import timing as T; from qx import *
def holding(c, f, xs, fee): x = T.run(c, f, fee, xs); v = T.ewvol(c.values); u = pd.Series(v).expanding(60).median().values; s = np.minimum(.8 * np.nan_to_num(u, nan=1.) / np.nan_to_num(v, nan=1.), 1.); return x, float(np.nanmean(np.asarray(f, float)[252:] * s[252:]))
def tail(x): m = x.groupby(x.index.to_period("M")).sum(); k = max(1, int(np.ceil(.05 * len(m)))); return -float(m.nsmallest(k).mean())
fall = lambda x: -b.drawdown(x.values)
P = panels(); O = {}; codes = ("REV1-TRAIL", "SCALE1-TIME", "SCALE1-PROOF", "BEHIND-HALF", "GOLD-CALM", "Q6-HIGH", "TM-BTCOTH"); L = []
for cl, MM in P.items():
    if cl == "ushares": continue
    for m in sorted(MM)[:60]:
        c = MM[m]; coin = cl == "coins"
        if len(c) < 1200: continue
        xs = rf(c.index).values if cl in ("shares", "index") else 0.; F = T.funcs(c, coin); s0 = c.index[252]
        for k in codes:
            A = [holding(c, f, xs, .0015 if coin else .0005) for f, _ in F[k]]; B_ = [holding(c, g, xs, .0015 if coin else .0005) for _, g in F[k]]; a, o = sum(x for x, _ in A)[s0:] / len(A), sum(x for x, _ in B_)[s0:] / len(B_); h = sum(x for _, x in A) / max(sum(x for _, x in B_), 1e-9); o = o * h
            for p, z in a.groupby((a.index.year - 1927) // 3):
                q = o[z.index]
                if len(z) > 500 and tail(q) > 1e-4 and tail(z) > 1e-4: L.append((k, cl, m, p, np.log(tail(z) / tail(q)), np.log(max(fall(z), 1e-3) / max(fall(q), 1e-3))))
R = pd.DataFrame(L, columns=["code", "cl", "m", "p", "tail", "fall"])
for k, g in R.groupby("code"):
    o = {}
    for y in ("tail", "fall"): z = g.groupby("p")[y].agg(["mean", "size"]); w = np.sqrt(z["size"]); v = float(np.average(z["mean"], weights=w)); e = float(np.sqrt((w ** 2 * (z["mean"] - v) ** 2).sum()) / w.sum()); o[y] = dict(change_pct=100 * (np.exp(v) - 1), se=100 * e, p=float(st.t.cdf(v / e, len(z) - 1)), periods=len(z)); o[y]["by_class"] = {c: 100 * float(np.exp(q[y].mean()) - 1) for c, q in g.groupby("cl")}
    n = res.old_series(k); M = b.mint(); m = M.best.reindex(n.index); h = json.load(open(f"/home/user/mint/research/p226/teams/trend/entries/{k}.json"))["real"].get("holding_against_mint") if k != "GOLD-CALM" else None
    if h: tw = b.multiply(**{dict(btc="mb", gold="mg")[a]: pd.Series(v, M.index) for a, v in h.items()})[0].reindex(n.index); o["mint"] = dict(worst_fall=100 * fall(n), twin_worst_fall=100 * fall(tw), tail=100 * tail(n), twin_tail=100 * tail(tw))
    O[k] = o; print(k, b.clean(o), flush=True)
dump("riskuse", O)
