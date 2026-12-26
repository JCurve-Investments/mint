"""Verifier: the one proposed line, tried on a copy; the same empty price in the old, repaired and corrected MIX"""
import sys; sys.path.insert(0, "/home/user/mint/research/engineer/review/verify")
import clean_verify as CV
from holes import *
import holes as H_
a = "C = {t + 3600: c for t, l, h, o, c, v in r if 0 < c < math.inf};"; b = "C = {t + 3600: float(c) for t, l, h, o, c, v in r if c and 0 < float(c) < math.inf};"
s = open(f"{REP}/{MIX}/mix.py").read(); assert s.count(a) == 1; FIX = "/tmp/eng_verify/fixed"; shutil.rmtree(FIX, ignore_errors=True); shutil.copytree(REP, FIX); open(f"{FIX}/{MIX}/mix.py", "w").write(s.replace(a, b))
market(1); up = World(name="up"); up.faults = [quietfaults(1)]; up.go(at(2026, 12, 23, 12), at(2027, 3, 18), refs=False, mixs=False); A = at(2027, 1, 14, 12)
def use(v): CV.REP = FIX if v == "corrected" else REP; return "old" if v == "old" else "new"
for z, n in ((None, "null"), ("", "empty text"), (float("nan"), "NaN"), ("61000", "price as text")):
    for h in (13, 17):                                                 # 13: no mark ends there; 17: the 18:00 mark
        for v in ("old", "repaired", "corrected"):
            w = play(up, "n", lambda k, i, x: [c[:4] + [z, 5.] if c[0] == int(at(2027, 1, 6, h).timestamp()) else c for c in x] if k == "coin1h" else x, A, v=use(v)); print(n, h, v, w.rows("mix")[-1]["day"], w.notes("mix", "CORE"), sorted({x[2] for x in w.said})); w.close()
for f, n in ((lambda k, i, x: x, "clean"), (hole((at(2027, 1, 5, 3), 20), (at(2027, 3, 14, 1), 12)), "holes")):
    X = [play(up, "c", f, at(2027, 3, 17, 12), v=use(v)) for v in ("repaired", "corrected")]; print(n, "repaired = corrected:", inputs(X[0]) == inputs(X[1]), bare(X[0], "mix") == bare(X[1], "mix"), len(X[0].rows("mix")))
def up15(k, i, x):
    if k == "yahoo:IBIT": q = x["chart"]["result"][0]; q["indicators"]["quote"][0]["close"] = [c * (1.5 if t >= at(2027, 1, 7).timestamp() else 1) for t, c in zip(q["timestamp"], q["indicators"]["quote"][0]["close"])]
    return x
w = play(up, "i", up15, A); print("IBIT +50% for good:", w.notes("mix", "CORE"), "->", w.rows("mix")[-1]["day"]); [print(k, w.run(k, at(2026, 12, 27, 12), "check")) for k in ("mix", "ref")]
