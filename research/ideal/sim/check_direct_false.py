"""False-alarm rate of the one-clue-at-a-time test with nothing planted (D0 worlds), trend column shown separately."""
import os, sys, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import part_d as P
from statistics import NormalDist
class Stop(Exception): pass
def grab(D, X, names, mode): raise Stop(D, X)
P.Hy.walk = grab; z = NormalDist().inv_cdf(1 - .025 / 10); a = t = 0; N = 200
for s in range(N):
    try: P.one("D0", s)
    except Stop as e: D, X = e.args
    ev = P.u3.ewma_vol(D); q = np.isfinite(D.ret_exec) & np.isfinite(ev) & (np.arange(P.n) > 60); y = (D.ret_exec / ev)[q]
    tt = {k: abs(np.corrcoef(v[1][q], y)[0, 1]) * math.sqrt(q.sum()) for k, v in X.items()}
    a += max(v for k, v in tt.items() if k != "trend") > z; t += tt["trend"] > z
R = dict(n=N, any_irrelevant_clue_flagged_pct=100 * a / N, trend_flagged_pct=100 * t / N); print(R)
json.dump(R, open(f"{P.OUT}/direct_false.json", "w"))
