"""The one real retrial of the HYB-1 clue set with the fixed learner (PREREG_STAGE2 amendment 5). Run once."""
import json, math, os, sys, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "sim")); sys.path.insert(0, HERE)
import fast as F, sim, u3, hybrid as Hy, learner as Le
Q = lambda d: (d.year, (d.month - 1) // 3); S = {}
for a in ("btc", "gold"):
    D = sim.Data(a); X, _ = Hy.features(D); k = np.flatnonzero(D.decide); days = [D.days[i] for i in k]; assert days[-1] <= dt.date(2025, 6, 30)
    S[a] = (days, {n: np.asarray(v[1], float)[k] for n, v in X.items()}, D.ret_exec[k], D.ret_known[k], u3.ewma_vol(D)[k] / math.sqrt(D.cfg["ppy"]), D.cfg["lag"], u3.base_signal(D)[k])
total = sum(2 * len(s[1]) for s in S.values()); R = {"tests": total}
for a, (days, X, rx, rk, ev, L, base) in S.items():
    n = len(days); names, act, f, cur = Le.walk(days, X, rx / ev, np.arange(n) + 1 + L, rk, ev, sim.DEV[0], Q, True, alpha=.025 * 2 * len(X) / total)
    ho = np.array([d >= sim.DEV[0] for d in days]); l2 = np.array([d >= dt.date(2023, 7, 1) for d in days])
    sd = {}  # last-refit table of t-values, for the record only
    sh = Le.shock_sign(rk, ev); y = rx / ev; ok = np.isfinite(y)
    for nm, x in list(X.items()) + [(q + " x shock", v * sh) for q, v in X.items()]:
        r = ok & np.isfinite(x)
        if r.sum() >= 500 and x[r].std() > 0: sd[nm] = round(float(Le.nw(np.clip((x[r] - x[r].mean()) / x[r].std(), -5, 5), Le.rank(y[r]))[1]), 2)
    R[a] = dict(clues=len(X), acting_last2={names[j]: round(float(act[l2, j].mean()), 2) for j in range(len(names)) if act[l2, j].any()}, acting_ever={names[j]: round(float(act[ho, j].mean()), 2) for j in range(len(names)) if act[ho, j].any()},
                strongest_full_sample=dict(sorted(sd.items(), key=lambda q: -abs(q[1]))[:8]))
from statistics import NormalDist
R["t_needed"] = round(NormalDist().inv_cdf(1 - .025 / 2 / total), 2)
json.dump(R, open(f"{HERE}/out/real_clues.json", "w"), indent=1); print(json.dumps(R, indent=1))
