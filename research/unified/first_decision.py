"""Investigate the Unified Model's first live decision (18 Dec 14:13 UTC, short Bitcoin, expected +0.065%).
Read-only. Uses the 291-forecast history the v1 weights were fitted on (research/gates/history_opportunities.json)."""
import json, math, random, statistics as st, sys, pathlib
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R))
from paper import unified_learn as L
from paper.util import parse_time

h = json.load(open(R / "research/gates/history_opportunities.json")); rows = h["items"] if "items" in h else h
rows = sorted([r for r in (rows.values() if isinstance(rows, dict) else rows) if r.get("trade") and r["trade"].get("net_pct") is not None], key=lambda r: r["made"])
model = json.load(open(R / "paper/unified_model.json")); v1 = model["models"][model["initial"]]
X = [L.vector(L.from_journal(r)) for r in rows]; y = [r["trade"]["net_pct"] for r in rows]; ep = L.episodes(rows)
first = {"news_age_min": 294.4, "done_fraction": 0.499, "forecast_vs_noise": 0.55, "probability": 0.57, "sources": 1, "trend_with_side": 1.306,
         "alerted": True, "relevant": True, "asset": "Bitcoin", "direction": "down"}
x1 = L.vector(first); out = {"n": len(rows), "episodes": len(set(ep.values()))}
mean = lambda v: round(sum(v) / len(v), 3) if v else None

# 1 market drift over the training window (entry prices of the standard trades)
for a in ("Bitcoin", "Gold"):
    e = [r for r in rows if r["asset"] == a]
    out[f"drift_{a}"] = {"from": e[0]["trade"]["entry"], "to": e[-1]["trade"]["entry"], "pct": round((e[-1]["trade"]["entry"] / e[0]["trade"]["entry"] - 1) * 100, 1)}

# 2 outcome by asset x direction x half
mid = rows[len(rows) // 2]["made"]
tab = {}
for r, yy in zip(rows, y):
    for half in ("all", "1st" if r["made"] < mid else "2nd"):
        tab.setdefault(f"{r['asset']}|{r['direction']}|{half}", []).append(yy)
out["asset_direction"] = {k: {"n": len(v), "mean_net_pct": mean(v), "win": round(sum(1 for z in v if z > 0) / len(v), 2)} for k, v in sorted(tab.items())}

# 3 weight stability: refit per half and per calendar week block (raw fitted weights, standardised units)
def raw_fit(idx, alpha=1000.0):
    mu, sd = L._stats([X[i] for i in idx]); b0, w = L._ridge([X[i] for i in idx], [y[i] for i in idx], alpha, mu, sd)
    return b0, w, mu, sd
stab = {}
blocks = {"1st half": [i for i, r in enumerate(rows) if r["made"] < mid], "2nd half": [i for i, r in enumerate(rows) if r["made"] >= mid]}
for i, r in enumerate(rows):
    blocks.setdefault("week " + parse_time(r["made"]).strftime("%V"), []).append(i)
for name, idx in blocks.items():
    if len(idx) < 25: continue
    b0, w, _, _ = raw_fit(idx)
    stab[name] = {"n": len(idx), "intercept": round(b0, 3), **{f: round(wi, 3) for f, wi in zip(L.FEATURES, w)}}
out["weight_stability"] = stab

# 4 uncertainty of the first decision's expected profit (episode bootstrap of the full fit, same alpha as v1)
groups = {}
for i, r in enumerate(rows): groups.setdefault(ep[r["id"]], []).append(i)
keys, rng, preds, preds_z = list(groups), random.Random(7), [], []
mu, sd = L._stats(X)
for _ in range(400):
    ii = [i for k in rng.choices(keys, k=len(keys)) for i in groups[k]]
    b0, w = L._ridge([X[i] for i in ii], [y[i] for i in ii], v1["ridge_alpha"], mu, sd)
    preds.append(b0 + sum(wi * (xi - m) / s for wi, xi, m, s in zip(w, x1, mu, sd)))
    preds_z.append(sum(wi * (xi - m) / s for wi, xi, m, s in zip(w, x1, mu, sd)))   # same, intercept forced to 0 as live v1
q = lambda v, p: round(sorted(v)[int(p * (len(v) - 1))], 3)
out["first_decision"] = {"live_expected_pct": L.predict(v1, x1)[0], "live_contrib": L.predict(v1, x1)[1],
    "with_intercept": {"mean": mean(preds), "p05": q(preds, .05), "p95": q(preds, .95), "prob_above_0": round(sum(p > 0 for p in preds) / len(preds), 2)},
    "intercept_zero": {"mean": mean(preds_z), "p05": q(preds_z, .05), "p95": q(preds_z, .95), "prob_above_0": round(sum(p > 0 for p in preds_z) / len(preds_z), 2)}}
# similar past forecasts: Bitcoin, news > 2 h old, done >= 0.3
sim = [yy for r, xx, yy in zip(rows, X, y) if r["asset"] == "Bitcoin" and xx[0] >= math.log1p(120) and xx[1] >= 0.3]
out["similar_past"] = {"n": len(sim), "mean_net_pct": mean(sim), "win": round(sum(z > 0 for z in sim) / len(sim), 2) if sim else None}

# 5 news age: alone vs given 'move already done'
age = [xx[0] for xx in X]; done = [xx[1] for xx in X]
corr = lambda a, b: st.correlation(a, b)
out["news_age"] = {"corr_age_outcome": round(corr(age, y), 3), "corr_done_outcome": round(corr(done, y), 3), "corr_age_done": round(corr(age, done), 3),
    "old_gt_2h": {"n": sum(a >= math.log1p(120) for a in age), "mean": mean([yy for a, yy in zip(age, y) if a >= math.log1p(120)])},
    "fresh_le_1h": {"n": sum(a <= math.log1p(60) for a in age), "mean": mean([yy for a, yy in zip(age, y) if a <= math.log1p(60)])}}

# 6 walk-forward calibration: refit weekly on the past only, predict the next week (live rule: zero weights without evidence)
wf, cut = [], sorted({parse_time(r["made"]).strftime("%Y-%m-%d") for r in rows})
starts = [d for d in cut if d >= "2026-12-01"][::7] + ["9999"]
for a, b in zip(starts, starts[1:]):
    tr = [r for r in rows if r["made"][:10] < a]; te = [(r, yy) for r, yy in zip(rows, y) if a <= r["made"][:10] < b]
    if len(tr) < 60 or not te: continue
    m = L.fit(tr, "wf")
    wf += [(L.predict(m, L.vector(L.from_journal(r)))[0], yy) for r, yy in te]
if wf:
    tr_ = [t for t in wf if t[0] > 0]; nt = [t for t in wf if t[0] <= 0]
    out["walk_forward"] = {"n": len(wf), "traded": len(tr_), "traded_mean": mean([t[1] for t in tr_]), "skipped_mean": mean([t[1] for t in nt]),
        "mean_predicted_traded": mean([t[0] for t in tr_]), "corr_pred_actual": round(corr([t[0] for t in wf], [t[1] for t in wf]), 3) if len(wf) > 2 else None}

# 7 interactions: add one product term at a time, episode bootstrap CI of its weight
pairs = [("gold", "short"), ("log_news_age", "done_fraction"), ("forecast_vs_noise", "done_fraction"), ("sources", "alerted"), ("log_news_age", "gold"), ("trend_with_side", "short")]
inter = {}
for a_, b_ in pairs:
    ia, ib = L.FEATURES.index(a_), L.FEATURES.index(b_)
    XX = [xx + [xx[ia] * xx[ib]] for xx in X]; m2, s2 = L._stats(XX)
    _, w = L._ridge(XX, y, 100.0, m2, s2); B = []
    for _ in range(200):
        ii = [i for k in rng.choices(keys, k=len(keys)) for i in groups[k]]
        B.append(L._ridge([XX[i] for i in ii], [y[i] for i in ii], 100.0, m2, s2)[1][-1])
    inter[f"{a_} x {b_}"] = {"weight": round(w[-1], 3), "ci90": [q(B, .05), q(B, .95)], "share_boot_above_0": round(sum(b > 0 for b in B) / len(B), 2)}
out["interactions"] = inter
print(json.dumps(out, indent=1))
