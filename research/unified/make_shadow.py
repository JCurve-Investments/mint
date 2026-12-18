"""Freeze the challenger models for portfolio U (run once, 18 Dec 2026). They are scored prospectively on forecasts made
after they were frozen; the live model is never changed by this file. Output: paper/unified_shadow.json"""
import json, math, random, sys, pathlib
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R))
from paper import unified_learn as L
from paper.util import parse_time, iso, utcnow

h = json.load(open(R / "research/gates/history_opportunities.json")); rows = h["items"] if "items" in h else h
rows = sorted([r for r in (rows.values() if isinstance(rows, dict) else rows) if r.get("trade") and r["trade"].get("net_pct") is not None], key=lambda r: r["made"])
m = json.load(open(R / "paper/unified_model.json")); v1 = m["models"][m["initial"]]
X = [L.vector(L.from_journal(r)) for r in rows]; y = [r["trade"]["net_pct"] for r in rows]; ep = L.episodes(rows)
mu, sd, a = v1["mu"], v1["sd"], v1["ridge_alpha"]
groups = {}
for i, r in enumerate(rows): groups.setdefault(ep[r["id"]], []).append(i)
keys, rng = list(groups), random.Random(11)

def wridge(idx, wt, alpha):
    """Weighted ridge on standardised features with an unpenalised intercept."""
    Z = [[1.0] + [(X[i][j] - mu[j]) / sd[j] for j in range(len(mu))] for i in idx]; k = len(mu) + 1
    A = [[sum(wt[n] * Z[n][p] * Z[n][q] for n in range(len(idx))) + (alpha if p == q and p > 0 else 0.0) for q in range(k)] for p in range(k)]
    b = [sum(wt[n] * Z[n][p] * y[i] for n, i in enumerate(idx)) for p in range(k)]
    s = L._solve(A, b); return s[0], s[1:]

boot = []
for _ in range(200):
    ii = [i for k in rng.choices(keys, k=len(keys)) for i in groups[k]]
    b0, w = L._ridge([X[i] for i in ii], [y[i] for i in ii], a, mu, sd); boot.append([round(v, 5) for v in w])
t_end = parse_time(rows[-1]["made"]).timestamp(); HL = 14.0
rec = [0.5 ** ((t_end - parse_time(r["made"]).timestamp()) / 86400 / HL) for r in rows]
idx = list(range(len(rows))); b0, w = wridge(idx, rec, a); B, B0 = [], []
for _ in range(200):
    ii = [i for k in rng.choices(keys, k=len(keys)) for i in groups[k]]
    bb0, bw = wridge(ii, [rec[i] for i in ii], a); B.append(bw); B0.append(bb0)
q = lambda v: (sorted(v)[5], sorted(v)[194])
ci = [q([b[j] for b in B]) for j in range(len(mu))]; ci0 = q(B0)
p2 = {"version": "P2-recency", "features": L.FEATURES, "mu": mu, "sd": sd, "ridge_alpha": a, "margin_pct": 0.0, "half_life_days": HL,
      "weights": [round(wi, 4) if (lo > 0 or hi < 0) else 0.0 for wi, (lo, hi) in zip(w, ci)], "intercept": round(b0, 4) if (ci0[0] > 0 or ci0[1] < 0) else 0.0,
      "fitted_weights": [round(v, 4) for v in w], "fitted_intercept": round(b0, 4), "ci95": {f: [round(lo, 4), round(hi, 4)] for f, (lo, hi) in zip(L.FEATURES, ci)}}
out = {"note": "Frozen challengers for portfolio U. Scored only on forecasts made after frozen_at, against the live model on the same forecasts. "
               "Reported by paper/unified_review.py; never traded and never adopted without validation on unseen data and the owner's approval.",
       "frozen_at": iso(utcnow()), "trained_on": v1["trained_on"],
       "challengers": {
         "P1-confident": {"what": "Same weights as v1, but trade only when at least 80% of 200 bootstrap refits also expect a profit (prediction uncertainty).",
                          "base": m["initial"], "min_confidence": 0.8, "boot_weights": boot},
         "P2-recency": {"what": "Refit with recent forecasts counting more (14-day half-life), so a fading market regime fades from the weights.", "model": p2},
         "P3-fresh": {"what": "v1, but only on news at most 60 minutes old.", "base": m["initial"], "max_news_age_min": 60},
         "ALL": {"what": "Baseline: take every forecast."}}}
json.dump(out, open(R / "paper/unified_shadow.json", "w"), separators=(",", ":"))
print("P2 weights", dict(zip(L.FEATURES, p2["weights"])), "intercept", p2["intercept"], "fitted", p2["fitted_intercept"])
