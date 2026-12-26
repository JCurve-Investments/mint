"""The same exits on markets the design never saw (unused and fresh)."""
from giveback import *
import unused, fresh
A = {**unused.load()[0], **fresh.load()}; O = {}; TT = {}
for g, K, base, cash in (("coin", COIN, 15, .03 / 365), ("other", GOLD, 100, 0.)): Z, T = collect([(np.cumprod(1 + s.values.astype(float)), lab(s.index)) for s, h, _ in A.values() if h == g and len(s) > 500], K, base, cash); O["new " + g] = table(Z); TT["new " + g] = tradefacts(T)
old = json.load(open(f"{OUT}/giveback.json"))["cells"]; print(TT)
for k, o in (("new coin", "old coins"), ("new other", "old others")):
    n = sorted((x["p"], c) for c, x in O[k].items()); print(k, "cost", min(x["rate"][0] for x in O[k].values()), max(x["rate"][0] for x in O[k].values()), "break-even", min(x["breakeven"] for x in O[k].values()), max(x["breakeven"] for x in O[k].values()), "cells", len(n), "lowest p", n[:4], "both below .05:", [c for p, c in n if p < .05 and old[o].get(c, {"p": 1})["p"] < .05]); print({c: f"{x['rate'][0]:.2f}<{x['breakeven']:.2f} p{x['p']:.3f} old p{old[o].get(c, {'p': 9})['p']:.2f}" for c, x in O[k].items()})
save("giveback_new", dict(cells=O, trades=TT))
