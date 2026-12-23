"""Method checks only, no new exam: (1) circularly shifted real clues give the null spread of the link; (2) a planted clue of known strength must be seen."""
from run import *
O = {}
def shifted(n, s, e, N=200):
    a = CLUE[n][0]; x = get(n)[s:e].dropna(); g = np.random.default_rng(7); w = link(x, a, s, e, B=20)["link"]; Q = []
    for k in g.integers(180, len(x) - 180, N): Q.append(link(pd.Series(np.roll(x.values, k), x.index), a, s, e, B=2)["link"])
    Q = np.array(Q); return dict(link=w, null_mean=Q.mean(), null_sd=Q.std(), p_shift=float((Q >= w).mean()))
for n in ("hash", "adr", "iss", "gbtcR"): O[n] = dict(practice=shifted(n, CLUE[n][1], str(pd.Timestamp(CLUE[n][2]) - 32 * D)[:10]), exam=shifted(n, CLUE[n][2], CLUE[n][3])); print(n, O[n], flush=True)
l, v, C = base("btc"); y = ((l.shift(-5) - l) / (v * 5 ** .5))["2021-01-01":]; z = nrank(y.values); hit = {}
for r in (0., .1, .15, .2): X = noisy(z, r, np.random.default_rng(3), 5, 100); hit[r] = [float(np.mean([link(pd.Series(q, y.index), "btc", "2021-01-01", "2025-06-30", B=300)["p"] < .05 for q in X]))]; print(r, hit[r], flush=True)
O["share_seen_at_planted_link"] = hit; out("check", O)
