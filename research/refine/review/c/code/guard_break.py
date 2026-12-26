"""REVIEW-C step 3: faults the author did not plan. Works on a copy of priceguard.py (never edited)."""
import sys, json, math, random, time; sys.dont_write_bytecode = True
sys.path.insert(0, "/home/user/mint/research/refine/safe/guard"); from priceguard import Guard
import numpy as np
r = random.Random(4); p = [100.]
for _ in range(199): p.append(p[-1] * math.exp(r.gauss(0, .02)))
F0 = [{k: x * (1 + r.gauss(0, .0005)) for k in "ABC"} for x in p]; cp = lambda: [dict(q) for q in F0]; o = {}
def feed(F, kind="level", g=None): g = g or Guard(kind); return g, [g.update(i, q) for i, q in enumerate(F)]
bad = lambda R, a, b: dict(used_wrong=sum(x.ok and abs(x.price / p[i] - 1) > .02 for i, x in enumerate(R[a:b], a)), held=sum(not x.ok for x in R[a:b]), alarmed=sum(bool(x.alarms) for x in R[a:b]), of=b - a)
# 1 two sources wrong alike and staying wrong
F = cp(); [F[i].update(A=F[i]["A"] * .8, B=F[i]["B"] * .8) for i in range(150, 170)]; _, R = feed(F); o["two_sources_20pct_low_for_20_slots"] = bad(R, 150, 170)
# 2 the caller retries inside one slot (the specification says: try again)
F = cp(); g = Guard(); [g.update(i, F[i]) for i in range(150)]; q = dict(F[150]); q["A"] *= .8; q["B"] *= .8; o["same_slot_asked_again_two_wrong"] = [(x.ok, round(x.price / p[150], 3)) for x in (g.update(150, q) for _ in range(6))]
# 3 gold: B dies while A comes back
F = cp(); [F[i].update(A=None) for i in range(148, 151)]; [F[i].update(B=None) for i in range(151, 200)]; _, R = feed(F, "move"); o["gold_A_back_as_B_dies"] = dict(held=sum(not x.ok for x in R[151:]), of=49, note="A and C are both right all the time")
# 4 repair run while the guard is in a long stop
F = cp(); g = Guard(); [g.update(i, F[i]) for i in range(150)]; w = {i: dict(F[i]) for i in range(110, 150)}; w[130]["A"] *= .8; w[130]["B"] *= .8
import copy; g1 = copy.deepcopy(g); g1.repair(copy.deepcopy(w)); a1 = dict(g1.series()).get(130); [g.update(i, dict(A=None, B=None, C=None)) for i in range(150, 154)]; g.repair(copy.deepcopy(w)); a2 = dict(g.series()).get(130); o["repair_with_two_wrong_histories"] = dict(normal=None if a1 is None else round(a1 / p[130], 3), after_4_missed_slots=None if a2 is None else round(a2 / p[130], 3))
# 5 frozen but jittering
F = cp(); [F[i].update(A=F[149]["A"] * (1 + r.gauss(0, 1e-5)), B=F[149]["B"] * (1 + r.gauss(0, 1e-5))) for i in range(150, 180)]; _, R = feed(F); o["two_sources_frozen_with_jitter"] = bad(R, 150, 180)
# 6 true crash with one slow source
F = cp(); [F[i].update({k: F[i][k] * .8 for k in "ABC"}) for i in range(150, 200)]; [F[i].update(C=F[149]["C"] * (1 - .02 * (i - 149))) for i in range(150, 154)]; _, R = feed(F); o["true_20pct_crash_one_slow_source_held_slots"] = sum(not x.ok for x in R[150:160])
# 7 number types
for n, f in (("numpy float64", np.float64), ("numpy float32", np.float32), ("text", str), ("numpy int64", lambda x: np.int64(round(x * 100)))): _, R = feed([{k: f(v) for k, v in q.items()} for q in F0]); o[f"type {n}: slots held of 200"] = sum(not x.ok for x in R)
# 8 restart without memory, two wrong at once
g = Guard(); q = dict(F0[150]); q["A"] *= .8; q["B"] *= .8; x = g.update(150, q); o["restart_two_wrong"] = dict(ok=x.ok, ratio=round(x.price / p[150], 3), alarms=x.alarms)
# 9 out of order, unlike slot types
g = Guard(); [g.update(i, F0[i]) for i in range(100)]
try: x = g.update(50, F0[50]); o["old_slot_sent_again"] = [x.ok]; g.update("150", F0[150]); o["text_slot"] = "accepted"
except Exception as e: o["text_slot"] = type(e).__name__
# 10 creeping bias: two sources drift 1.9% then 2.1
F = cp(); [F[i].update(A=F[i]["A"] * (1 + .001 * (i - 149)), B=F[i]["B"] * (1 + .001 * (i - 149))) for i in range(150, 200)]; _, R = feed(F); o["two_sources_drift_.1pct_a_slot"] = bad(R, 150, 200) | dict(final_error_pct=round(100 * (R[-1].price / p[199] - 1), 1))
# 11 both sources revise history; 12 speed
g = Guard(); t0 = time.time(); [g.update(i, {k: 100 + math.sin(i) + j * .01 for j, k in enumerate("ABC")}) for i in range(6000)]; o["seconds_for_6000_slots"] = round(time.time() - t0, 1); t0 = time.time(); g.repair({i: {k: 100 + math.sin(i) + j * .01 for j, k in enumerate("ABC")} for i in range(5840, 6000)}); o["seconds_for_one_repair_160_slots"] = round(time.time() - t0, 2)
# 13 all three wrong the same way (one upstream): no alarm
F = cp(); [F[150].update({k: F[150][k] * .8 for k in "ABC"})]; _, R = feed(F); o["all_three_wrong"] = dict(ok=R[150].ok, alarms=R[150].alarms)
# 14 does it touch anything outside itself?
src = open("/home/user/mint/research/refine/safe/guard/priceguard.py").read(); o["imports"] = [l for l in src.splitlines() if l.startswith(("import", "from"))]; o["opens_files_or_network"] = any(w in src for w in ("open(", "socket", "urllib", "requests", "os."))
json.dump(o, open("/home/user/mint/research/refine/review/c/out/guard.json", "w"), indent=1); [print(k, v) for k, v in o.items()]
# 15 gold deadlock with the repair the specification orders at every run (A's missed prices can be asked for again)
F = cp(); [F[i].update(A=None) for i in range(148, 151)]; [F[i].update(B=None) for i in range(151, 200)]; g = Guard("move"); H = []
for i in range(200):
    if i > 151: g.repair({j: {k: (None if k == "B" and j > 150 else F0[j][k]) for k in "ABC"} for j in range(max(0, i - 40), i)})
    H.append(g.update(i, F[i]).ok)
o["gold_deadlock_with_backfill_repair_held"] = 49 - sum(H[151:]); print("backfill", o["gold_deadlock_with_backfill_repair_held"]); json.dump(o, open("/home/user/mint/research/refine/review/c/out/guard.json", "w"), indent=1)
