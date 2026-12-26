"""the faults that can be planted in the made-up sources, and the mark for a fault that is present today"""
import pytest
from world import *
def present(fault, repaired=True): return pytest.mark.xfail(strict=True, reason=f"fault {fault} is present in the frozen program") if not (PATCHED and repaired) else pytest.mark.usefixtures()
def coins(t, m, kinds=("coin1h", "coin6h")):
    """the price at mark t is multiplied by m"""
    def f(k, i, x):
        if k in kinds and isinstance(x, list):
            for r in x: r[4] *= m if r[0] + (3600 if k == "coin1h" else 21600) == t.timestamp() else 1
        return x
    return lambda w: w.faults.append(f)
def close(sym, d, m, until=None):
    """a day's close is multiplied (m None: missing), for good or until a time"""
    def f(k, i, x):
        if k == "yahoo:" + sym and (until is None or i["now"] < until):
            r = x["chart"]["result"][0]; c = r["indicators"]["quote"][0]["close"]
            for j, t in enumerate(r["timestamp"]):
                if T.datetime.fromtimestamp(t, NY).date() == day(d): c[j] = None if m is None else c[j] * m
        return x
    return lambda w: w.faults.append(f)
def dead(kind, a, b=at(2099, 1, 1), code=503):
    def f(k, i, x):
        if k != kind or not a <= i["now"] < b: return x
        return "" if k == "fred" else urllib.error.HTTPError("https://" + kind, code, "refused", {}, None)
    return lambda w: w.faults.append(f)
def answer(kind, y): return lambda w: w.faults.append(lambda k, i, x: y if k == kind else x)
def change(kind, g):
    def f(k, i, x):
        if k == kind: g(i, x)
        return x
    return lambda w: w.faults.append(f)
def edit(w, f, g):
    p = f"{w.dir}/{f}"; s = open(p, newline="").read(); open(p, "w", newline="").write(g(s))
