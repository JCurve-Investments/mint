from led import *
import json
WIN = {"2020": dict(start="2020-01-01", end="2025-06-27"), "2016": dict(start="2016-01-01", end="2025-07-01")}
R = dict(waterfall={}, structures={}, after={})
# ---------------- 1. waterfall
def waterfall():
    free = dict(pf=0., ps=0., cf=0., cs=0., gs=0., gy=0., fs=0., pair=False, reset="D", tbg=1., tbb=1., less=0.)
    LAY = [("no costs, all idle cash at T-bill", {}), ("idle cash drag", dict(tbb=0., less=.0025)), ("exchange and broker fees", dict(pf=.0005, gs=.0002)), ("spread and slippage", dict(ps=.0004, gs=.0005)), ("funding paid on the trend", dict(fs=LOW)), ("funding received on the pair", dict(pair=True, pairmult=0.)), ("pair upkeep: coin and perpetual trades", dict(pairmult=1., cf=.008, cs=.0005)), ("gold fund fee", dict(gy=.004)), ("orders one hour late", dict(delay=1)), ("monthly, not free daily, resets", dict(reset="M"))]
    LAYT = ("IN-VDA", "IN-SPEC", "NET30", "NET20", "NET15")
    for w, dts in WIN.items():
        kw = dict(free); O = []; prev = None; pr = None
        for nm, ch in LAY:
            kw |= ch; r = run(**dts, **kw); O.append(dict(layer=nm, cagr=r["cagr"], step=None if prev is None else r["cagr"] - prev, dollars_10k=r["end"] - 10000, step_dollars_10k=None if pr is None else r["end"] - pr["end"], err=None if pr is None else diff(r, pr, "r")["se"])); prev = r["cagr"]; pr = r
        f = pr; S = {}
        for cap in (1000., 10000., 100000.):
            for lab, lot in (("small lot $11", 11.), ("large lot $107", 107.)):
                k2 = kw | dict(cap0=cap, lotp=lot, lotc=11., lotg=65., gmin=.35); r = run(**dts, **k2); S[f"{cap:.0f} {lab}"] = dict(cagr=r["cagr"], step=r["cagr"] - f["cagr"], profit=r["end"] - cap, vol=r["vol"], risk_against_no_minimum=r["vol"] / f["vol"], orders=r["orders_btc"], err=diff(r, f, "r")["se"], **{"after " + t: (lambda q: dict(cagr=q["cagr"], profit=q["end"] - cap, tax=q["items"]["tax"]))(after(t, **dts, **k2)) for t in LAYT})
        R["waterfall"][w] = dict(layers=O, sizes=S, base=run(**dts)["cagr"])
        print(w); [print("  %-42s %6.2f %s $%7.0f" % (o["layer"], o["cagr"], "" if o["step"] is None else "%+.2f (%.2f)" % (o["step"], o["err"]), o["dollars_10k"])) for o in O]; [print("  ", k, {a: (round(b, 2) if isinstance(b, float) else round(b["cagr"], 1)) for a, b in v.items()}) for k, v in S.items()]
# ---------------- 2 and 3. structures x tax cases
P = dict(pair=False); PT = dict(pair=False, tbb=1.)
ST = {"BASE entry-level, Kraken type": {}, "venue: Binance type (.10% coins)": dict(cf=.001), "venue: Binance type with its full funding": dict(cf=.001, fs=1.), "venue: Deribit type (.05% coins, .035% perp)": dict(cf=.0005, pf=.00035), "venue: Coinbase type (.60% coins)": dict(cf=.006), "venue: India with GST, Indian gold fund": dict(cf=.0059, pf=.00059, gs=.0012, gy=.008),
 "pair: coin orders rest": dict(cf=.0043, cs=0., pairbad=.00109), "pair: dropped": P, "pair: dropped, idle cash in T-bills": PT, "resets: none": dict(reset=None), "resets: quarterly": dict(reset="Q"), "resets: daily": dict(reset="D"), "resets: 5-point band": dict(reset=.05),
 "gold: fund at .10% a year": dict(gy=.001), "gold: futures": dict(gold="fut"), "gold: token": dict(gold="token", tok=.0045), "Bitcoin trend in coins at .80%": PT | dict(btc="coin"), "Bitcoin trend in coins at .10%": PT | dict(btc="coin", cf=.001), "Bitcoin trend in a spot fund (as if)": PT | dict(btc="etf"), "Bitcoin trend in a spot fund, gold fund .10%": PT | dict(btc="etf", gy=.001), "Bitcoin trend in a spot fund, no resets": PT | dict(btc="etf", gy=.001, reset=None)}
from freq import book
def wide(b): return pd.DataFrame({h: book(h, 24, 30, b)[0].reindex(IDX) for h in (0, 6, 12, 18)}).ffill().fillna(0)
x = wide(.2); print("own rebuild of the trend against the engine: largest gap", float((x - WB)["2016":].abs().max().max()))
ST |= {"trend band .3": dict(W=wide(.3)), "trend band .4": dict(W=wide(.4)), "dated futures (from Aug 2020)": PT | dict(btc="dfut")}
ALL = ["ZERO", "IN-VDA", "IN-SPEC", "IN-BUS", "IN-CO", "NET15", "NET20", "NET30"]
def score(nm, S):
    o = {}
    for w, dts in WIN.items():
        d = dict(dts)
        if S.get("btc") == "dfut":
            if w == "2016": continue
            d["start"] = "2020-08-01"
        b = run(**d); k = scale(b["vol"], **d, **S); r = run(**d, **S, k=k); b2 = run(**d, mult=2.); r2 = run(**d, **S, k=k, mult=2.); q = diff(r, b, "r"); o[w] = dict(k=k, maxexp=r["maxexp"], before=r["cagr"], base=b["cagr"], gain=q, gain_double=diff(r2, b2, "r")["est"], dd=r["dd"], sharpe=r["sharpe"], orders=r["orders_btc"], turn=r["turn"], tax={})
        for t in ALL:
            bb = after(t, **d); a = after(t, **d, **S, k=k); z = diff(a, bb); z["cagr"] = a["cagr"]; z["base"] = bb["cagr"]; z["end"] = a["end"]; z["tax"] = a["items"]["tax"]; o[w]["tax"][t] = z
        o[w]["tax"]["IN-CO paid out"] = dict(cagr=deferred(dict(end=a["end"] if 0 else after("IN-CO", **d, **S, k=k)["end"], years=r["years"]), .312))
        for t, v in (("DEFER13", .13), ("DEFER30", .30)): o[w]["tax"][t] = dict(cagr=deferred(r, v))
    return o
if __name__ == "__main__":
    waterfall()
    for nm, S in ST.items():
        o = R["structures"][nm] = score(nm, S); v = o["2020"]; print("%-46s k %.2f exp %.2f pre %.1f gain %+.2f(%.2f) x2 %+.2f 2016 %s |" % (nm, v["k"], v["maxexp"], v["before"], v["gain"]["est"], v["gain"]["se"], v["gain_double"], "%+.2f(%.2f)" % (o["2016"]["gain"]["est"], o["2016"]["gain"]["se"]) if "2016" in o else "-"), " ".join(f"{t} {q['cagr']:.1f}" + (f"({q['est']:+.1f}±{q['se']:.1f})" if "est" in q and t != "ZERO" else "") for t, q in v["tax"].items() if t != "ZERO"), flush=True)
    json.dump(R, open("/tmp/work/taxcost/main.json", "w"), default=float)
