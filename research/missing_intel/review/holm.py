#!/usr/bin/env python3
"""Campaign Holm over every registered confirmatory p-value (read from the tracks' JSON)."""
import json, os
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); J = lambda p: json.load(open(os.path.join(B, p)))
P = {}
for a, d in J("math/out/ev_rule.json").items():
    for k, v in d["tests"].items(): P[k.split()[0]] = v["p_one_sided"]
for k, v in J("why_moved/out/results.json")["tests"].items(): P[k] = v["p"]
for k, v in J("missing_info/results.json")["raw_p"].items(): P[k] = v
for k, v in J("decision/results.json")["confirmatory"].items(): P[k] = v["p_raw_one_sided"]
s = sorted(P.items(), key=lambda x: x[1]); m = 0; n = len(s); print("n tests", n)
for i, (k, p) in enumerate(s): m = max(m, min(1, (n - i) * p)); print(f"{k:4} raw {p:.4f} mult {n-i:2} Holm {m:.4f}")
