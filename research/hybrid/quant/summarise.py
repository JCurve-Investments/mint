#!/usr/bin/env python3
"""HYB-D verdicts: Holm within each asset over the pre-registered primary tests (learning models). -> out/verdicts.json"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qcommon as Q  # noqa: E402
d = json.load(open(os.path.join(Q.OUT, "daily_results.json")))
i = json.load(open(os.path.join(Q.OUT, "intraday_results.json")))
L = "learning"
tests = {
    "btc": {
        "H1": (d["H1_btc"][L]["logloss_gain"]["p_one_sided"], d["H1_btc"][L]["bss_crowd_vs_base"] > 0),
        "H2-4h": (i["H2_btc"]["H2_4h"][L]["logloss_gain"]["p_one_sided"], i["H2_btc"]["H2_4h"][L]["excess_hit_flow"]["mean"] > 0),
        "H2-8h": (i["H2_btc"]["H2_8h"][L]["logloss_gain"]["p_one_sided"], i["H2_btc"]["H2_8h"][L]["excess_hit_flow"]["mean"] > 0),
        "H2-12h": (i["H2_btc"]["H2_12h"][L]["logloss_gain"]["p_one_sided"], i["H2_btc"]["H2_12h"][L]["excess_hit_flow"]["mean"] > 0),
        "H2d": (i["H2_btc"]["H2d"][L]["logloss_gain"]["p_one_sided"], i["H2_btc"]["H2d"][L]["excess_hit_flow"]["mean"] > 0),
        "H3": (d["H3_btc"]["primary"]["p_perm"], d["H3_btc"]["dev_2020_2025"]["diff_bp"] > 0),
        "H4": (i["H4_btc"][L]["primary"]["qlike_gain"]["p_one_sided"], i["H4_btc"][L]["primary"]["placebo_qlike_gain"]["p_one_sided"] > 0.10),
        "H6": (d["H6_btc"][L]["p_one_sided"], d["H6_btc"][L]["sharpe_higher"]),
    },
    "gold": {
        "H1": (d["H1_gold"][L]["logloss_gain"]["p_one_sided"], d["H1_gold"][L]["bss_crowd_vs_base"] > 0),
        "H3": (d["H3_gold"]["primary"]["p_perm"], d["H3_gold"]["dev_2020_2025"]["diff_bp"] > 0),
        "H6": (d["H6_gold"][L]["p_one_sided"], d["H6_gold"][L]["sharpe_higher"]),
    },
}
out = {}
for a, t in tests.items():
    h = Q.C.holm({k: v[0] for k, v in t.items()})
    out[a] = {k: dict(p=round(v[0], 4), holm=round(h[k], 4), secondary_ok=bool(v[1]),
                      verdict="PASS" if h[k] < 0.05 and v[1] else "FAIL") for k, v in t.items()}
json.dump(out, open(os.path.join(Q.OUT, "verdicts.json"), "w"), indent=1)
for a in out:
    for k, v in out[a].items():
        print(a, k, v)
