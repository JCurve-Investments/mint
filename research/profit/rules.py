"""Why is the Unified Model losing, and which simple, explainable rules would have made money? Read-only.
Data: every MINT forecast in the gate journal (paper/validation/gates/opportunities.json on main, 17 Nov - 19 Dec 2026) with the
standard trade's outcome (entry 60 s after the forecast, target = forecast move, stop = max(target, 1 sigma), exit at window end).
FADE = the mirrored trade (target and stop swap, so it exits at the same moment): net = -gross - cost. Costs 0.18% round trip."""
import json, random, sys, subprocess, pathlib
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R))
from paper import unified_learn as L
C = 0.18
j = json.loads(subprocess.check_output(["git", "-C", str(R), "show", "origin/main:paper/validation/gates/opportunities.json"]))
rows = sorted([r for r in j["items"].values() if r.get("trade") and r["trade"].get("net_pct") is not None], key=lambda r: r["made"])
ep = L.episodes(rows)
for r in rows:
    t = r["trade"]; r["ep"] = ep[r["id"]]; r["g"] = t["gross_pct"]; r["fol"] = t["net_pct"]; r["fade"] = -t["gross_pct"] - C
    r["end"] = t["move_to_window_end_pct"] - C                      # follow, no stop or target: hold to window end
    tr = r["features"]["trend_24h_pct"] or 0.0; r["agree"] = (tr > 0) == (r["direction"] == "up")
    r["fresh"] = (r["features"]["news_age_min"] or 0) <= 60
RULES = {
    "follow MINT": lambda r: r["fol"],
    "fade MINT": lambda r: r["fade"],
    "follow, hold to window end": lambda r: r["end"],
    "24 h trend direction": lambda r: r["fol"] if r["agree"] else r["fade"],
    "MINT only when it agrees with 24 h trend": lambda r: r["fol"] if r["agree"] else None,
    "MINT only when it fights the 24 h trend": lambda r: r["fol"] if not r["agree"] else None,
    "MINT, fresh news only (<=60 min)": lambda r: r["fol"] if r["fresh"] else None,
    "always down": lambda r: r["fol"] if r["direction"] == "down" else r["fade"],
    "always up": lambda r: r["fol"] if r["direction"] == "up" else r["fade"],
}
def boot(v, eps, seed=1, B=2000):
    g = {}
    for x, e in zip(v, eps): g.setdefault(e, []).append(x)
    ks, rng, out = list(g), random.Random(seed), []
    for _ in range(B):
        s = [x for k in rng.choices(ks, k=len(ks)) for x in g[k]]; out.append(sum(s) / len(s))
    out.sort(); return round(out[int(.025 * B)], 3), round(out[int(.975 * B) - 1], 3)
def stat(sub, f):
    pr = [(f(r), r["ep"]) for r in sub]; pr = [(v, e) for v, e in pr if v is not None]
    if len(pr) < 5: return {"n": len(pr)}
    v = [a for a, _ in pr]
    return {"n": len(v), "eps": len({e for _, e in pr}), "mean": round(sum(v) / len(v), 3), "win": round(sum(x > 0 for x in v) / len(v), 2), "ci95": boot(v, [e for _, e in pr])}
mid = rows[len(rows) // 2]["made"]
out = {"forecasts": len(rows), "from": rows[0]["made"][:16], "to": rows[-1]["made"][:16], "split_at": mid[:16], "rules": {}}
for name, f in RULES.items():
    o = {}
    for a in ("Bitcoin", "Gold"):
        sub = [r for r in rows if r["asset"] == a]
        o[a] = {"all": stat(sub, f), "1st half": stat([r for r in sub if r["made"] < mid], f), "2nd half": stat([r for r in sub if r["made"] >= mid], f)}
    out["rules"][name] = o
# direction accuracy and payoff shape of MINT's forecasts
for a in ("Bitcoin", "Gold"):
    sub = [r for r in rows if r["asset"] == a]
    out[f"shape_{a}"] = {"right_by_window_end": round(sum(r["trade"]["move_to_window_end_pct"] > 0 for r in sub) / len(sub), 3),
        "target_hits": sum(r["trade"]["exit_reason"] == "target" for r in sub), "stops": sum(r["trade"]["exit_reason"] == "stop" for r in sub),
        "time_exits": sum(r["trade"]["exit_reason"] not in ("target", "stop") for r in sub),
        "mean_target_pct": round(sum(r["trade"]["target_pct"] for r in sub) / len(sub), 3), "mean_stop_pct": round(sum(r["trade"]["stop_pct"] for r in sub) / len(sub), 3),
        "mean_gross_pct": round(sum(r["g"] for r in sub) / len(sub), 3), "down_share": round(sum(r["direction"] == "down" for r in sub) / len(sub), 2),
        "price_change_pct": round((sub[-1]["trade"]["entry"] / sub[0]["trade"]["entry"] - 1) * 100, 1)}
print(json.dumps(out, indent=1))

# ---- combinations suggested above (chosen after seeing both halves, so they still need a forward test)
COMBO = {
    "reversal calls (fight 24 h trend)": lambda r: r["fol"] if not r["agree"] else None,
    "reversal calls, hold to window end": lambda r: r["end"] if not r["agree"] else None,
    "fresh news, hold to window end": lambda r: r["end"] if r["fresh"] else None,
    "fresh reversal calls": lambda r: r["fol"] if (r["fresh"] and not r["agree"]) else None,
    "fresh reversal calls, hold to window end": lambda r: r["end"] if (r["fresh"] and not r["agree"]) else None,
}
out2 = {}
for name, f in COMBO.items():
    out2[name] = {a: {h: stat([r for r in rows if r["asset"] == a and (h == "all" or (r["made"] < mid) == (h == "1st half"))], f) for h in ("all", "1st half", "2nd half")} for a in ("Bitcoin", "Gold")}
    both = rows
    out2[name]["both assets"] = {h: stat([r for r in both if (h == "all" or (r["made"] < mid) == (h == "1st half"))], f) for h in ("all", "1st half", "2nd half")}
json.dump({"main": out, "combos": out2}, open(R / "research/profit/rules_all.json", "w"), indent=1)
for k, v in out2.items():
    for a, s in v.items():
        print(f"{k[:40]:40} {a:11}", *[f"{h}: n{s[h].get('n')} {s[h].get('mean')} {s[h].get('ci95','')}" for h in ("all", "1st half", "2nd half")])
