"""The news trade rules with the AI's side. Every result: trades, right-rate, before and after costs, account with MINT."""
from trades import *; sys.path.insert(0, "/home/user/mint/research/resolve153"); import res, pickle
r = pd.read_parquet(f"{RAW}/f109_news/ev_true.parquet").sort_values("i").reset_index(drop=True); S0, S1 = span(r); R = r[r.ai.notna()].copy(); wt = float((~r.alert0).sum()) / float((R.alert0 == False).sum()); O = {}; SER = {}
def alerts2(x, sh=0.): return x[(x.f != "B4") & ~x.old & (x.prob + sh >= .55) & (x.side != 0)].reset_index(drop=True)
def run(nm, q, kind, keepit=True):
    q = q[q.side != 0].reset_index(drop=True); t = rules(q, kind)
    if len(t) < 15: print(nm, len(t)); return
    s, took, used = account(t, S0, S1); g0 = account(t, S0, S1, cm=0.)[0]; s2 = account(t, S0, S1, cm=2.)[0]; tl = rules(q, kind, shift=1440); sl = account(tl, S0, S1)[0]; J = res.judge(g0, s, s2, late=sl); n = J.pop("account"); a = day_blocks(took); g = day_blocks(took, "gross"); al = q.alert0.values[took.k.values]; fw = took.side * took.gross
    # right-rate needed: win and loss sizes as they came, side chosen at random with chance p
    o = -took.gross; mv = took.gross.abs().mean(); need = 50 + 100 * RT / 2 / mv; right = 100 * (took.gross > 0).mean(); se = 100 * day_blocks(took.assign(h=(took.gross > 0) * 1.), "h")["se"]
    O[nm] = dict(real=J, trades=a, gross=g, right=right, right_se=se, needed_right=need, avg_move=mv); SER[nm] = n; print(f"{nm:34s} n {len(took):5d} gross {g['mean']:+.3f} net {a['mean']:+.3f} ({a['se']:.3f}) right {right:.1f} ({se:.1f}) needed {need:.1f} | gain {J['eq_pp']:+.2f} ({J['se']:.2f}) [{J['lo']:+.1f},{J['hi']:+.1f}] x2 {J['x2cost_pp']:+.2f} gross {J['gross_pp']:+.2f} SR {J['own']['sr']:+.2f} ({J['own']['se']:.2f})", flush=True)
al = alerts2(R); print("alerts", len(al))
for c, k in (("A", "ride"), ("B", "confirm"), ("C", "fade"), ("D", "adaptive")):
    run("LIVE-" + c, al, k)
    for nm, sh in (("book always agrees", 1 / 12), ("book always disagrees", -1 / 12)): x = R.copy(); x["prob"] = x.prob + sh; run(f"LIVE-{c} {nm}", alerts2(x), k)
    x = al.copy(); x["side"] = x.ai.astype(int); run(f"LIVE-{c} no veto", x, k)
hi = al[al.prob >= .65]; run("C65", hi, "ride"); run("C65 low", al[al.prob < .65], "ride")
for nm, sh in (("book always agrees", 1 / 12), ("book always disagrees", -1 / 12)): x = R.copy(); x["prob"] = x.prob + sh; run("C65 " + nm, alerts2(x)[lambda z: z.prob >= .65], "ride")
f = R; run("FOLLOW-0", f, "follow"); run("FOLLOW-R2", f, "end"); run("FOLLOW-R5", f, "notarget"); run("FOLLOW-R3", f[f.age <= 60], "follow"); run("FOLLOW-R4", f[np.sign(f.trend) != f.side], "end"); dn = f.side * f.react; run("GATES", f[(f.age <= 60) & (dn < .5 * f.mid) & (f.mid >= f.sig_win) & (f.mid >= .8)], "follow")
x = f[(f.react.abs() > .25 * f.sigma) & (np.sign(f.react) != f.side)].copy(); x["win"] = 24.; run("NEWS-FADE71", x, "end")
y = f.copy(); y["side"] = y.ai.astype(int); run("FOLLOW-0 no veto", y, "follow"); run("FOLLOW-R2 no veto", y, "end")
# paired comparisons on the same calls (gross per trade, error by 5-day block)
def pair(a, b_):
    A, B = (rules(f[f.side != 0].reset_index(drop=True), k).set_index("k").gross for k in (a, b_)); d = (A - B).dropna(); g = pd.DataFrame(dict(d=d, b=f[f.side != 0].reset_index(drop=True).i.reindex(d.index) // 7200)).groupby("b").d.agg(["sum", "size"]); m = d.mean(); return [float(m), float(((g["sum"] - m * g["size"]) ** 2).sum() ** .5 / len(d)), len(d)]
O["pairs"] = {"R2 minus standard": pair("end", "follow"), "R5 minus standard": pair("notarget", "follow")}; print(O["pairs"]); pickle.dump((O, SER), open("/tmp/work/f109_news/n1_money.pkl", "wb"))
