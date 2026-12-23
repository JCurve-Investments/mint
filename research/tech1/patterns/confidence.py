"""TECH-1: direction accuracy and confidence quality at breakouts (did the price move the textbook way over 10 sessions?). Fitted on practice, scored on the exam and on Bitcoin and gold. usage: confidence.py"""
from context import *
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler as SS
a, X = events("practice"); O = {}; Za = dm(a, X); ok = a.raw10.notna().values; y = ((a.dir * a.raw10) > 0).values.astype(int); a["bull"] = Za["bull"] = (a.dir > 0) * 1.
SETS = {"trend facts": ["bull", "r5", "r20", "r60", "r250", "vol_ratio", "k_other", "k_coin"], "trend facts + formations": ["bull", "r5", "r20", "r60", "r250", "vol_ratio", "k_other", "k_coin", "height", "length", "quality"] + [f"p{p}" for p in range(16)], "everything": list(Za)}
br = pd.Series(y[ok]).groupby([a.kind.values[ok], a.bull.values[ok]]).mean()
def brier(p, y): return (p - y) ** 2
for which in ("exam", "target"):
    b, Y = events(which); b["bull"] = (b.dir > 0) * 1.; Z = dm(b, Y); Z["bull"] = b.bull; k = b.raw10.notna().values; b, Z = b[k], Z[k]; t = ((b.dir * b.raw10) > 0).values.astype(int); mo = b.mo.values; q0 = np.array([br.get((g if g in ("share", "other", "coin") else {"btc": "coin", "gold": "other"}[g], u)) for g, u in zip(b.kind, b.bull)]); R_ = {"base rate": dict(right_pct=100 * float(((q0 > .5) == t).mean()), brier=float(brier(q0, t).mean()))}
    for n, c in SETS.items():
        for nm, m in (("simple", make_pipeline(SS(), LogisticRegression(C=.01, max_iter=500))), ("trees", HC(max_iter=100, learning_rate=.04, max_leaf_nodes=8, min_samples_leaf=300, l2_regularization=20, random_state=0))):
            p = m.fit(Za[c].values[ok], y[ok]).predict_proba(Z[c].values)[:, 1]; conf = np.maximum(p, 1 - p); r = ((p > .5) == t); h = conf >= np.quantile(conf, .9); R_[f"{n}, {nm}"] = dict(right_pct=100 * float(r.mean()), claimed_pct=100 * float(conf.mean()), brier=float(brier(p, t).mean()), better_than_base=boot(brier(q0, t) - brier(p, t), mo, 3000), surest_tenth=dict(claimed=100 * float(conf[h].mean()), right=100 * float(r[h].mean()), n=int(h.sum())))
    if which == "target":
        tr = pd.read_parquet(f"{R}/panel.parquet", columns=["m", "date", "c"]); D = {}
        for g, m in (("btc", "BTCUSDT"), ("gold", "GLD")): c = tr[tr.m == m].set_index("date").c.sort_index(); s = np.sign(c - c.shift(30)) if g == "btc" else np.sign(np.exp(c).rolling(34).mean() - np.exp(c).rolling(138).mean()); j = b.kind == g; u = np.sign(b.raw10[j].values); z = s.reindex(b.date[j]).values; D[g] = dict(events=int(j.sum()), pattern_right_pct=100 * float((b.dir[j].values == u).mean()), trend_rule_right_pct=100 * float((z == u).mean()), always_up_right_pct=100 * float((u > 0).mean()), when_they_disagree=dict(n=int((z != b.dir[j].values).sum()), pattern_right_pct=100 * float((b.dir[j].values == u)[z != b.dir[j].values].mean())))
        R_["against MINT's trend rule on the same days (gold averages in sessions, close to 50/200 calendar days)"] = D
    O[which] = R_
save("confidence", O)
for w in O:
    for k, v in O[w].items(): print(w, k, json.dumps(v, default=lambda q: round(float(q), 4))[:420])
