"""How much history does each HYB-1 clue have? Counts only, no outcomes."""
import csv, os, sys, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "sim")); sys.path.insert(0, os.path.join(HERE, "..", "v1"))
import fast as F, sim, hybrid as Hy
R = []
for a in ("btc", "gold"):
    D = sim.Data(a); X, _ = Hy.features(D); k = np.flatnonzero(D.decide); days = [D.days[i] for i in k]
    for n, (g, v) in X.items():
        v = np.asarray(v, float)[k]; f = np.isfinite(v); nz = f & (v != 0); w = np.flatnonzero(f)
        c500 = np.flatnonzero((np.cumsum(f) >= 500) & (np.cumsum(nz) >= 100))
        R.append((a, n, g, int(f.sum()), int(nz.sum()), days[w[0]] if len(w) else "", days[w[-1]] if len(w) else "", days[c500[0]] if len(c500) else "never", len(np.unique(v[f]))))
R.sort(key=lambda r: (r[0], str(r[7]) , r[3]))
with open(f"{HERE}/coverage.csv", "w") as h: w = csv.writer(h); w.writerow("asset clue group days_with_value days_nonzero first last testable_from distinct".split()); w.writerows(R)
for r in R: print(*r)
