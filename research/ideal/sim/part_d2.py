"""Exploratory (written after part D failed): same learner, different permission test. Fresh runs (seeds 200+).
New test: do ALL past out-of-sample predictions line up with the NEXT DAY's move (no overlapping outcomes), p < 0.05?"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import part_d as P
from part_d import Hy, F
def gate2(D, S, win=None):
    n = len(D.days); m = S["mu_z"]; ev = P.u3.ewma_vol(D); ok = np.zeros(n, bool)
    x, y = np.nan_to_num(m), np.nan_to_num(D.ret_exec / ev * 19.1); v = np.isfinite(m) & np.isfinite(D.ret_exec) & np.isfinite(ev)
    c = lambda z: np.cumsum(np.where(v, z, 0)); N, a, b, aa, bb, ab = c(np.ones(n)), c(x), c(y), c(x * x), c(y * y), c(x * y)
    with np.errstate(all="ignore"):
        rho = (ab - a * b / N) / np.sqrt((aa - a * a / N) * (bb - b * b / N))
    t = rho * np.sqrt(N - 1); ok[1:] = (t[:-1] > 1.645) & (N[:-1] >= 100)
    return ok
if __name__ == "__main__":
    old = Hy.skill_gate; Hy.skill_gate = gate2
    case, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    json.dump([P.one(case, s) for s in range(a, b)], open(f"/tmp/w/new_{case}_{a}.json", "w"))
