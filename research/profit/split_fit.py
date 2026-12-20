"""Per-asset models vs the pooled v1, trained on the first half and tested on the untouched second half. Read-only."""
import json, sys, subprocess, pathlib, random
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R))
from paper import unified_learn as L
j = json.loads(subprocess.check_output(["git", "-C", str(R), "show", "origin/main:paper/validation/gates/opportunities.json"]))
rows = sorted([r for r in j["items"].values() if r.get("trade") and r["trade"].get("net_pct") is not None], key=lambda r: r["made"])
mid = rows[len(rows) // 2]["made"]; tr, te = [r for r in rows if r["made"] < mid], [r for r in rows if r["made"] >= mid]
v = lambda m, r: L.decide(m, L.vector(L.from_journal(r)))[0]
def val(m, sub): d = [v(m, r) for r in sub]; t = [r["trade"]["net_pct"] for r, x in zip(sub, d) if x]; return {"n": len(sub), "traded": len(t), "mean_traded": round(sum(t) / len(t), 3) if t else None, "per_forecast": round(sum(t) / len(sub), 3)}
out = {}
pooled = L.fit(tr, "pooled")
out["pooled weights"] = {f: w for f, w in zip(pooled["features"], pooled["weights"]) if w}; out["pooled intercept"] = pooled["intercept"]
for a in ("Bitcoin", "Gold"):
    m = L.fit([r for r in tr if r["asset"] == a], a)
    sub = [r for r in te if r["asset"] == a]
    out[a] = {"own weights": {f: w for f, w in zip(m["features"], m["weights"]) if w}, "own intercept": m["intercept"], "fitted_intercept": m["fitted_intercept"],
              "test: own model": val(m, sub), "test: pooled model": val(pooled, sub), "test: take all": val({**pooled, "weights": [0.0] * 10, "intercept": 1.0}, sub)}
print(json.dumps(out, indent=1))
