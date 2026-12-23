"""Merge part_d runs. 'direct' = testing each clue on its own against the next day's move, two-sided, corrected for the number of clues."""
import json, os
import numpy as np
from statistics import NormalDist
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); R = {}
for c in ("D0", "D1", "D2", "D3", "D3b"):
    d = sum((json.load(open(f"/tmp/w/{c}_{s}.json")) for s in (0, 100)), []); g = lambda k: np.array([x[k] for x in d], float)
    z = NormalDist().inv_cdf(1 - .025 / (11 if c == "D3b" else 10))
    R[c] = dict(n=len(d), found_pct=100 * float((g("open_last2") >= .5).mean()), gate_open_days_pct=100 * float(g("open_dev").mean()), gain_mean=float(g("gain").mean()),
                gain_se=float(g("gain").std() / len(d) ** .5), ic_clue=float(g("ic_clue").mean()), clue_top_weight_pct=100 * float(g("top").mean()),
                direct_test_finds_clue_pct=100 * float((g("t_clue") > z).mean()) if c != "D0" else None, direct_any_flag_pct=100 * float((g("direct_max") > z).mean()))
    print(c, json.dumps(R[c]))
json.dump(R, open(f"{OUT}/part_d.json", "w"), indent=1)
