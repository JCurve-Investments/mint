"""After looking: do the rejections survive when Bitcoin's early years (few blocks, wild prices) get twice their error, or are left out?"""
from read import *
import read; O = {}
def alt(c, k):
    f0 = read.predict; read.predict = lambda C, t, ob=(): f0(C, t, [(x, e * (k if (t == "coins" and i == 0 and len(ob) == 2) else 1)) for i, (x, e) in enumerate(ob)]); r = model(c)["points"]; read.predict = f0; return r["est"], r["se"], r["upper95"], status.shrink(r["est"], r["se"])[2]
for c in ("TM-BTCOTH", "SLOW-DRIFT"): O[c] = {nm: alt(c, k) for nm, k in (("as planned", 1), ("error a quarter larger", 1.25), ("error doubled", 2), ("left out", 1e3))}; print(c, {k: [round(x, 3) for x in v] for k, v in O[c].items()}, flush=True)
Z2 = pickle.load(open(f"{WD}/C_alloc.pkl", "rb"))
for c, old, own in (("RISK-SPLIT", (.00263, .02376), (-1.88913, 2.30855)), ("TM-BANDIT", (-.04838, .02921), (-2.20374, 1.68478))):
    k = klass(draws(Z2[c, "coins", 1], 252)); q = draws(Z2[c, "BTC0", 1], 252); O[c] = {}
    for nm, m in (("as planned", 1), ("error a quarter larger", 1.25), ("error doubled", 2), ("left out", 1e3)): x, _ = predict({"coins": k, "old pairs": dict(mean=old[0], se=old[1])}, "coins", [(float(q[0][0]), m * float(np.nanstd(q[1]))), (own[0] / 14, own[1] / 14)]); s = summ(14 * x); O[c][nm] = s["est"], s["se"], s["upper95"], status.shrink(s["est"], s["se"])[2]
    print(c, {k: [round(x, 3) for x in v] for k, v in O[c].items()})
json.dump(O, open(f"{WD}/sens.json", "w"), indent=1)
