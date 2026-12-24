"""Learners on the reserve: GOLD-LEARN TRANSFER-ADAPT U-MIND TRANSFER-BTC V2-LEARN TM-RLS HYB1-REGIME HYB1-INTONLY S6-H8 and the three failure checks."""
from lib import *
G = groups(); dev = panel("dev"); A, c = moments(dev, 5.); W = {m: pooled(A, c, m) for m in ("frozen", "monthly", "forget")}; s5 = T0("2005-01-05"); Q = {}
r0 = np.random.default_rng(8100001); yy = dev["y"].copy(); sh_ = [moments(dev, 5., y=np.roll(yy, int(s), 0) * np.where(np.isfinite(yy), 1, np.nan)) for s in r0.integers(200, 1800, 5)]     # outcomes moved by years: no information left
print("weights", {m: dict(zip(CL, W[m][-1].round(4))) for m in W}); O = dict(weights={m: dict(zip(CL, W[m][-1])) for m in W}, frozen=dict(zip(CL, W["frozen"][-1])))
F = {}
for g, p in G.items():
    s0 = max(s5, int(np.argmax(p["live"].sum(1) >= 5))); F[g] = {m: apply(p, W[m]) for m in W}; F[g]["vote"] = np.where(p["live"], (p["X"] * VOTE).mean(2), np.nan); Z = {m: standard(f) for m, f in F[g].items()}; r = {}
    r["links"] = {m: link(f, p["y"], start=s0) for m, f in F[g].items()}; r["alone"] = {m: alone(book(p, z)[s0:]) for m, z in Z.items()}; r["alone_x2"] = {m: alone(book(p, z, 2.)[s0:])["sr"] for m, z in Z.items()}; r["alone_gross"] = {m: alone(book(p, z, 0.)[s0:])["sr"] for m, z in Z.items()}; r["single_market"] = {m: float(np.nanmean([SR(q) for q in book(p, z, per_market=True)[s0:].T if np.isfinite(q).sum() > 100])) for m, z in Z.items()}
    for a, z in (("monthly", "frozen"), ("forget", "frozen"), ("monthly", "vote"), ("frozen", "vote")): r[f"{a}-{z}"] = bothbooks(p, Z[a], Z[z], s0)
    Ae, ce = moments(p, 5.); k = slice(s0, len(WED)); wb = np.linalg.solve(Ae[k].sum(0) + 1e-6 * np.eye(K), ce[k].sum(0)); r["best_with_hindsight_link"] = link(np.where(p["live"], p["X"] @ wb, np.nan), p["y"], start=s0); r["shuffled_training_links"] = [link(apply(p, pooled(*q, "monthly")), p["y"], start=s0)["link"] for q in sh_]
    # two-fold honest ceiling: fitted on other half of the years, other markets included
    h = (np.arange(len(WED)) // 13) % 2; f = np.full(p["y"].shape, np.nan)
    for u in (0, 1): m = (h != u) & (np.arange(len(WED)) >= s0); ww = np.linalg.solve(Ae[m].sum(0) + 300 * np.eye(K), ce[m].sum(0)); f[h == u] = np.where(p["live"][h == u], p["X"][h == u] @ ww, np.nan)
    r["fitted_on_other_quarters_link"] = link(f, p["y"], start=s0); Q[g] = r; O[g] = r; print("\n==", g, WED[s0].date()); [print("  ", m, sl(r["links"][m]), "| SR %.2f (%.2f) gross %.2f x2 %.2f single %.2f" % (r["alone"][m]["sr"], r["alone"][m]["se"], r["alone_gross"][m], r["alone_x2"][m], r["single_market"][m])) for m in Z]; [print("  ", m, sh(r[m])) for m in r if "-" in m]; print("   ceiling hindsight", sl(r["best_with_hindsight_link"]), "| other quarters", sl(r["fitted_on_other_quarters_link"]), "| shuffled", np.round(r["shuffled_training_links"], 4))
O["training_link"] = {m: link(apply(dev, np.repeat(W[m][T0(e)][None], len(WED), 0))[:T0(e)], dev["y"][:T0(e)]) for m, e in (("frozen", "2005-01-05"), ("monthly", "2025-06-11"))}; print("training links", {m: sl(q) for m, q in O["training_link"].items()})
O["dev_exam"] = {m: link(apply(dev, W[m]), dev["y"], start=s5) for m in W}; print("practice markets walked forward", {m: sl(q) for m, q in O["dev_exam"].items()}); save("pooled", O)
O = {}
for g, p in G.items():
    yrs = 2 if g == "coins" else 8; r = {}; X = {m: own(p, m, years=yrs)[0] for m in ("frozen", "monthly", "rls", "regime")}; s0 = int(np.argmax(np.isfinite(X["frozen"]).sum(1) >= 3)); X["vote"] = np.where(np.isfinite(X["frozen"]), (p["X"] * VOTE).mean(2), np.nan); E = {m: standard(f) for m, f in X.items()}
    r["links"] = {m: link(f, p["y"], start=s0) for m, f in X.items()}; r["alone"] = {m: alone(book(p, z)[s0:]) for m, z in E.items()}
    for a, z in (("monthly", "frozen"), ("rls", "frozen"), ("regime", "monthly"), ("regime", "frozen"), ("rls", "monthly"), ("monthly", "vote")): r[f"{a}-{z}"] = bothbooks(p, E[a], E[z], s0)
    O[g] = r; print("\n== own", g, WED[s0].date()); [print("  ", m, sl(r["links"][m]), "| SR %.2f (%.2f)" % (r["alone"][m]["sr"], r["alone"][m]["se"])) for m in X]; [print("  ", m, sh(r[m])) for m in r if "-" in m]
save("own", O)
