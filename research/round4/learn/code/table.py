import json, numpy as np, csv
O = json.load(open("../out/map_plan.json")); E = json.load(open("../out/early.json")); R = []; A = O["auc of link"]; F = O["auc formula"]; g_ = np.random.default_rng(1); y_ = g_.standard_normal(400000); e_ = g_.standard_normal(400000)
def au(r): c = r * y_ + (1 - r * r) ** .5 * e_; o = np.empty(len(c)); o[np.argsort(c)] = np.arange(len(c)); h = y_ > 0; return float((o[h].mean() - (h.sum() - 1) / 2) / (~h).sum())
A = {k: round(au(float(k)), 4) for k in A}; print("auc", A, "hit", F)
asks = {"1 day": 365, "5 days": 73, "20 days": 18, "gold 7 days": 52, "gold 20 days": 18, "gold 7 days, futures cost": 52, "both 5 days": 146, "trend persists": 18 * .55, "new trends fail, ev": 13}
def last(y, x, L):                                   # last crossing from below: small wobbles near zero do not count
    i = np.flatnonzero(np.array(y) < L)
    if len(i) == 0: return x[0]
    i = i[-1]
    return None if i == len(y) - 1 else float(np.interp(L, [y[i], y[i + 1]], [x[i], x[i + 1]]))
for k, n in asks.items():
    c = O[k]["curve"]; q = [float(z) for z in c]; g = [c[z]["gain_fall"] for z in c]; ir = [c[z]["ir"] for z in c]; row = {"kind": k, "asked a year": n}
    for L in (1, 2, 5):
        r = last(g, q, L); row[f"link +{L}"] = None if r is None else round(r, 3)
        if r is not None: b = np.interp(r, q, ir); row[f"years +{L}"] = round((2.49 / max(b, 1e-3)) ** 2); row[f"decisions +{L}"] = round((2.49 / max(b, 1e-3)) ** 2 * n); row[f"AUC +{L}"] = round(float(np.interp(r, q, [c[z].get("auc", A[z]) for z in c])), 3); row[f"hit +{L}"] = round(float(np.interp(r, q, [F[z] for z in c])), 3)
    for nm, col, tgt in (("30% own fall", "ret", None), ("12% fall 10", "ret_at10", 12), ("12% fall 5", "ret_at5", 12), ("12% fall 1", "ret_at1", 12), ("30% fall 10", "ret_at10", 30), ("30% fall 5", "ret_at5", 30), ("30% fall 1", "ret_at1", 30)):
        r = last(g, q, 18) if tgt is None else last([c[z][col] for z in c], q, tgt); row[nm] = None if r is None else round(r, 2)
    row["perfect +pts at same swing"] = round(c["1.0"]["gain_swing"], 1); row["perfect +pts at same fall"] = round(c["1.0"]["gain_fall"]); R.append(row); print(row)
w = csv.DictWriter(open("../out/need.csv", "w"), fieldnames=sorted({k for r in R for k in r}, key=lambda z: (z != "kind", z))); w.writeheader(); w.writerows(R)
