"""the faults, planted by the reviewer, in frozen / theirs / final. usage: faults.py"""
from clean import *
from plant import coins, close, dead, answer, change
import world as W
market(int(os.environ.get("SEED", 7))); S0 = at(2026, 12, 23, 12)
def base(end, faults=(), skip=None, noisy_=True):
    up = World(name="up"); up.faults = [noisy] if noisy_ else []; days = {}
    for f in faults: f(up)
    d = S0
    while d < end:
        up.go(d, d + DAY, refs=False, mixs=False, skip=skip); d += DAY; x = tempfile.mkdtemp(prefix="d_", dir=os.environ["MINT_SCRATCH"]); shutil.copytree(up.dir, x, dirs_exist_ok=True); days[d.date()] = x
    up.days = days; return up
def play(up, v, end, plant=None, own=None, skip=None, start=at(2027, 1, 2), hands=None):
    w = variant(up, v); w.faults = list(up.faults); w.frozen_up = lambda t: up.days[min(max(up.days), t.date())]
    if plant: plant(w)
    if own: own(w)
    d = start
    while d <= end:
        if not (skip and skip(d)): w.go(d.replace(hour=12), d.replace(hour=13), ups=False)
        d += DAY
    return w
def show(w, k, book, frm="", to="9"): return {r["day"][5:]: r["note"] for r in w.rows(k) if r["book"] == book and r["note"] and frm <= r["day"] <= to}
last = lambda w, k: max((r["day"][5:] for r in w.rows(k)), default="-")
def odd(w, k): return [(x[0][5:10], x[2], x[3][-110:]) for x in w.said if x[1] == k and (x[2] != "ok" or "TELL" in x[3])]
def line(name, f):
    print("==", name)
    for v in ("frozen", "theirs", "final"):
        try: print(f"  {v:7s}", f(v), flush=True)
        except Exception as e: print(f"  {v:7s} EXC {type(e).__name__} {e}")
E1 = at(2027, 1, 24); U = base(E1); C = {k: play(U, "frozen", E1) for k in ("frozen",)}["frozen"]
def off(w, k, b):
    X, Y = ({r["day"]: float(r["equity"]) for r in z.rows(k) if r["book"] == b} for z in (w, C)); s = sorted(set(X) & set(Y)); return f"max off {max((abs(100 * (X[d] / Y[d] - 1)) for d in s), default=0):.4f}, end {100 * (X[s[-1]] / Y[s[-1]] - 1):+.4f}"
class GoneFrom:
    def __init__(s, w): pass
    def __iter__(s): return iter(["1hg7pr"] if Clock.t >= at(2027, 1, 10) else [])
if __name__ == "__main__":
    def m1(kind, code):
        def f(v): w = play(U, v, E1, dead(kind, at(2027, 1, 9), code=code)); return last(w, "ref"), "marked", len(show(w, "ref", "refined")), sorted(set(show(w, "ref", "refined").values()))[:2], odd(w, "ref")[:1]
        return f
    for k in ("mark", "yahoo:^IRX", "funding"): line(f"M1 {k} refuses 403 from 9 Jan", m1(k, 403))
    line("M1b funding answers 200 with an error text from 9 Jan", lambda v: (lambda w: (last(w, "ref"), odd(w, "ref")[:1]))(play(U, v, E1, lambda w: change("funding", lambda i, x: None if i["now"] < at(2027, 1, 9) else (x.clear(), x.update(result="error")))(w))))
    line("M1c mark answers candles null", lambda v: (lambda w: (last(w, "ref"), odd(w, "ref")[:1]))(play(U, v, E1, lambda w: change("mark", lambda i, x: x.update(candles=None) if i["now"] >= at(2027, 1, 9) else None)(w))))
    for h in (0, 12, 18):
        u = base(at(2027, 1, 16), skip=lambda k, t: k == "v1" and t == at(2027, 1, 12, h)); line(f"M2 FWD-V1 misses 12 Jan {h:02d}", lambda v: (lambda w: (show(w, "ref", "refined"), show(w, "mix", "CORE"), u.rows("v1")[-4]["day"], "void", {r["day"][5:] for r in u.rows("v1") if r["void"]}))(play(u, v, at(2027, 1, 16))))
    line("M3 branch gone 10 Jan", lambda v: (lambda w: (last(w, "mix"), last(w, "ref"), off(w, "mix", "Best MINT"), "counted", sum(map(w.program("mix").counted, w.rows("mix")))))(play(U, v, E1, own=lambda w: None, start=at(2027, 1, 2), plant=lambda w: (setattr(w, "gone", GoneFrom(w)),))))
