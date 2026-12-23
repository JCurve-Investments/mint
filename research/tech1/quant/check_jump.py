"""Does the jump model find planted regimes, and what would knowing them be worth?"""
from qlib import *
rng = np.random.default_rng(960002); ix = pd.bdate_range("2003-01-01", "2018-12-31"); T = len(ix); acc, base, Z_ = [], [], {n: [] for n in ("ref", "gate", "alone", "oracle gate")}
for _ in range(24):
    s = np.zeros(T, int); q = (.004, .01)
    for t in range(1, T): s[t] = s[t - 1] ^ (rng.random() < q[s[t - 1]])
    e = rng.standard_t(5, T) / (5 / 3) ** .5 * .01; c = pd.Series(100 * np.exp(np.cumsum(np.where(s == 1, -.0015 + 2 * e, .0005 + .8 * e))), ix); f = jump(c, False, gate=False); k = ix >= "2009-01-01"; acc.append([(f[k] == 1 - s[k]).mean(), np.corrcoef(f[k], 1 - s[k])[0, 1]])
    for n, w in {"ref": ref(c, False), "gate": jump(c, False), "alone": f, "oracle gate": ref(c, False) * (1 - s)}.items(): Z_[n].append(pan_run(c, w, .0005)["2009-01-01":])
B = {n: pd.concat(v, axis=1).mean(axis=1) for n, v in Z_.items()}; save("check_jump", dict(accuracy_corr=np.mean(acc, 0).tolist(), sharpe={n: S252(b) for n, b in B.items()}, gain={n: months_boot(B["ref"], b) for n, b in B.items() if n != "ref"}))
