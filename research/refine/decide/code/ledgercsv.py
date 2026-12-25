import json, csv, os
H = "/home/user/mint/research/refine/decide"; J = lambda n: json.load(open(f"{H}/out/{n}.json")); R = []; add = lambda *a: R.append((f"D{len(R)+1:03d}",) + a); f = lambda x: "" if x is None else f"{x:.3f}"
A = J("ablation")
for w in ("since2015", "since2020"):
    for k, v in A[w].items(): add("paired choice", f"ablation {w}: MINT minus '{k}', points a year at equal risk", f(v["equal_risk"][0]), f(v["equal_risk"][1]), f(v.get("share_of_copies_as_good")), "description", "used history; cannot confirm")
F = J("fit")
for g in F:
    for m in "WS": b = F[g][m]; add("model", f"fit {g} model {m}: half-life {b['half_life']}, spread {b['spread']}, gain in log-likelihood", f(b["gain"]), f(b["gain_se"]), "", "cannot tell", "gain about one error; range carried into the worlds")
for k, v in J("fitcheck").items(): add("control", f"fit check {k}: best (half-life, spread) in 6 worlds", " ".join(f"{a}/{b}" for a, b, c in v), "", "", "control", "finds planted drift in long panels; noisy in short coin panels")
for k, v in J("headroom").items(): add("model", f"headroom {k}: best planner minus MINT's rule, Sharpe", f(v["best_minus_mint"][0]), f(v["best_minus_mint"][1]), "", "model result", f"planner without knowing the truth {v['ignorant_minus_mint']:.3f}")
for g, T in J("planner").items():
    for t in T: add("model", f"planner study {g}: {t['rule']} minus MINT, Sharpe", f(t["over_mint"]), f(t["se"]), "", "model result", "settings taken from the middle of the plateau")
for g, T in {**J("giveback")["cells"], **J("giveback_new")["cells"]}.items():
    for k, v in T.items(): add("paired choice", f"exit on {g}: {k}; winners missed per point saved (break-even {v['breakeven']:.2f})", f(v["rate"][0]), f(v["rate"][1]), f(v["p"]), "structurally unsuitable", "not below break-even after correction")
for nm in ("old", "unused_A", "unused_B", "unused_all"):
    for k, v in J("test_" + nm).items():
        if "cost x1" in v: b = v["cost x1"]["both"]; add("paired choice", f"{nm}: {k} minus MINT's rule, Sharpe", f(b["diff"]), f(b["se"]), f(b["p"]), "cannot tell", "gain disappears against the repaired rule")
for k, v in J("brake_unused").items():
    if "cost x1" in v: b = v["cost x1"]["both"]; add("paired choice", f"unused, all: brake {k} minus MINT's rule, Sharpe", f(b["diff"]), f(b["se"]), f(b["p"]), "cannot tell", "Holm .087 for NO BRAKE; led to the lock-out")
for nm in ("old", "unused"): b = J("brakeclue_" + nm)["gap"]["both"]; add("clue", f"{nm}: reward while the brake is on minus off, Sharpe", f(b["diff"]), f(b["se"]), f(b["p"]), "clue", "reward is not lower after losses")
for nm in ("old", "unused", "fresh"):
    for k, v in J("lockout_" + nm).items():
        if isinstance(v, dict) and "cost x1" in v: b = v["cost x1"]["both"]; add("paired choice", f"{nm}: {k}, Sharpe", f(b["diff"]), f(b["se"]), f(b["p"]), "promising but unconfirmed", "right sign on every set; registered test on fresh markets not passed")
X = J("extras")
for nm in ("old", "unused", "fresh"):
    for k, v in X[nm].items(): b = v["both"]; add("paired choice", f"{nm}: {k} minus repaired rule without brake, Sharpe (after looking)", f(b["diff"]), f(b["se"]), f(b["p"]), "no useful gain shown", "headroom is the lock-out, not skill")
for k, v in X["mint"].items():
    if isinstance(v, dict): add("paired choice", f"MINT's own history: {k}, points at equal risk", f(v["equal_risk"][0]), f(v["equal_risk"][1]), "", "description", "used history")
for k, v in J("check").items():
    if isinstance(v, dict): add("paired choice", f"MINT's own history: {k}, points a year raw", f(v["raw"][0]), f(v["raw"][1]), "", "description", "too small to matter")
for k, v in J("falls_worlds").items(): add("model", f"typical ten-year fall at equal risk, {k}: MINT / no brake", f"{v['MINT']['typical_fall']:.1f}/{v['no brake']['typical_fall']:.1f}", "", "", "model result", "brake is insurance where the rule earns")
with open(f"{H}/LEDGER.csv", "w", newline="") as h: w = csv.writer(h); w.writerow("id,kind,question,result,error,p,word,reason_it_ended".split(",")); w.writerows(R)
print(len(R))
