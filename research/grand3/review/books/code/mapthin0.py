"""Their own account program (read only) over their grid, with thin orders planned at 0: best mix with a middle fall under 5% and best chance of 20/5 and 30/5 (searched on one half, read on the other)."""
import os, sys; os.environ["NUMBA_CACHE_DIR"] = "/home/user/w/run/r3/books/nb"; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../../../smallbook/code")
from book import *
d0 = draw(); z = dict(d0, kt=np.zeros(4000)); tr = np.arange(4000) < 2000
for A in SZ:
    for n, d in (("as claimed", d0), ("thin 0", z)):
        X = [((w, p, e, r, m), run(d, A, w, p, e, r, m)) for w in (0, .1, .2, .3, .4, .5, .6) for p in (0, .05, .1) for e in ((0, .05, .1, .15, .2, .25) if A < 250000 else (0, .02)) if e * A <= 6500 for r in ((0, .2, .4) if A >= 50000 else (0,)) for m in ((True, False) if w else (False,)) if w + p + e + r <= 1.0001]
        o = [f"${A:.0f} {n}:"]
        for t, ok in (("all", lambda k: True), ("no events", lambda k: k[2] == 0)):
            G = [x for x in X if ok(x[0])]; k, r = max((x for x in G if np.median(x[1][:, 2]) < 5), key=lambda x: np.median(x[1][:, 0])); o.append(f"{t} {k[:4]} {np.median(r[:, 0]):.1f}/{np.median(r[:, 2]):.1f}")
            for a, b in ((20, 5), (30, 5)): h = [(x[1][:, 0] >= a) & (x[1][:, 2] < b) for x in G]; i = max(range(len(G)), key=lambda i: h[i][tr].mean()); o.append(f"{a}/{b} {100 * h[i][~tr].mean():.0f}%")
        print(" ".join(o), flush=True)
