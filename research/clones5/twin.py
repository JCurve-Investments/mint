"""Amendment 2: finalists against a clue-free twin that resizes on the same days. Final worlds (already opened). usage: twin.py news|combined"""
import sys, json, numpy as np, run5, worlds5 as W, clones as C
f = sys.argv[1]; nm = dict(news="N9", combined="C5")[f]; A = 365 ** .5; O = {}
for kind in W.KINDS[f]:
    G, T = [], []
    for c in range(5):
        w = W.world(kind + (":combined" if f == "combined" and kind in ("relation vanishes", "nothing") else ""), 200, 990001 + c); r = w["r"]; on = C.trend(r); size = np.nan_to_num(np.minimum(.4 / (C.vol(r) * A + 1e-9), 1.)); m = getattr(C, f)(nm, r, w["X"], on, size).astype(float); a = (.85, .001, .03 / 365); g, t = run5.gain(C.twin(r, on, size, m, *a), C.book(r, on, size, m, *a)[0]); G.append(g); T.append(t)
    g, t = np.concatenate(G), np.concatenate(T); O[kind] = dict(gain=float(g.mean()), accepts=float((t > 1.64).mean()))
json.dump(O, open(f"out/twin_{f}.json", "w"), indent=1); print(nm, {k: [round(x, 2) for x in v.values()] for k, v in O.items()})
