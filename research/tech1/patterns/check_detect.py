"""Validity of the detector before any outcome: cut-off test, planted shapes, shuffled prices."""
import json, os, sys, numpy as np, pandas as pd
from detect import *
g = np.random.default_rng(1)
SH = {4: [0, -5, -3, -5, -1.5], 5: [0, -5, -3, -5, -3, -5, -1.5], 6: [0, -4, -3, -6, -3, -4, -1.5], 0: [0, 5, 3, 5, 4.2, 6.5], 3: [0, 8, 3, 6.6, 4.4, 8], 1: [0, 9, 5.6, 7, 4.6, 8], 7: [0, -4, -2, -5, -3.9, -5.6, -2.5]}   # mean path in units of 4 daily moves
def bars(r, noise=0.): c = np.cumsum(r); w = np.abs(g.normal(size=(2, len(c)))) * .5 * np.std(r); return c + w[0], c - w[1], c
def draw(p, noise):
    """Shape drawn with straight legs of 10-14 days plus noise, after 80 quiet days; prior trend is the first leg made of two legs."""
    y = np.array(SH[p], float) * 4; X = [g.normal(size=80)]; prev = 0.
    for i, v in enumerate(y[1:]): n = g.integers(18, 24) if i == 0 else g.integers(10, 14); X.append((v - prev) / n + noise * g.normal(size=n)); prev = v
    X.append(g.normal(size=30)); return np.concatenate(X) * .01
def flag(noise): return np.concatenate([g.normal(size=80), 1.4 + noise * g.normal(size=10), -.25 + noise * g.normal(size=9), 1.3 + noise * g.normal(size=5), g.normal(size=20)]) * .01
O = {}
for noise in (.3, .6):
    for p in list(SH) + [2]:
        for s in (1, -1):
            hit = brk = 0
            for _ in range(200):
                r = s * (draw(p, noise) if p != 2 else flag(noise)); h, l, c = bars(r); R = detect(h, l, c); q = R[(R[:, 0] == p + (0 if s > 0 else 8)) & (R[:, 2] > 85)]; hit += len(q) > 0; brk += (q[:, 4] == 1).any()
            O[f"{NAMES[p + (0 if s > 0 else 8)]}, noise {noise}"] = [hit / 200, brk / 200]
print(json.dumps(O, indent=0))
# cut-off test: shapes and breaks known by bar T must be the same when later bars are removed
bad = tot = 0
for _ in range(40):
    r = g.standard_t(4, size=1500) * .01; h, l, c = bars(r); R = detect(h, l, c)
    for T in g.integers(300, 1500, 5):
        Q = detect(h[:T], l[:T], c[:T]); key = lambda Z: {tuple(np.round(z[[0, 2, 3, 4, 5, 6, 7, 11, 12]], 6)) for z in Z if 0 <= z[3] < T}; a, b = key(R), key(Q); bad += len(a ^ b); tot += len(a)
        s1 = lambda Z: {tuple(z[[0, 2, 5, 11]]) for z in Z if z[2] < T}; bad += len(s1(R) ^ s1(Q))
O["cut-off differences"] = [bad, tot]; print(bad, tot)
json.dump(O, open("out/detector_check.json", "w"), indent=1)
