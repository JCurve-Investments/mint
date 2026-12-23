"""Review of B3 (false breakouts), D (quant clones) and Holm in family B."""
import os, sys; sys.path.insert(0, "/home/user/mint/research/tech1/patterns"); os.chdir("/tmp/rev")
from clones import *
print("Holm B", holm(dict(B1=.624, B2=.5455, B3=.0025, B4=.0, B5=.6875, B6=.0925)))
a, X = events("practice"); b, Y = events("exam"); print("breaks on completion bar", (b.delay == 0).mean())
sc, ch = train("quant", a, X); s = sc(b, Y); mo = b.mo.values; f = lambda r: f"{r['link']:+.4f} se {r['se']:.4f} p {r['p']:.4f}"
print("quant clones: with corr", f(link(s, b.win.values, mo)), "| without trend corr", f(link(s, (b.dir * b.y10x).values, mo)), "| raw move", f(link(s, (b.dir * b.raw10 / b.vol).values, mo)), "| score v dir", spearmanr(s, b.dir)[0])
print("  inside bull / bear", f(link(s[b.dir > 0], b.win.values[b.dir > 0], mo[b.dir > 0])), f(link(s[b.dir < 0], b.win.values[b.dir < 0], mo[b.dir < 0]))); t = money(b, s, np.quantile(sc(a, X), [1 / 3, 2 / 3])); print("  liked - disliked %", t["liked"]["mean"] - t["disliked"]["mean"], t["liked"])
Xa, Zb = dm(a, X), dm(b, Y); ka, kb = a.false_break.notna().values, b.false_break.notna().values; yr = (b.kind + b.date.dt.year.astype(str)).values; H = lambda: HC(max_iter=120, learning_rate=.04, max_leaf_nodes=8, min_samples_leaf=300, l2_regularization=20, random_state=0); p = lambda c: H().fit(Xa[c].values[ka], a.false_break.values[ka].astype(int)).predict_proba(Zb[c].values[kb])[:, 1]; t = b.false_break.values[kb].astype(int)
base = ["vol_ratio", "vol_rank", "height", "r1"]; pk = [c for c in Zb if c[0] == "p" and c[1:].isdigit()]; full = p(list(Xa))
for n, c in (("r1 alone", ["r1"]), ("frozen rival", base), ("rival + group", base + ["k_other", "k_coin"]), ("rival + formation + group", base + pk + ["k_other", "k_coin"]), ("rival + formation + group + r5 r20", base + pk + ["k_other", "k_coin", "r5", "r20"])): q = p(c); print("B3 full model over", n, {k: round(v, 4) for k, v in aucd(full, t, yr[kb], mo[kb], q, B=150).items()}, "rival AUC", round(aucd(q, t, yr[kb], mo[kb], B=3)["gain"] + .5, 4))
q = full; w = b.win.values[kb]; print("B3 score v 10-day result", f(link(-q, w, mo[kb]))); 
