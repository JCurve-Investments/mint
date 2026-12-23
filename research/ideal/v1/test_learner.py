import sys, os, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sim")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import part_d as P, learner as Le
from part_d import sim, u3, Hy
from multiprocessing import Pool
class Stop(Exception): pass
def grab(D, X, names, mode): raise Stop(D, X)
Hy.walk = grab; Q = lambda d: (d.year, (d.month - 1) // 3)
STRICT = "strict" in sys.argv; ALPHA = .025 if STRICT else .05; NR = 400 if STRICT else 200
def one(a):
    case, seed, ranked, big = a
    try: P.one(case, seed)
    except Stop as e: D, X = e.args
    n = P.n; ev = u3.ewma_vol(D) / 365 ** .5; y = D.ret_exec / ev; C = {k: v[1] for k, v in X.items() if k not in ("trend", "shock")}
    names, act, f, _ = Le.walk(D.days, C, y, np.arange(n) + 1, D.ret_known, ev, sim.DEV[0], Q, ranked, big=big, alpha=ALPHA)
    base = u3.base_signal(D); size = np.nan_to_num(np.clip(.4 / (ev * 365 ** .5), 0, 1)); s = np.where(f > .03, 1, np.where(f < -.03, 0, base))
    net = lambda s: sim.run(D, s * size, "", band=.1)["net"][P.ho]
    on = act[P.last2].mean(0) >= .5; cl = [j for j, k in enumerate(names) if k.startswith("clue")]; ot = [j for j in range(len(names)) if j not in cl]
    return bool(on[cl].any()), bool(on[ot].any()), bool(on.any()), float((net(s) - net(base)).mean() * 36500)
if __name__ == "__main__":
    R = {}; ranked, big = "ranked" in sys.argv, "big" in sys.argv; s0 = 1100 if STRICT else 500 if ranked else 700 if big else 300
    with Pool(4) as p:
        for c in ("D0", "D1", "D3b"):
            r = p.map(one, [(c, s, ranked, big) for s in range(s0, s0 + NR)], chunksize=10); g = np.array([q[3] for q in r])
            R[c] = dict(n=NR, clue_found_pct=100 * np.mean([q[0] for q in r]), any_irrelevant_pct=100 * np.mean([q[1] for q in r]), any_pct=100 * np.mean([q[2] for q in r]), gain=float(g.mean()), gain_se=float(g.std() / NR ** .5))
            print(c, R[c], flush=True)
    json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"learner{'_ranked_strict' if STRICT else '_ranked' if ranked else '_big' if big else ''}.json"), "w"), indent=1)
