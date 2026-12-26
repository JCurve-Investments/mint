"""Verifier: the cases holes.py left open: fresh 429 each time, empty price at an hour that exists, a missing mark BEFORE the first day followed by a hole just after it"""
import sys; sys.path.insert(0, "/home/user/mint/research/engineer/review/verify")
from holes import *
market(1); up = World(name="up"); up.faults = [quietfaults(1)]; up.go(at(2026, 12, 23, 12), at(2027, 1, 16), refs=False, mixs=False); A = at(2027, 1, 14, 12)
E429 = lambda: urllib.error.HTTPError("u", 429, "", {}, None)
w = play(up, "429", lambda k, i, x: E429() if k == "yahoo:^IRX" and i["now"] >= at(2027, 1, 6) else x, A, ("ref",)); print("T-bills 429", w.rows("ref")[-1]["day"], [x[3][:90] for x in w.said][-3:], list(w.notes("ref", "refined").items())[:2])
w = play(up, "403", lambda k, i, x: E429() if k in ("mark", "funding") and i["now"] >= at(2027, 1, 6) else x, A, ("ref",)); print("Kraken 429", w.rows("ref")[-1]["day"], list(w.notes("ref", "refined").items())[:1])
for h in (9, 13, 18):
    for z, n in ((None, "null"), ("", "empty text"), (0, "zero"), (float("nan"), "NaN"), ("61000", "price as text")):
        w = play(up, "nul", lambda k, i, x: [c[:4] + [z, 5.] if c[0] == int(at(2027, 1, 6, h).timestamp()) else c for c in x] if k == "coin1h" else x, A, ("mix", "ref")); print(h, n, "| MIX", w.rows("mix")[-1]["day"], "REF", w.rows("ref")[-1]["day"], sorted({x[3][:80] for x in w.said if x[2] != "ok"}), flush=True)
for n, s in {"31 Dec 01-17, 1 Jan 20 - 2 Jan 08": ((at(2026, 12, 31, 1), 16), (at(2027, 1, 1, 20), 12)), "31 Dec 01-17, 3 Jan 02-16": ((at(2026, 12, 31, 1), 16), (at(2027, 1, 3, 2), 14)), "31 Dec 01-17, 4 Jan 02-16": ((at(2026, 12, 31, 1), 16), (at(2027, 1, 4, 2), 14)), "31 Dec 01-17 alone": ((at(2026, 12, 31, 1), 16),)}.items():
    f = hole(*s); w = play(up, n, f, A); c = play(up, n, f, A, v="old"); print(n, "| new", (w.rows("mix") or [dict(day=0)])[-1]["day"], [x for x in w.said if x[2] != "ok"][:1], "| old", (c.rows("mix") or [dict(day=0)])[-1]["day"], audit(w, up, f), flush=True)
def shot(w, d): w.faults[:] = w.faults
# coins: odd price at a mark, true crash kept
sp = lambda t, m, k_: (lambda k, i, x: [c[:4] + [c[4] * m, c[5]] if int(t.timestamp()) <= c[0] < int(t.timestamp()) + 3600 * k_ else c for c in x] if k == "coin1h" else x)
for n, f in {"x1.3 one hour": sp(at(2027, 1, 6, 5), 1.3, 1), "x1.2 one hour": sp(at(2027, 1, 6, 5), 1.2, 1), "x.6 for good": sp(at(2027, 1, 6, 5), .6, 9999), "x10 at 15 NY": sp(at(2027, 1, 6, 19), 10., 1)}.items():
    w = play(up, n, f, A); print(n, w.rows("mix")[-1]["day"], w.notes("mix", "CORE"), {x[2] for x in w.said})
