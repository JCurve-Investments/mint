"""Which part of version 1 helps or hurts? Design worlds (seed 11) and real history. Low-funding setting throughout. Descriptive."""
import json, os, sys, datetime as dt
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final as Z
V, F = Z.V, Z.F; N, O = V.NEWC, V.OLDC
CF = {"today": ("A0", O), "A0+gold outright": ("A0", O | dict(gold_spot=True)), "A0+book": ("A0", O | dict(book=True)), "A0+cash": ("A0", O | dict(cash=True)), "A0+band.2": ("A0", O | dict(band=.2)), "A0+cap": ("A0", O | dict(cap=.9)),
      "A0+B(band.1)+cap": ("A0", N | dict(band=.1)), "A0+B+cap": ("A0", N), "A5 only": ("A5", O), "v1 (A5+B+cap)": ("A5", N), "v1 band.1": ("A5", N | dict(band=.1)), "A9+B(band.1)+cap": ("A9", N | dict(band=.1)), "A5+A3+B(band.1)+cap": ("A5+A3", N | dict(band=.1))}
def d(nm):
    P = V.world(Z.WK["recent"], nm, 3000, 11); return nm, {k: V.stats(V.account(P, r, 2. if nm == "costs x2" else 1., Z.LOW, **c)) for k, (r, c) in CF.items()}
with Pool(4) as p: D = dict(p.imap_unordered(d, V.ECON))
P = {k: v.reshape(1, -1) for k, v in Z.WK["full"].items()}; k0 = next(i for i, x in enumerate(Z.Db.days) if i > 5 and x.weekday() == 0); days = np.array(Z.Db.days[k0:k0 + P["rb"].shape[1]]); out = {}
print(f"{'':22s} mean-med normal  flat | 2020-25 cagr dd | 2015-19 cagr dd")
for k, (r, c) in CF.items():
    x = V.account(P, r, 1., Z.LOW, **c)["acc"][0]; q = []
    for a, b in ((2020, 2025), (2015, 2019)):
        i = np.array([a <= y.year <= b and (y >= dt.date(2015, 7, 1)) for y in days]); q += [100 * (np.prod(1 + x[i]) ** (365 / i.sum()) - 1), 100 * F.maxdd(x[i][None])[0]]
    m = [D[n][k]["median"] for n in V.ECON]; out[k] = dict(mean=np.mean(m), normal=D["as history"][k]["median"], flat=D["flat mean-reverting year"][k]["median"], real=q)
    print(f"{k:22s} {np.mean(m):6.2f} {m[0]:6.1f} {out[k]['flat']:6.1f} | {q[0]:5.1f} {q[1]:6.1f} | {q[2]:5.1f} {q[3]:6.1f}")
json.dump(out, open(f"{Z.HERE}/out/ablate.json", "w"), indent=1, default=float)
