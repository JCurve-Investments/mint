"""CLONES-FOUR after its test passed: attacks and money. All of this is a second look, labelled so."""
from base import *; from base import _s
from sklearn.linear_model import Ridge
src = open("/home/user/mint/research/resolve153/teams/learn/code/exam3.py").read(); cut_ = lambda a, z: exec(src[src.index(a):src.index(z, src.index(a))], globals())
cut_("def weekly_sum(", "# -----"); cut_("def breaks(", "SETS ="); ST_ = ("us", "land", "new", "new4"); use = lambda nm: {k: (v[list(pan(nm)["m"])] if hasattr(v, "columns") else v) for k, v in daily(nm).items()}; O = {}
DV = daily("dev"); E0 = breaks(DV, list(DV["P"].columns)); E1 = pd.concat([breaks(use(n), list(use(n)["P"])).assign(s=n) for n in ST_], ignore_index=True); tc = [c for c in E0 if c.startswith("t_")]; s, m = np.zeros(len(E1)), np.zeros(len(E1)); co = {}
for sd in (1, -1):
    for f, a, z in (("1994-12-01", "1995", CUT), ("2004-12-01", CUT, "2026")):
        tr = E0[(E0.side == sd) & (E0.t < f) & (E0.t > "1987")]; k = ((E1.side == sd) & (E1.t >= a) & (E1.t < z)).values; mu, sg = tr[tc].mean(), tr[tc].std(); Z = lambda q: ((q[tc] - mu) / sg).clip(-3, 3).fillna(0).values; w = 1 / tr.t.dt.to_period("W").map(tr.t.dt.to_period("W").value_counts()).astype(float).values; mod = Ridge(300.).fit(Z(tr), tr.y - tr.y.mean(), sample_weight=w); s[k] = mod.predict(Z(E1[k])); m[k] = np.median(mod.predict(Z(tr))); co[f"{sd} {f[:4]}"] = dict(zip(tc, mod.coef_.round(3)))
print("weights", co); E1["good"] = s > m; E1["score"] = s; E1.to_pickle(f"{W_}/breaks.pkl"); O["weights"] = co
SP_ = (("new sets", ("us", "land"), CUT, "2026"), ("old years", ST_, "1995-01-04", CUT), ("all sets", ST_, CUT, "2026"))
wk1 = lambda q, v: weekly_sum(q.t.values, v)[0]; act = lambda q: weekly_sum(q.t.values, np.ones(len(q)))[1] > 0
def al(q, g, cm): x = wk1(q[g], (q.y - cm * q.c)[g].values); k = np.flatnonzero(act(q)); return x[k[0]:k[-1] + 1]
simple = lambda q: (q.t_r250 > 0).values
for n, sets, a, z in SP_:
    q = E1[(E1.t >= a) & (E1.t < z) & E1.s.isin(sets)]; r = {}; g = q.good.values; sp = simple(q)
    for t, k in (("better half", g), ("all", np.ones(len(q), bool)), ("simple rule: with the year's trend", sp), ("better half, up only", g & (q.side > 0).values), ("better half, down only", g & (q.side < 0).values), ("top fifth", (q.score.rank(pct=True) > .8).values)): r[t] = [alone(al(q, k, cm)) for cm in (0., 1., 2.)]
    k = act(q); f = lambda g1, g2, cm=1.: compare(wk1(q[g1], (q.y - cm * q.c)[g1].values)[k], wk1(q[g2], (q.y - cm * q.c)[g2].values)[k]); al_ = np.ones(len(q), bool); r["clone minus simple rule"] = f(g, sp); r["simple rule minus all"] = f(sp, al_); r["same difference at doubled costs"] = f(g, al_, 2.)
    # choice inside one week and direction: the calendar cannot help here
    y = q.y - q.c; key = [q.t.dt.to_period("W").astype(str).values, q.side.values]; yd = y - y.groupby(key).transform("mean"); x, c = weekly_sum(q.t.values[g], yd.values[g]); kk = c > 0; i, L = draws(kk.sum()); mm = _s([x[kk], c[kk]], i, L); v = x.sum() / c.sum(); r["inside one week"] = [float(v), float((mm[0] / mm[1]).std())]
    r["luck: score moved by whole years"] = [round(f(np.roll(g, int(h)), al_)["gain"], 2) for h in np.random.default_rng(4).integers(3000, max(len(q) - 3000, 3001), 8)]; O[n] = r; print("\n", n, len(q), "kept by clone %.2f by simple %.2f" % (g.mean(), sp.mean())); [print("   ", t, " / ".join(f"{e['sr']:+.2f}" for e in r[t]), "(%.2f)" % r[t][1]["se"]) for t in list(r)[:6]]; print("    clone-simple", sh(r["clone minus simple rule"]), "\n    simple-all", sh(r["simple rule minus all"]), "\n    x2", round(r["same difference at doubled costs"]["gain"], 2), "inside week", r["inside one week"], "luck", r["luck: score moved by whole years"])
save("clone2", O)
