"""TECH-1 families A and A2 plus chance check. usage: study.py practice | exam | target | chance"""
import json, sys
from panel import *
sys.path.insert(0, ".")
NM = NAMES + ["plain 20-day high", "plain 20-day low"]; COST = dict(share=.0005, other=.0004, coin=.0015, btc=.001, gold=.0005, gold_like=.0005)
def save(n, o): json.dump(o, open(f"out/{n}.json", "w"), indent=1, default=lambda v: round(float(v), 5)); print("##", n)
def split(P, which):
    cut = np.where(P.kind == "coin", np.datetime64("2022-01-01"), np.datetime64("2015-01-01")); d = P.date.values
    if which == "practice": return (P.role == "p") & (d < cut)
    if which == "exam": return (P.role == "e") & (d >= cut)
    return P.kind.isin(["btc", "gold"]) & (P.m != "GC=F")
def trend_fit(P):
    """What ordinary trend and volatility facts expect, fitted on practice days, by group."""
    k = split(P, "practice") & P.liquid; B = {}
    for g in ("share", "other", "coin"):
        for y in ("y1x", "y5x", "y10x", "y20x", "y60x", "y10latex"):
            q = P[k & (P.kind == g)][FACTS + [y]].dropna(); X = np.c_[np.ones(len(q)), q[FACTS].values].astype(float); B[g, y] = np.linalg.solve(X.T @ X + np.eye(12), X.T @ q[y].values.astype(float))
    B.update({("btc", y): B["coin", y] for _, y in list(B)}); B.update({(k_, y): B["other", y] for k_ in ("gold", "gold_like") for _, y in list(B)}); return B
def joined(which):
    P = pd.read_parquet(f"{R}/panel.parquet"); B = trend_fit(P); P = P[split(P, which)].copy(); X = np.c_[np.ones(len(P)), P[FACTS].fillna(0).values]
    for y in ("y1x", "y5x", "y10x", "y20x", "y60x", "y10latex"):
        o = np.full(len(P), np.nan)
        for g in P.kind.unique(): j = (P.kind == g).values; o[j] = P[y].values[j] - X[j] @ B[g, y]
        P[y[:-1] + "a"] = o
        if which == "target": P[y[:-1] + "a"] -= P.groupby("m")[y[:-1] + "a"].transform("mean")          # Bitcoin and gold have no group: their own average is removed, for scoring only
    P["cost"] = P.kind.map(COST); return P
def attach(P, E, stage):
    e = E[(E.keep1 == 1)] if stage == 1 else E[(E.keep2 == 1) & (E.t2 >= 0)]; e = e.assign(i=(e.t1 if stage == 1 else e.t2).astype(int)); return e.merge(P, on=["m", "seg", "i"], how="inner").query("liquid")
def boot(x, mo, B=10000, seed=7):
    """Mean with whole months redrawn."""
    k = np.isfinite(x); x, u = x[k], pd.factorize(mo[k])[0]
    if len(x) < 20: return dict(n=int(len(x)))
    n = np.bincount(u); s = np.bincount(u, x); i = np.random.default_rng(seed).integers(0, len(n), (B, len(n))); m = s[i].sum(1) / n[i].sum(1); v = x.mean(); return dict(n=int(len(x)), mean=float(v), se=float(m.std()), p=float((m - v >= v).mean()), p_opposite=float((m - v <= v).mean()))
def holm(p):
    o = sorted(p, key=p.get); q = 0; r = {}
    for i, k in enumerate(o): q = max(q, min(1, p[k] * (len(p) - i))); r[k] = q
    return r
def table(which):
    P = joined(which); E = pd.read_parquet(f"{R}/events.parquet"); s2, s1 = attach(P, E, 2), attach(P, E, 1); O = {}
    base = {g: float((q.y10x > 0).mean()) for g, q in P[P.liquid].groupby("kind")}
    for p, n in enumerate(NM):
        a = s2[(s2["pat"] == p) & (s2.brk == 1)]; w = s2[(s2["pat"] == p) & (s2.brk == -1)]; f = s1[s1["pat"] == p]; mo = a.date.dt.strftime("%Y%m").values; d = a.dir.values
        if len(a) < 20: O[n] = dict(n=len(a)); continue
        T = boot(d * a.y10a.values, mo); raw = d * a.raw10.values; day = pd.Series(d * a.y10a.values).groupby([a.grp.values, a.date.values]).mean(); dm = pd.Series([x[1] for x in day.index]).dt.strftime("%Y%m").values
        T |= dict(markets=a.m.nunique(), years=[int(a.date.dt.year.min()), int(a.date.dt.year.max())], day_average=boot(day.values, dm), **{f"after_{h}": boot(d * a[f"y{h}a"].values, mo) for h in (1, 5, 20, 60)}, without_trend_correction=boot(d * a.y10x.values, mo), one_day_later=boot(d * a.y10latea.values, mo),
            net_pct=boot(100 * (raw - 2 * a.cost.values), mo), right_pct=100 * float((raw > 0).mean()), base_right_pct=100 * float(np.mean([(P_ > 0) if x > 0 else (P_ < 0) for P_, x in zip([0], [0])])) if 0 else None,
            beat_group_pct=100 * float((d * a.y10x.values > 0).mean()), beat_group_base_pct=100 * float(np.mean(np.where(d > 0, a.kind.map(base), 1 - a.kind.map(base)))), target_first_pct=100 * float(a.target_first.mean()), false_break_pct=100 * float(a.false_break.mean()), big_runs_pct=100 * float((a.run60 > 1.5).mean()), big_losses_pct=100 * float((a.run60 < -1.5).mean()),
            shapes=len(f), confirmed_pct=100 * float((f.brk == 1).mean()), wrong_way_pct=100 * float((f.brk == -1).mean()), shape_only=boot(f.dir.values * f.y10a.values, f.date.dt.strftime("%Y%m").values), wrong_way_result=boot(-w.dir.values * w.y10a.values, w.date.dt.strftime("%Y%m").values), by_group={g: boot(q.dir.values * q.y10a.values, q.date.dt.strftime("%Y%m").values) for g, q in a.groupby("kind")})
        T.pop("base_right_pct"); O[n] = T
    # base for "right": share of all days with a rise over 10 sessions
    k = P[P.liquid & P.raw10.notna()]; O["rise share, all days"] = {g: 100 * float((q.raw10 > 0).mean()) for g, q in k.groupby("kind")}
    a = s2[(s2["pat"] < 16) & (s2.brk == 1)]; O["all 16 together"] = boot(a.dir.values * a.y10a.values, a.date.dt.strftime("%Y%m").values); h = holm({n: O[n]["p"] for n in NAMES if "p" in O[n]})
    for n in h: O[n]["holm"] = h[n]
    save(which, O)
    print(f"{'':30s} events  y10a (se)        p   holm | day  | y1 y5 y20 y60 | net% (se) right% | tgt first false% big+ big- | shape only | wrong way")
    for n in NM:
        t = O[n]
        if "mean" not in t: print(n, t); continue
        g = lambda k: t[k].get("mean", np.nan); print(f"{n:30s} {t['n']:6d} {t['mean']:+.3f} ({t['se']:.3f}) {t['p']:.3f} {t.get('holm', np.nan):.2f} | {g('day_average'):+.3f} | {g('after_1'):+.2f} {g('after_5'):+.2f} {g('after_20'):+.2f} {g('after_60'):+.2f} | {g('net_pct'):+.2f} ({t['net_pct']['se']:.2f}) {t['right_pct']:.1f} | {t['target_first_pct']:.0f} {t['false_break_pct']:.0f} {t['big_runs_pct']:.0f} {t['big_losses_pct']:.0f} | {g('shape_only'):+.3f} | {g('wrong_way_result'):+.3f} n{t['wrong_way_result']['n']}")
    print(O["all 16 together"], O["rise share, all days"])
def practice(): table("practice")
def exam(): table("exam")
def target(): table("target")
def _sh(a):
    seed, h, l, c = a; g = np.random.default_rng(seed); i = g.permutation(len(c) - 1) + 1; r = np.diff(c)[i - 1]; cc = np.r_[c[0], c[0] + np.cumsum(r)]; up, dn = np.r_[0, (h - c)[i]], np.r_[0, (c - l)[i]]; f = lambda D_: np.bincount(D_[(D_[:, -1] == 1) & (D_[:, 4] == 1), 0].astype(int), minlength=16); return f(detect(h, l, c)), f(detect(cc + up, cc - dn, cc))
def chance():
    """How many confirmed shapes appear in real prices and in the same daily bars put in random order (counts only, no outcomes)."""
    d = load(); d = d[(d.role == "p") & (d.kind != "coin")]; J = []
    for m, x in d.groupby("m"):
        x = x[x.date < "2015-01-01"].dropna(subset=["c"]); 
        if len(x) < 1000: continue
        c = np.log(x.c.values); h, l = np.maximum(np.log(x.h.fillna(x.c).values), c), np.minimum(np.log(np.where(x.l > 0, x.l, x.c)), c); J += [(k, h, l, c) for k in range(3)]
    with Pool(4) as p: Q = list(p.imap_unordered(_sh, J, chunksize=8))
    a, b = sum(q[0] for q in Q), sum(q[1] for q in Q); O = {n: dict(real=int(a[i] // 3), shuffled=float(b[i] / 3), ratio=float(a[i] / b[i])) for i, n in enumerate(NAMES)}; O["all"] = dict(real=int(a.sum() // 3), shuffled=float(b.sum() / 3), ratio=float(a.sum() / b.sum())); save("chance", O); print({k: round(v["ratio"], 2) for k, v in O.items()})
if __name__ == "__main__": globals()[sys.argv[1]]()
