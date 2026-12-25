"""Frozen equals decide's repaired book; causality; matched-money check; planted world."""
from lib import *
import lockout
MK = dev(); K = [k for k in MK if len(MK[k][0]) >= MIN[MK[k][1]]]; K = K[::40]; bad = 0.
for k in K:
    s, g, _ = MK[k]; r = s.values.astype(float); W = holds(r, g)[:, F0]; o, W2_, _ = lockout.book(r[:, None], np.maximum(vols(r[:, None]), 1e-6), g, True)
    # decide starts at day 200, here WARM: compare from the first common entry after a day out on both sides, brake state may differ -> run decide's book without brake
    w = WARM[g]; A = book1(r, np.maximum(ewsd(r), 1e-6), sig1(r, g, 1), BASE[g]["tgt"] / PP[g] ** .5, .85, BASE[g]["lag"], .2, 9., 1., 200); B = lockout.book(r[:, None], np.maximum(vols(r[:, None]), 1e-6), g, True, (9., 1.))[1][:, 0]; bad = max(bad, np.abs(A - B).max()); m = money(A, r, g); bad = max(bad, np.abs(m - lockout.book(r[:, None], np.maximum(vols(r[:, None]), 1e-6), g, True, (9., 1.))[0][:, 0]).max())
print("largest difference to decide's engine", bad)
S = {k: MK[k] for k in K}; G = prepare(S); T0 = pd.Timestamp("2022-01-01"); rng = np.random.default_rng(1); S2 = {}
for k, (s, g, u) in S.items(): z = s.copy(); m = z.index >= T0; z[m] = rng.permutation(z[m].values) * 1.7; S2[k] = (z, g, u)
G2 = prepare(S2); worst = 0.
for n, fn in LEARN.items():
    for g in G:
        Q, P = fn(G[g]["X"], g), fn(G2[g]["X"], g)
        for k, (r, W, mo, ix, i) in G[g]["L"].items(): a = path(W, Q[:, i], mo, g); b = path(G2[g]["L"][k][1], P[:, i], mo, g); m = ix < T0; worst = max(worst, np.abs(a - b)[m].max())
print("largest change of an earlier holding when later prices change", worst); save("check", dict(engine_difference=bad, causality=worst, markets=len(K)))
