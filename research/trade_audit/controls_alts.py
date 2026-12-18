#!/usr/bin/env python3
"""Same exit-rule alternatives replayed on the random-control trades (E random selector, F random entry).
If a rule helps random entries as much as MINT's, the gain is a property of the market path, not of MINT's signal."""
import json, sys, importlib.util, statistics as st
D = sys.argv[1]
spec = importlib.util.spec_from_file_location("a", __file__.replace("controls_alts.py", "audit.py"))
src = open(spec.origin).read().split("rows = []")[0]          # reuse loaders + sim() without running the audit
sys.argv = [sys.argv[0], D]; g = {}; exec(src, g)
out = {}
for grp in "EF":
    tot = {k: [] for k in g["RULES"]}
    for t in (r for r in g["R"] if r.get("type") == "trade" and r["portfolio"].startswith(grp)):
        s = t["side"] if isinstance(t["side"], int) else (1 if t["side"] in ("long", "buy") else -1)
        P = g["P"]; cost = 100 * (t["gross_pnl"] - t["net_pnl"]) / t["notional"]
        for k, v in g["RULES"].items():
            tot[k].append(100 * t["net_pnl"] / t["notional"] if v is None else g["sim"](t["asset"], s, P(t["entry_time"]), P(t["expiry"]), t["entry_price"], t["stop"], t["target"], cost, v))
    out[grp] = {k: dict(mean=round(st.mean(v), 3), win=round(sum(x > 0 for x in v) / len(v), 2), n=len(v)) for k, v in tot.items()}
print(json.dumps(out)); json.dump(out, open(f"{D}/controls_alts.json", "w"), indent=1)
