"""How often would the AI side have to be right over the next 24 hours for each trade idea to break even after costs? And random order-book votes."""
from trades import *; sys.path.insert(0, "/home/user/mint/research/resolve153"); import res, pickle
r = pd.read_parquet(f"{RAW}/r153_news/ev_ai.parquet").sort_values("i").reset_index(drop=True); S0, S1 = span(r); R = r[r.ai.notna() & r.d1.notna()].copy(); O = {}
al0 = lambda x, s=0.: x[(x.f != "B4") & ~x.old & (x.prob + s >= .55) & (x.side != 0)].reset_index(drop=True)
def flt(nm, x):
    dn = x.side * x.react
    return dict(A=lambda: (al0(x), "ride"), B=lambda: (al0(x), "confirm"), C=lambda: (al0(x), "fade"), D=lambda: (al0(x), "adaptive"), C65=lambda: (al0(x)[lambda z: z.prob >= .65].reset_index(drop=True), "ride"), F0=lambda: (x, "follow"), R2=lambda: (x, "end"), R5=lambda: (x, "notarget"), R3=lambda: (x[x.age <= 60], "follow"), R4=lambda: (x[np.sign(x.trend) != x.side], "end"), GATES=lambda: (x[(x.age <= 60) & (dn < .5 * x.mid) & (x.mid >= x.sig_win) & (x.mid >= .8)], "follow"), FADE71=lambda: (x[(x.react.abs() > .25 * x.sigma) & (np.sign(x.react) != x.side)].assign(win=24.), "end"))[nm]()
g = np.random.default_rng(153); tr = np.sign(R.d1.values)
def right(q, t): z = q.iloc[t.k.values]; return float((np.sign(z.d1.values) == (z.side.values)).mean()), float((np.sign(z.d1.values) * z.side.values * z.d1.abs().values).mean())
for nm in "A B C D C65 F0 R2 R5 R3 R4 GATES FADE71".split():
    pts = []
    for a in (.5, .55, .6, .65, .7):
        for k in range(6):
            x = R.copy(); x["side"] = np.where(g.random(len(x)) < a, tr, -tr).astype(int); q, kd = flt(nm, x); q = q.reset_index(drop=True); t = rules(q, kd)
            if len(t) > 20: pts.append((right(q, t)[0], t.net.mean()))
    p = np.array(pts); c = np.polyfit(p[:, 0], p[:, 1], 1); need = -c[1] / c[0] if c[0] > 0 else None
    q, kd = flt(nm, R); q = q.reset_index(drop=True); t = rules(q, kd); h = (np.sign(q.d1.values[t.k.values]) == q.side.values[t.k.values]) * 1.; hv = day_blocks(t.assign(h=h), "h"); x = R.copy(); x["side"] = x.ai.astype(int); q2, _ = flt(nm, x); q2 = q2.reset_index(drop=True); t2 = rules(q2, kd); h2 = day_blocks(t2.assign(h=(np.sign(q2.d1.values[t2.k.values]) == q2.side.values[t2.k.values]) * 1.), "h")
    O[nm] = dict(needed=need, slope=c[0], measured=hv["mean"], se=hv["se"], n=hv["n"], no_veto=h2["mean"], no_veto_se=h2["se"]); print(nm, {k: (round(100 * v, 1) if v is not None and k not in ("n", "slope") else round(v, 2) if v else v) for k, v in O[nm].items()}, "below:", None if need is None else hv["mean"] + 1.645 * hv["se"] < need, flush=True)
B_ = {}
for nm, k in (("A", "ride"), ("B", "confirm"), ("D", "adaptive"), ("C65", "ride")):
    G = []
    for s in range(12):
        x = R.copy(); x["prob"] = x.prob + g.choice([-1, 0, 1], len(x)) / 12; q, _ = flt(nm, x); a = account(rules(q.reset_index(drop=True), k), S0, S1)[0]; n = res.stream(a)[0]; e = b.gain(b.mint()["best"].reindex(n.index), n, B=800); G.append((e["gain"], e["hi"]))
    G = np.array(G); B_[nm] = dict(mean=float(G[:, 0].mean()), spread=float(G[:, 0].std()), highest_upper=float(G[:, 1].max())); print("random book", nm, B_[nm])
pickle.dump((O, B_), open("/tmp/work/news/n1_need.pkl", "wb"))
