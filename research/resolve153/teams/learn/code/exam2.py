"""HYB1-INTONLY, S6-H8, trees as a check, where the pooled link is lost on its way to money, proof gate, and the ranking use (after looking)."""
from lib import *; from lib import _s
from sklearn.ensemble import HistGradientBoostingRegressor as HG
G = groups(); dev = panel("dev"); A, c = moments(dev, 5.); s5 = T0("2005-01-05"); MAC = [CL.index(k) for k in ("dollar", "vix", "shares3m", "rate3m")]; O = {}
def pear(Z, p, s0):
    a = np.where(np.isfinite(Z) & np.isfinite(p["y"]), Z * p["y"], np.nan)[s0:]; q = np.where(np.isfinite(a), Z[s0:] ** 2, np.nan); s, n = np.nansum(a, 1), np.nansum(q, 1); k = n > 0; i, L = draws(k.sum()); m = _s([s[k], n[k]], i, L); v = s.sum() / n.sum() / np.nanstd(p["y"][s0:]) * np.sqrt(np.nanmean(Z[s0:] ** 2)); return [float(v), float((m[0] / m[1]).std() / np.nanstd(p["y"][s0:]))]
# trees, pooled, yearly
tr_ = dev["live"] & np.isfinite(dev["y"]); T = {}; lk_tr = []
P = {g: np.full(p["y"].shape, np.nan) for g, p in G.items()}; wk = np.arange(len(WED))
for yr in range(2005, 2026):
    t = T0(f"{yr}-01-01"); m = tr_ & ((wk <= t - LAG) & (wk % 2 == 0))[:, None]; mod = HG(max_iter=60, learning_rate=.03, max_leaf_nodes=4, min_samples_leaf=400, l2_regularization=50, random_state=0, early_stopping=False).fit(dev["X"][m], dev["y"][m]); te = WED.year == yr; lk_tr.append(float(np.corrcoef(mod.predict(dev["X"][m]), dev["y"][m])[0, 1]))
    for g, p in G.items(): P[g][te] = np.where(p["live"][te], mod.predict(p["X"][te].reshape(-1, K)).reshape(te.sum(), -1), np.nan)
# neighbours: library of 30,000 past practice weeks, redrawn each year
g0 = np.random.default_rng(8100002); N = {g: np.full(p["y"].shape, np.nan) for g, p in G.items()}; ii = np.argwhere(tr_)
for yr in range(2005, 2026):
    t = T0(f"{yr}-01-01"); q = ii[ii[:, 0] <= t - LAG]; q = q[g0.choice(len(q), min(30000, len(q)), replace=False)]; B = dev["X"][q[:, 0], q[:, 1]]; yb = dev["y"][q[:, 0], q[:, 1]]; bb = (B ** 2).sum(1); te = np.flatnonzero(WED.year == yr)
    for g in ("shares", "miners", "coins"):
        p = G[g]; k = np.argwhere(p["live"][te]); Z = p["X"][te[k[:, 0]], k[:, 1]] if len(k) else None; f = np.zeros(len(k))
        for a in range(0, len(k), 2000): d = bb[None] - 2 * Z[a:a + 2000] @ B.T; f[a:a + 2000] = yb[np.argpartition(d, 100, axis=1)[:, :100]].mean(1)
        if len(k): N[g][te[k[:, 0]], k[:, 1]] = f
W = {m: pooled(A, c, m) for m in ("frozen", "monthly", "forget")}
for g in ("shares", "miners", "coins"):
    p = G[g]; s0 = max(s5, int(np.argmax(p["live"].sum(1) >= 5))); r = {}; F = dict(neighbours=N[g], trees=P[g], **{m: apply(p, w) for m, w in W.items()}); Z = {m: standard(f) for m, f in F.items()}
    r["links"] = {m: link(f, p["y"], start=s0) for m, f in F.items()}; r["alone"] = {m: alone(book(p, z)[s0:]) for m, z in Z.items()}; r["alone_x2"] = {m: alone(book(p, z, 2.)[s0:])["sr"] for m, z in Z.items()}; r["trees-frozen"] = bothbooks(p, Z["trees"], Z["frozen"], s0); r["neighbours-frozen"] = bothbooks(p, Z["neighbours"], Z["frozen"], s0)
    print("\n==", g); [print("  ", m, sl(r["links"][m]), "| SR %.2f (%.2f) x2 %.2f" % (r["alone"][m]["sr"], r["alone"][m]["se"], r["alone_x2"][m])) for m in F]; print("   trees-frozen", sh(r["trees-frozen"]))
    # path from link to money
    r["path"] = {m: dict(rank_link=r["links"][m]["link"], after_two_year_scaling=link(Z[m], p["y"], start=s0)["link"], plain_correlation=pear(F[m] / np.nanstd(F[m]), p, s0), plain_after_scaling=pear(Z[m], p, s0)) for m in ("frozen", "monthly", "trees")}; print("   path", b.clean(r["path"]))
    def gate(x): x = pd.Series(np.nan_to_num(x)); n = np.maximum(np.arange(len(x)) - s0, 1); m = x[s0:].expanding().mean(); s = x[s0:].expanding().std(); t = (m / s * np.sqrt(np.arange(1, len(m) + 1))).shift(1).reindex(x.index); return ((t > 2) & (np.arange(len(x)) - s0 > 104)).astype(float).values
    r["proof_gate"] = {m: dict(share_of_time=float(gate(book(p, z))[s0:].mean()), sum_of_returns=float(np.nansum(book(p, z)[s0:] * gate(book(p, z))[s0:]))) for m, z in Z.items()}; print("   gate", b.clean(r["proof_gate"]))
    # after looking: ranking use, score against the average of the same group that week
    R = {}
    for m, f in F.items():
        gg = p["g"]; X = pd.DataFrame(f); H = np.full(f.shape, np.nan)
        for u in np.unique(gg): j = gg == u; a = X.loc[:, j]; H[:, j] = a.sub(a.mean(axis=1), axis=0).div(a.std(axis=1), axis=0).where(a.notna().sum(axis=1) >= 8, np.nan).values
        yr_ = p["y"] - pd.DataFrame(p["y"]).T.groupby(gg).transform("mean").T.values; R[m] = dict(link=link(H, yr_, start=s0), gross=alone(book(p, H, 0.)[s0:]), net=alone(book(p, H)[s0:]), doubled=alone(book(p, H, 2.)[s0:])["sr"]); print("   ranking", m, sl(R[m]["link"]), "gross %.2f net %.2f (%.2f) x2 %.2f" % (R[m]["gross"]["sr"], R[m]["net"]["sr"], R[m]["net"]["se"], R[m]["doubled"]))
    r["ranking_after_looking"] = R; O[g] = r
O["trees_training_correlation"] = lk_tr
# economic clues alone, own market monthly, long or flat, against the 50/200 rule
for g, nm, yrs in (("all1", "new", 8), ("coins", "coin", 2)):
    p = G[g]; q = dict(p, X=p["X"][..., MAC + [CL.index("calm")] * 0]); X1 = np.concatenate([p["X"][..., MAC], np.ones(p["y"].shape + (1,), "float32")], 2); o = daily(nm); L = np.log(o["P"]).ffill(limit=5)[list(p["m"])]; h = 7 if p["coin"] else 5; raw = p["y"] + 0.; raw = np.where(p["live"], np.log1p(p["ret"]) / (p["v"] * h ** .5), np.nan).clip(-3, 3)
    q = dict(p, X=X1, y=raw); f, st0 = own(q, "monthly", years=yrs) if False else (None, None)
    # own() reads the regime column by position; the plain modes never use it
    F_, start = own(dict(q, X=np.concatenate([X1, np.zeros(p["y"].shape + (K - 5,), "float32")], 2)), "monthly", years=yrs)
    PR = np.exp(L); tr = (PR.rolling(50).mean() > PR.rolling(200).mean()).astype(float) if not p["coin"] else (PR > PR.shift(30)).astype(float); tr = tr.reindex(WED, method="ffill", tolerance=5 * D).values; ok = np.isfinite(F_); s0 = int(np.argmax(ok.sum(1) >= 5)); new, old, al = [np.where(ok, z, np.nan) for z in ((F_ > 0) * 1., tr, np.ones(F_.shape))]
    r = bothbooks(p, new, old, s0, direct=True); r["link"] = link(F_, p["y"], start=s0); r["held_share"] = [float(np.nanmean(new)), float(np.nanmean(old))]; r["against_always_in"] = bothbooks(p, new, al, s0, direct=True); Zs = standard(F_); r["long_short_book_alone"] = alone(book(p, Zs)[s0:]); O["INTONLY_" + g] = r; print("\nINTONLY", g, sh(r), sl(r["link"]), r["held_share"], "| vs always in", sh(r["against_always_in"]), "| T1 alone", b.clean(r["long_short_book_alone"]))
save("more", O)
