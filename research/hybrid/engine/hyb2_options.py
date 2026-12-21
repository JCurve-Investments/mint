#!/usr/bin/env python3
"""HYB-2 route A integration test (PREREG_HYB2.md): BTC hybrid + options component (research/hybrid/options) vs the same
hybrid without it, HYB-1 decision rule and skill gate unchanged. Nominated HYBF and the quarterly learner HYB are both
reported (HYBF is fitted on 2020-01-01, before the options data exist, so it cannot weight them)."""
import os, sys, json, shutil
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hybrid as Hy, u3, phase2  # noqa: E402
SRC = sys.argv[1]
DST = os.path.join(Hy.ROOT, "research/hybrid/options/out/forecasts_btc.csv")
if os.path.exists(DST): os.remove(DST)
Hy.run_asset("btc"); base = Hy.CTX["btc"]
shutil.copy(SRC, DST)
out = Hy.run_asset("btc"); new = Hy.CTX["btc"]
D = new["D"]; i0, i1 = phase2.window(D)
res = {"n_option_features": sum(1 for k in new["F"] if k.startswith("q_options_"))}
for v in ("HYBF", "HYB"):
    d = (new["res"][v]["net"] - base["res"][v]["net"])[i0:i1] * 365
    b = u3.paired_boot(d, 20261221)
    res[v] = dict(diff_ann=round(b["mean"], 4), ci90=[round(c, 4) for c in b["ci90"]], p=b["p_one_sided"],
                  sharpe_with=out["metrics"][v]["sharpe"], brier_skill_with=out["direction"][v]["brier_skill"])
    # since options start (2024-12-19)
    j = [i for i, dd in enumerate(D.days) if dd.isoformat() >= "2024-12-19" and i0 <= i < i1]
    dd = (new["res"][v]["net"] - base["res"][v]["net"])[j] * 365
    res[v]["since_2024_12_19_diff_ann"] = round(float(dd.mean()), 4)
print(json.dumps(res, indent=1))
json.dump(res, open(os.path.join(Hy.OUT, "hyb2_options_btc.json"), "w"), indent=1)
