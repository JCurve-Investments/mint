"""Marks 1 to 5 and 8, and the trade 16 / 20 / 24 / 28."""
from ledger2 import *
o = {}; HR = range(24)
def fp(fund=.03, venue="spliced", judge=True, **k): return [(J.go if judge else go2)(fund, venue, hour=h, **k)[2] for h in HR]
# ---- mark 1
o["mark1"] = {f"{v}, {d} h": closings(fp(venue=v, **(V2 | dict(delay=d))), w="2015-08-05" if d == 168 else W) for v in ("spliced", "coinbase") for d in (0, 24, 72, 168)}
o["why version 1 closed: 16 points, 24 hours"] = {n: closings(fp(X=.16, **k)) for n, k in {"coins bought on credit, money at once (as written)": {}, "never on credit, money at once": dict(neglim=NEG), "on credit, 24 h late": dict(delay=24), "never on credit, 24 h late": dict(delay=24, neglim=NEG), "on credit, 72 h late": dict(delay=72), "never on credit, 72 h late": dict(delay=72, neglim=NEG)}.items()}
# ---- mark 2: gain against the planned terms of the same hour
base = fp(**V2); bm = np.mean([ret(r)["2020":E1].mean() for r in base])
def terms(tD=0., **k): L = fp(judge=False, tD=tD, **k) if tD else fp(**k); return closings(L) | dict(cost_since_2020=36500 * float(bm - np.mean([ret(r)["2020":E1].mean() for r in L])), cost_since_2015=36500 * float(np.mean([ret(r)["2015-10":E1].mean() for r in base]) - np.mean([ret(r)["2015-10":E1].mean() for r in L])), conversions_a_year=float(np.mean([(r.conv.iloc[-1] - r.conv.iloc[0]) / 9.9 for r in L])), moves=float(np.mean([(r.moves.iloc[-1] - r.moves.iloc[0]) / 9.9 for r in L])), worst_exchange_loss=max(float(exch_loss(r).max()) for r in L))
T = {"planned 95/1": {}, "80/5, dollars may be owed, 72 h": dict(hair=.8, mm=.05, delay=72), "HARSH 80/5, settled at once at .5%, 72 h": HARSH, "95/1, settled at once at .2%": dict(neglim=0., negcost=.002), "50/2, dollars may be owed, 72 h": dict(hair=.5, mm=.02, delay=72), "50/2, settled at once at .5%, 72 h": HARSH | dict(hair=.5, mm=.02), "debt at 18%, 90/2, 72 h": dict(hair=.9, mm=.02, bor=.14, delay=72)}
o["mark2"] = {f"{n} | dollars there {int(100*t)}": terms(t, **(V2 | k)) for n, k in T.items() for t in (0., .05)}
# ---- mark 3
L = base; e = [exch_loss(r) for r in L]; z = lambda f, w=W: dict(avg=float(np.mean([f(r[w:]).mean() for r in L])), worst=float(max(f(r[w:]).max() for r in L))); sh = lambda x: 12.5 * (-x.q).clip(lower=0) / x.E; ex = lambda x: 50 * (x.cx + x.D.clip(lower=0)) / x.E
o["mark3"] = {"one exchange, 24 h": z(lambda x: ex(x) + sh(x)), "one exchange, 24 h, debts netted": z(lambda x: 50 * (x.cx + x.D) / x.E + sh(x)), "one exchange standing amount only": z(ex), "one keeper": z(lambda x: 50 * x.ck / x.E), "one gold fund": z(lambda x: 50 * x.g / x.E), "both keepers (same custodian)": z(lambda x: 100 * x.ck / x.E), "both exchanges": z(lambda x: 2 * ex(x) + 2 * sh(x)), "exchange that is also one keeper": z(lambda x: ex(x) + sh(x) + 50 * x.ck / x.E), "exchange that is custodian of both funds": z(lambda x: ex(x) + sh(x) + 100 * x.ck / x.E), "cash and T-bills": z(lambda x: 100 * x.cash / x.E), "lowest cash": float(min(100 * (r[W:].cash / r[W:].E).min() for r in L))}
o["mark3"]["one exchange, 72 h"] = max(float(exch_loss(r).max()) for r in fp(**(V2 | dict(delay=72)))); o["mark3"]["worst day"] = str(max(e, key=lambda s: s.max()).idxmax())[:10]
# ---- mark 4
one = ret(J.go(.03, X=.375, ffee=0., coinf=.001, neglim=NEG)[2]); o["mark4"] = {s: gain(ret(base[0]), one, s) for s in ("2015-10-01", "2020-01-01", "2022-01-01")}; o["mark4"]["mean of 24 hours, 2020"] = float(np.mean([gain(ret(r), one, "2020")[0] for r in base])); o["mark4"]["v1 on the same yardstick"] = gain(ret(J.go(.03)[2]), one, "2020")
# ---- mark 5
o["mark5"] = {}
for f in (.03, "actual"):
    for g in ("gold future", "gold fund"):
        if g == "gold future": M, m, _, _ = w = J.world(f)
        else: M, m, _, _ = w = fund_world(f)
        c = dd.rf(M); b = dd.account(M, m); r = ret(go_world(w, **V2)); r1 = ret(go_world(w))
        for s in ("2020-01-01", "2015-10-01"):
            q = slice(s, E1); k, kb = dd.metrics(r[q], c[q]), dd.metrics(b[q], c[q]); fh = [dd.metrics(ret(go_world(w, **(V2 | dict(hour=h))))[q], c[q]) for h in range(0, 24, 4)]
            o["mark5"][f"{f} | {g} | {s[:4]}"] = dict(growth=k["cagr"], fall=k["maxdd"], sharpe=k["sharpe"], record_growth=kb["cagr"], record_fall=kb["maxdd"], v1_growth=dd.metrics(r1[q], c[q])["cagr"], gain=gain(r, b, s), over_hours=dict(growth=[min(x["cagr"] for x in fh), max(x["cagr"] for x in fh)], fall=[min(x["maxdd"] for x in fh), max(x["maxdd"] for x in fh)]))
M, m, vb, _ = J.world(.03); b = dd.account(M, m); o["fund hours: corrections at 18 UTC, weekdays only"] = dict(minus_v2=gain(ret(go2(.03, cmark=18, wkonly=1, **V2)[2]), ret(base[0]), "2020"), **closings([go2(.03, cmark=18, wkonly=1, hour=h, **V2)[2] for h in HR]))
# ---- the trade
o["trade"] = {}
for X in (.16, .20, .24, .28):
    L = fp(**(V2 | dict(X=X))); H72 = fp(**(V2 | HARSH | dict(X=X))); n = lambda k: closings(fp(**(V2 | k | dict(X=X)))); es = [exch_loss(r) for r in L]
    o["trade"][f"{100*X:.0f}"] = dict(gain_2020=float(np.mean([gain(ret(r), b, "2020")[0] for r in L])), cost_vs_one=float(np.mean([gain(ret(r), one, "2020")[0] for r in L])), loss_avg=float(np.mean([s.mean() for s in es])), loss_worst=max(float(s.max()) for s in es), moves=float(np.mean([(r.moves.iloc[-1] - r.moves.iloc[0]) / 9.9 for r in L])), planned_24=closings(L), planned_72=n(dict(delay=72)), owed_80_5_72h=n(dict(hair=.8, mm=.05, delay=72)), harsh=closings(H72), fifty_two_72h=n(dict(hair=.5, mm=.02, delay=72)))
save("marks", o)
for k, v in o.items():
    print("==", k)
    if isinstance(v, dict): [print("  ", a, dd.clean(b_)) for a, b_ in v.items()]
