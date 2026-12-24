"""No rule may see the future: change prices after a mark, nothing decided before may change."""
from cands import *
import copy
M = real(); cut = 2400; rng = np.random.default_rng(3); bad = 0
def cook(M):
    p = M.p6.copy(); g = M.pg.copy(); k = 4 * cut + 1; p[k:] *= np.exp(np.cumsum(rng.normal(0, .03, len(p) - k))); g[cut:] *= np.exp(np.cumsum(rng.normal(0, .02, len(g) - cut)))
    return make(p, M.t6, g, M.dec, M.ir, M.fund, "cooked")
R = make(M.p6, M.t6, M.pg, M.dec, M.ir, M.fund, "copy"); C = cook(M)
for k, f in CANDS.items():
    a, b = f(R), f(C); db = np.abs(a["wb"] - b["wb"]); dg = np.abs(a["wg"] - b["wg"]); first = (np.flatnonzero(db > 1e-12)[0] - 4 * cut, np.flatnonzero(dg > 1e-12)[0] - cut)
    print(k, "first Bitcoin change, marks after cut:", first[0], "| first gold change, days after cut:", first[1]); assert first[0] >= 1 and first[1] >= 1
