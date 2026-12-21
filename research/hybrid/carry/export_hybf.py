#!/usr/bin/env python3
"""Export HYB-1 HYBF (nominated BTC hybrid) daily held exposure and net return for CARRY-2 K6/K7. Run from repo root. Code unchanged."""
import sys, os
sys.path.insert(0, "research/hybrid/engine")
import hybrid as Hy, numpy as np, csv
out = Hy.run_asset("btc")
C = Hy.CTX["btc"]; D = C["D"]; r = C["res"]
with open("research/hybrid/carry/out/hybf_btc.csv", "w") as f:
    w = csv.writer(f); w.writerow(["date", "held", "net"])
    for i, d in enumerate(D.days):
        w.writerow([d.isoformat(), r["HYBF"]["held"][i], r["HYBF"]["net"][i]])
print("ok", out["metrics"]["HYBF"])
