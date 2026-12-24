"""Do the C1-C3 tests raise false alarms, and do they find planted trends? Real volatility and links between markets kept; the sign of each day's move is drawn anew (same draw for all markets of a class that day)."""
from port import *; import time, copy
@njit(cache=True)
def plant(e, sd, k, phi):
    o = np.empty(len(e)); f = 0.
    for t in range(len(e)):
        o[t] = e[t] + (k * f * sd[t] if sd[t] == sd[t] else 0.); s = sd[t] if sd[t] == sd[t] else 1e9; f = phi * f + (1 - phi) * o[t] / s
    return o
M = markets(); M['coins'] = M['coins'][::5]; O = {}; t0 = time.time()
for kind, k, mu in (('none', 0., 0.), ('drift only', 0., 1.), ('weak trend memory', .15, 0.), ('middle', .3, 0.), ('strong', .45, 0.)):
    H = []; S = []; N = 30 if kind != 'none' else 100
    for w in range(N if len(sys.argv) < 2 else 2):
        g = np.random.default_rng(1000 + w); W = {}
        for c in M:
            days = pd.date_range('1928-01-01', END); s = pd.Series(g.choice([-1., 1.], len(days)), days); W[c] = []
            for m in M[c]:
                x = copy.copy(m); d = m.r.mean(); x.r = np.maximum(plant(mu * d + (m.r - d) * s.reindex(m.ix).values, m.sd, k, .5 ** (1 / 40)), -.95); x.z = z_mom(x.r, 30) if c == 'coins' else z_gap(x.r, 50, 200); W[c].append(x)
        Us = {u: universe(W, *v) for u, v in UNI.items()}; S.append(np.mean([(lambda x: x.mean() / x.std() * m.ppy ** .5)(m.run(F_on(m.z, m.two))[0]) for c in W for m in W[c]])); H.append([q for f in (compare(W, F_prop), compare(W, F_abst), rank_test(Us)) for q in (f['est'], f['se'], f['p'])])
    H = np.array(H); O[kind] = {n: dict(mean=round(H[:, 3 * i].mean(), 3), spread=round(H[:, 3 * i].std(), 3), stated_se=round(H[:, 3 * i + 1].mean(), 3), found=round((H[:, 3 * i + 2] < .05).mean(), 3)) for i, n in enumerate(('C1', 'C2', 'C3'))} | dict(old_sharpe=round(np.mean(S), 3)); O[kind]['worlds'] = N; print(kind, O[kind], round(time.time() - t0), flush=True); save('controls_panel', O)
save('controls_panel', O)
