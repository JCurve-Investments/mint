"""Engine agreement and look-ahead test. No outcome is computed."""
from cands import *; from cands import _liq; import time
M = real(); b = mint(M); a = acct(M, bdd=.15); print("own simulator against dd.py, largest difference", np.abs(a["wb"] - b["wb"]).max(), np.abs(a["wg"] - b["wg"]).max())
rng = np.random.default_rng(3); F = {n: f for n, f in CANDS.items()} | {f"{a}/{k}": f for a, d in NEIGH.items() for k, f in d.items()}; A = {k: f(M) for k, f in F.items()}; H = hours()
for d in (900, 1700, 2600, 3300):
    N = make(M.p6.copy(), M.t6, M.pg.copy(), M.dec, M.ir, M.fund); t = 4 * d + 2; N.p6[t + 1:] *= np.exp(np.cumsum(rng.normal(0, .03, len(N.p6) - t - 1))); N.pg[d:] *= np.exp(np.cumsum(rng.normal(0, .02, M.n - d))); x = H.copy(); k = x.index > M.t6[t]; x.loc[k, "v"] *= np.exp(rng.normal(0, 1, k.sum()))
    _liq[RAW + "/spot/BTCUSDT-1h-*.zip"] = x
    for n, f in F.items():
        c = f(N); u = np.abs(c["wb"][:t + 1] - A[n]["wb"][:t + 1]).max(); v = np.abs(c["wg"][:d] - A[n]["wg"][:d]).max(); ch = np.abs(c["wb"][t + 1:] - A[n]["wb"][t + 1:]).max()
        if u > 1e-12 or v > 1e-12: print("LOOKS AHEAD", n, d, u, v)
        assert ch > 0
    _liq[RAW + "/spot/BTCUSDT-1h-*.zip"] = H
print("look-ahead test done on", len(F), "rules, 4 marks")
for n, f in CANDS.items(): t = time.time(); f(M); print(n, round(time.time() - t, 2), "s")
