"""Smallest yearly gain each main test passes 80% of the time, under its own stopping rule. Made-up Gaussian daily differences only."""
import math, json, numpy as np
ALPHA, NSTAR, N = .05, 365, 4000
def passes(g, sd, days, seed=1):
    r = np.random.default_rng(seed); n = np.arange(1, days+1); out = 0
    for _ in range(N//500):
        y = r.normal(g/36500, sd/100/math.sqrt(365), (500, days)); m = y.cumsum(1)/n; s = np.sqrt(np.maximum(((y**2).cumsum(1)-n*m**2)/np.maximum(n-1,1), 1e-18))
        rr = (-2*math.log(ALPHA)+math.log(-2*math.log(ALPHA)+1))/NSTAR
        h = s*np.sqrt(2*(n*rr+1)/(n*n*rr)*np.log(np.sqrt(n*rr+1)/ALPHA)); out += ((m-h > 0) & (n >= 60)).any(1).sum()
    return out/N
def solve(f, lo, hi):
    for _ in range(14):
        mid = (lo+hi)/2; lo, hi = (mid, hi) if f(mid) else (lo, mid)
    return round((lo+hi)/2, 1)
sdV1 = solve(lambda sd: passes(3, sd, 365) > .10, 1, 10)          # prereg: a 3-point gain passes within a year about 1 time in 10
sdL = round(1.0285*math.sqrt(9.75), 1)                            # LONGSTATE.json: equal_vol_se 1.03 over Oct 2015-Jun 2025
res = {}
for name, sd in (("FWD-V1", sdV1), ("FWD-LONG200", sdL)):
    res[name] = dict(yearly_noise_points=sd, rule_80pct={f"{y}y": solve(lambda g: passes(g, sd, 365*y) < .8, 0, 60) for y in (1,2,5)},
                     single_look_80pct={f"{y}y": round(2.49*sd/math.sqrt(y), 1) for y in (1,2,5)})
json.dump(res, open("power.json","w"), indent=1); print(res)
