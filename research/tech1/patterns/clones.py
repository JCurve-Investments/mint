"""TECH-1 family D: shadow clones. usage: clones.py worlds | practice | exam | target
Each family has 8 clones; every clone never sees one era of the practice years and is challenged on it. A clone keeps its vote only if it scores above zero there. Families:
 recognition (does the shape matter: formation facts only), fakeout (stays outside), continuation (continuation formations only), winner (big run against big loss), quant (ordinary trend facts at breakouts), context (all setting facts), combined (everything)."""
from context import *
SHAPE = ["height", "length", "quality", "delay", "prior"]; QUANT = ["r1", "r5", "r20", "r60", "r250", "vol_ratio"]; CTX = ["g60", "g250", "breadth", "dollar", "bonds", "fear", "fear_change", "volume", "liquidity", "vol_rank"]
def cols(f, Z): pk = [c for c in Z if c[0] == "p" and c[1:].isdigit()] + ["k_other", "k_coin"]; return dict(recognition=SHAPE + pk, fakeout=SHAPE + QUANT + CTX + pk, continuation=SHAPE + QUANT + CTX + pk, winner=SHAPE + QUANT + CTX + pk, quant=QUANT + ["k_other", "k_coin"], context=CTX + ["k_other", "k_coin"], combined=list(Z))[f]
FAM = ["recognition", "fakeout", "continuation", "winner", "quant", "context", "combined"]; CONT = [0, 1, 2, 3, 8, 9, 10, 11]
def aim(f, a):
    if f == "fakeout": return 1 - a.false_break.values * 2.
    if f == "winner": q = a.run.quantile([.1, .9]).values; return np.where(a.run >= q[1], 1., np.where(a.run <= q[0], -1., 0.))
    return a.win.clip(-3, 3).values
def era(a): return pd.qcut(a.date.astype("int64").rank(method="first"), 8, labels=False).values
def train(f, a, X, seed=0):
    Z = dm(a, X); C = cols(f, Z); y = aim(f, a); ok = np.isfinite(y) & a.win.notna().values & (a["pat"].isin(CONT).values if f == "continuation" else True); e = era(a); L = []
    for k in range(8):
        i = ok & (e != k); o = ok & (e == k); g = np.random.default_rng(seed * 100 + k); m = HR(max_iter=int(g.choice([60, 120])), learning_rate=.04, max_leaf_nodes=int(g.choice([4, 8])), min_samples_leaf=int(g.choice([200, 400])), l2_regularization=20, max_features=.5, random_state=int(g.integers(1e6))).fit(Z.loc[i, C].values, y[i]); s = spearmanr(m.predict(Z.loc[o, C].values), a.win.values[o])[0]; L.append((m, s))
    keep = [m for m, s in L if s > 0]; f_ = lambda b, X_: np.mean([m.predict(dm(b, X_)[C].values) for m in keep], 0) if keep else np.zeros(len(b)); return f_, [round(float(s), 4) for _, s in L]
def exam_one(f, a, X, b, Y, sc=None):
    if sc is None: sc, ch = train(f, a, X)
    else: sc, ch = sc
    i = b["pat"].isin(CONT).values if f == "continuation" else np.ones(len(b), bool); b, Y = b[i].reset_index(drop=True), Y[i].reset_index(drop=True); s = sc(b, Y); cut = np.quantile(sc(a, X), [1 / 3, 2 / 3]); return dict(challenge=ch, kept=sum(x > 0 for x in ch), link=link(s, b.win.values, b.mo.values, 2000) if s.std() > 0 else None, money=money(b, s, cut)), s, b, cut
REG = {"rising markets": lambda b: b.g250 > .4, "falling markets": lambda b: b.g250 < -.2, "sideways": lambda b: (b.g250 >= -.2) & (b.g250 <= .4), "calm": lambda b: b.fear < -.5, "stressed": lambda b: b.fear > 1, "sudden fall (group 5-day)": lambda b: b.fear_change > .25}
def report(which, a, X, b, Y):
    O = {}
    for f in FAM:
        r, s, q, cut = exam_one(f, a, X, b, Y); y = q.win.values
        if s.std() > 0:
            r["by_group"] = {g: link(s[j], y[j], q.mo.values[j], 1000) for g in q.kind.unique() for j in [(q.kind == g).values] if j.sum() > 60}; r["by_condition"] = {n: link(s[j], y[j], q.mo.values[j], 1000) for n, h in REG.items() for j in [h(q).values] if j.sum() > 200}
        O[f] = r; t = r["link"] or {}; print(f"{f:13s} kept {r['kept']} link {t.get('link', 0):+.4f} ({t.get('se', 0):.4f}) p {t.get('p', 1):.3f} | liked {r['money']['liked'].get('mean', np.nan):+.2f} disliked {r['money']['disliked'].get('mean', np.nan):+.2f} |", {g: (round(v['link'], 3), round(v['se'], 3)) for g, v in r.get("by_group", {}).items()}, flush=True)
    save(f"clones_{which}", O); return O
def practice():
    a, X = events("practice"); cut = np.where(a.kind == "coin", np.datetime64("2020-07-01"), np.datetime64("2009-01-01")); e = a.date.values < cut - np.timedelta64(100, "D"); l = a.date.values >= cut; s = lambda k: (a[k].reset_index(drop=True), X[k].reset_index(drop=True)); report("practice", *s(e), *s(l))
def exam(): report("exam", *events("practice"), *events("exam"))
def target(): report("target", *events("practice"), *events("target"))
def worlds():
    """Made-up results on real practice breakouts: results re-dealt inside each month (nothing true left), then a known link is planted. How often do the combined clones find it, and what do they claim when nothing is there?"""
    a, X = events("practice"); g = np.random.default_rng(1); O = {}; cut = np.where(a.kind == "coin", np.datetime64("2020-07-01"), np.datetime64("2009-01-01")); e = a.date.values < cut - np.timedelta64(100, "D"); l = a.date.values >= cut; z = (rankdata(X.volume) / len(X) - .5) * (rankdata(X.r60) / len(X) - .5) * 12; z = z / z.std()                                        # breakouts on high volume in the direction of the trend
    for nm, lk, turn in (("nothing planted", 0., 1), ("link .03", .03, 1), ("link .06", .06, 1), ("link .10", .10, 1), ("link .10 that reverses in the exam", .10, -1)):
        P_, V_ = [], []
        for rep in range(6):
            w = a.copy(); y = w.win.fillna(0).values.copy()
            for _, i in w.groupby("mo").indices.items(): y[i] = y[i][g.permutation(len(i))]
            y = y + lk * y.std() * z * np.where(l, turn, 1); w["win"] = y; s = lambda k: (w[k].reset_index(drop=True), X[k].reset_index(drop=True)); r = exam_one("combined", *s(e), *s(l))[0]["link"]; P_.append(r["p"] if r else 1.); V_.append(r["link"] if r else 0.)
        O[nm] = dict(found=float(np.mean(np.array(P_) < .05)), link=[round(v, 3) for v in V_]); print(nm, O[nm], flush=True)
    save("clones_worlds", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
