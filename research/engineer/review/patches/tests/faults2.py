from faults import *
class One:
    def __iter__(s): return iter(["1hg7pr"] if Clock.t.date() == T.date(2027, 1, 17) else [])
E2 = at(2027, 1, 24)
T6 = at(2027, 1, 12, 6)
def until(f, t):                                                         # fault f is put right by the source at t
    def p(w): f(w); g = w.faults.pop(); w.faults.append(lambda k, i, x: g(k, i, x) if i["now"] < t else x)
    return p
bad = coins(T6, 1.3, ("coin1h",))
line("M5 REF price x1.3 at one hour, put right after a day", lambda v: (lambda w: (last(w, "ref"), off(w, "ref", "refined"), show(w, "ref", "refined"), odd(w, "ref")[:2]))(play(U, v, E2, until(bad, at(2027, 1, 14)))))
line("M5 REF price x1.3 stays wrong", lambda v: (lambda w: (last(w, "ref"), off(w, "ref", "refined"), show(w, "ref", "refined"), [x[0] for x in odd(w, "ref")]))(play(U, v, E2, bad)))
line("same, job dead 12 to 16 Jan (a late run)", lambda v: (lambda w: (last(w, "ref"), off(w, "ref", "refined"), show(w, "ref", "refined")))(play(U, v, E2, bad, skip=lambda d: 12 <= d.day <= 16)))
line("M5 REF not a number", lambda v: (lambda w: (last(w, "ref"), w.eq("ref", "refined"), odd(w, "ref")[:1]))(play(U, v, E2, coins(T6, float("nan"), ("coin1h",)))))
line("M5 REF null close", lambda v: (lambda w: (last(w, "ref"), odd(w, "ref")[:1]))(play(U, v, E2, change("coin1h", lambda i, x: [r.__setitem__(4, None) for r in x if r[0] + 3600 == T6.timestamp()]))))
real = lambda w: change("mark", lambda i, x: [c.update(close=str(float(c["close"]) * 1.045), high=str(float(c["high"]) * 1.045)) for c in x["candles"] if at(2027, 1, 12, 9).timestamp() <= c["time"] / 1000 < at(2027, 1, 15, 15).timestamp()])(w)
line("true 4.5% gap for 78 hours: no deadlock?", lambda v: (lambda w: (last(w, "ref"), show(w, "ref", "refined"), [x[0][5:10] + ":" + x[3][:45] for x in w.said if x[1] == "ref" and "SAVED 1 days" not in x[3]][1:9]))(play(U, v, E2, real)))
line("M5 MIX x10 at the 06 mark", lambda v: (lambda w: (last(w, "mix"), off(w, "mix", "SPREAD"), show(w, "mix", "CORE")))(play(U, v, E2, coins(T6, 10, ("coin1h",)))))
line("M5 MIX x10 at 15:00 New York (CORE's own signal)", lambda v: (lambda w: (last(w, "mix"), off(w, "mix", "CORE without SHRIX"), show(w, "mix", "CORE")))(play(U, v, E2, coins(at(2027, 1, 12, 20), 10, ("coin1h",)))))
for y in ("IBIT", "SHRIX"): line(f"M7 {y} close x10 on 12 Jan", lambda v: (lambda w: (last(w, "mix"), off(w, "mix", "CORE"), show(w, "mix", "CORE"), "counted", sum(map(w.program("mix").counted, [r for r in w.rows("mix") if r["book"] == "CORE"]))))(play(U, v, E2, close(y, "2027-01-12", 10))))
line("M9 high x3 for one hour", lambda v: (lambda w: (off(w, "ref", "refined"), show(w, "ref", "refined"), odd(w, "ref")[:2]))(play(U, v, E2, change("mark", lambda i, x: [c.update(high=str(float(c["high"]) * 3)) for c in x["candles"] if c["time"] / 1000 == at(2027, 1, 12, 9).timestamp()]))))
line("M10 FRED silent 1 to 3 Jan", lambda v: (lambda w: (last(w, "mix"), off(w, "mix", "CORE"), odd(w, "mix")[:1]))(play(U, v, E2, dead("fred", at(2027, 1, 1), at(2027, 1, 4)))))
line("NEW FRED dead from 9 Jan", lambda v: last(play(U, v, E2, dead("fred", at(2027, 1, 9))), "mix"))
for n, a, b in (("5 h", at(2027, 1, 12, 7), at(2027, 1, 12, 12)), ("15 h", at(2027, 1, 12, 3), at(2027, 1, 12, 18)), ("9 h at 15/16 NY", at(2027, 1, 12, 13), at(2027, 1, 12, 22)), ("40 h", at(2027, 1, 12, 3), at(2027, 1, 13, 19))):
    line(f"NEW Coinbase hole of {n} (upstream mended)", lambda v: (lambda w: ("MIX", last(w, "mix"), off(w, "mix", "SPREAD"), show(w, "mix", "CORE"), "REF", last(w, "ref"), show(w, "ref", "refined"), odd(w, "mix")[:1]))(play(U, v, E2, lambda w: w.faults.append(lambda k, i, x: [r for r in x if not a.timestamp() <= r[0] < b.timestamp()] if k == "coin1h" else x))))
line("V1 unreadable on one day after a 12-day pause of MIX", lambda v: (lambda w: (last(w, "mix"), off(w, "mix", "Best MINT"), len(show(w, "mix", "CORE")), odd(w, "mix")[:1]))(play(U, v, at(2027, 1, 18), lambda w: setattr(w, "gone", One()), skip=lambda d: 5 <= d.day <= 16)))
import subprocess
