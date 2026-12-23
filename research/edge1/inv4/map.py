"""Signal strength x cost map at measured costs. usage: map.py   (reads out/exam.json for the measured costs)"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "intel1"))
import perfect as Pf
from perfect import *
def f(rho, c, N, H=5, sd=.012, yr=252): B_ = N / (1 + .05 * (N - 1)); ir = (rho - 1.128 * c / (sd * H ** .5)) * (B_ * yr / H) ** .5; return 10 * ir                     # profit.py's formula
E = json.load(open("out/exam.json")); C = E["chosen"]["finalist"]; S = E["sizes_and_venues_whole_H"]; cost = {"assumed today 10.0": 10.}
for v in ("deribit", "kraken"):
    for n in ("1 immediate", "2 patient 30m", C): cost[f"{v}, {n} {S[f'{v}, 0.1 BTC'][n]['cost']:.2f}"] = S[f"{v}, 0.1 BTC"][n]["cost"]
cost["free 0"] = 0.; O = dict(costs_hp=cost, formula_bitcoin_and_gold={r: {k: f(r, c / 1e4, 2, 5, .02, 300) for k, c in cost.items()} for r in (.014, .017, .03, .05, .1)}, formula_21_futures={r: {f"{c} hp": f(r, c / 1e4, 21) for c in (4., 3., 2., 1.)} for r in (.014, .017, .03, .05, .1)}, break_even_link_formula={"Bitcoin " + k: 1.128 * c / 1e4 / (.02 * 5 ** .5) for k, c in cost.items()}, book={})
for k, c in cost.items():
    B = Bench("btc"); B.cost = c / 1e4; B.b = bk(B.r, (B.on * B.size)[None], B.on, B.cost, .1)[0]; B.sd = B.b[B.k].std(); y = y_ahead(B.c, B.v, 5); z = nrank(np.where(B.k, y, np.nan)); q = curve(B, z, 5, "own"); O["book"][k] = dict(plain_per_year=100 * B.A * B.b[B.k].mean(), gain_by_link={r: v[0] for r, v in q.items() if r <= .2}, own_link_targets=targets(q)); print(k, O["book"][k]["plain_per_year"], O["book"][k]["own_link_targets"], flush=True)
json.dump(O, open("out/map.json", "w"), indent=1, default=lambda v: round(float(v), 4))
