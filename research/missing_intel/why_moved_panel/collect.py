#!/usr/bin/env python3
"""MI-1 Track C2: compact results.json for the campaign Holm table."""
import json, panel as P
m, p, a, b, v = (json.load(open(f"{P.OUT}/{f}.json")) for f in ("main", "power", "attack", "attack2", "verify")); o = {"track": "C2", "label": "HISTORICAL", "campaign_family_size": 23, "added_after_track_C_results": True, "p_is": "raw, one-sided (reversal), calendar-week bootstrap 20,000 draws", "tests": {}}
for t, n in (("P1", "forced moves reverse"), ("P2", "thin-volume moves reverse")):
    x, r = m["net_primary"]["tests"][t], m["net_primary"]["rules"][t]; f = dict(placebo=x["placebo_p"] < .05, halves=x["half1"][0] < 0 and x["half2"][0] < 0, rule_positive_x1=r["net_x1"]["mean"] > 0, p_below_first_holm_step=x["p"] < .05 / 23, p_below_0_05=x["p"] < .05)
    o["tests"][t] = dict(hypothesis=n, p_raw=x["p"], coef=x["coef"], ci90=x["ci90"], n=x["n"], n_class=x["n_class"], coins=x["coins"], weeks=x["weeks"], eff_weeks=x["eff_weeks"], eff_days=x["eff_days"], placebo_p=x["placebo_p"], half1=x["half1"][0], half2=x["half2"][0], mde_planned_p05=p["net"][t + "_move"]["mde_p05"], mde_realised_p05=2.49 * x["se_week"], mde_realised_campaign=3.7 * x["se_week"],
        rule_net_x1=r["net_x1"], rule_net_x2=r["net_x2"], rule_gross=r["gross"], cost=r["cost"], checks=f, passed=bool(all(f.values())))
o["raw_secondary"] = m["raw_secondary"]["tests"]; o["btc_alone"] = m["btc_alone"]; o["verification"] = v
def cnt(d): return sum(cnt(x) for x in d.values() if isinstance(x, dict)) + int("coef" in d or "mean" in d)
o["secondary_numbers_computed"] = sum(cnt(x) for x in (m, a, b)) - 2; json.dump(o, open(f"{P.HERE}/results.json", "w"), indent=1); print(json.dumps(o["tests"], indent=1), o["secondary_numbers_computed"])
