from led import *
from slow import rule
import json, main as M
O = {}
# same trades, only the legal form differs: a spot fund that could trade at any hour with the perpetual's costs
P = dict(pair=False, tbb=1.); O["same trades, legal form only"] = {}
for t in ("IN-VDA", "IN-SPEC", "NET30"):
    a = after(t, btc="etf", etf=.0009, etfy=0., free=True, fs=0., **P); b = after(t, fs=0., **P); O["same trades, legal form only"][t] = dict(fund=a["cagr"], perp=b["cagr"], diff=diff(a, b), before=(run(btc="etf", etf=.0009, etfy=0., free=True, fs=0., **P)["cagr"], run(fs=0., **P)["cagr"]))
W2 = rule((30,), .2, 0); O["own trend rebuild against engine"] = M.score("x", dict(W=W2)); 
O["low-cost combination, chosen after looking"] = M.score("x", dict(cf=.0005, pf=.00035, gy=.001))
O["band .3 against own band .2"] = {}
for w, d in M.WIN.items():
    for bnd in (.25, .3, .35, .4): b = run(**d, W=W2); X = rule((30,), bnd, 0); r = run(**d, W=X, k=scale(b["vol"], **d, W=X)); O["band .3 against own band .2"][f"{w} {bnd}"] = diff(r, b, "r")
# where the strict tax comes from
r = after("IN-VDA"); s = 0; O["strict case, base"] = dict(items=r["items"]); 
for nm, kw in (("base", {}), ("no pair", P), ("fund", P | dict(btc="etf", gy=.001))):
    q = after("IN-VDA", **kw); z = run(**kw); O["strict " + nm] = dict(tax=q["items"]["tax"], profit_before=sum(v for k, v in q["items"].items() if k != "tax"), end=q["end"], share=q["items"]["tax"] / sum(v for k, v in q["items"].items() if k != "tax"), paid=[(str(a)[:10], x, e) for a, x, e in q["paid"]])
# strict tax by tax year of the present rule if perp gains net within the year only
json.dump(O, open("/tmp/work/taxcost/extra.json", "w"), default=float)
for k, v in O.items(): print(k, json.dumps(v, default=lambda x: round(float(x), 2))[:1500])
