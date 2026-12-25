"""Typical and bad ten-year worst fall at equal risk (10% a year) in made-up worlds: MINT's rule, no brake, constant risk, floor, best planner."""
from headroom import *
O = {}
for nm, K, st, m in (("coin fitted", COIN, ("W", 20, 1.), .3), ("bitcoin-like", COIN, ("W", 40, 2.), 1.), ("no trend, premium .5", COIN, ("W", 20, 0.), .5), ("nothing", COIN, ("W", 20, 0.), 0.), ("other fitted", GOLD, ("W", 80, .25), .3)):
    r, D = world(K, *st, m, yrs=11, n=1500, seed=21); v = vols(r); x = stand(r, v); p = K["ppy"]; s = signal(r, K); B = belief(x, p, *st, m); R = {"MINT": mintrule(r, v, K)[0], "no brake": mintrule(r, v, K, brake=(9., 1.))[0], "floor .5": mintrule(r, v, K, sig=.5 + .5 * s)[0], "constant risk": mintrule(r, v, K, sig=np.ones_like(r), brake=(9., 1.))[0], "best planner": policy(r, v, B, K, *st, m, .04)[0]}; q = {}
    for k, o in R.items(): z = o[250:]; sd = z.std(); f = 100 * mdd(z.T / sd * .10 / p ** .5) if sd > 0 else np.zeros(1); q[k] = dict(sharpe=float(z.mean() / sd * p ** .5) if sd > 0 else 0, typical_fall=float(np.median(f)), bad_fall=float(np.quantile(f, .95)))
    O[nm] = q; print(nm, {k: [round(y, 2) for y in a.values()] for k, a in q.items()}, flush=True)
save("falls_worlds", O)
