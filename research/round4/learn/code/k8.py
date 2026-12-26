"""K8: value of knowing that MINT's income has died. Planned Sharpe .72, swing 14.6%; ten years; death chance h a year; after death Sharpe 0 or -.5; the user moves to T-bills `delay` months after it, and false alarms send him out for a year"""
from eng import *
n, T = 20000, 3650; O = {}; v = .146 / 365 ** .5; g = np.random.default_rng(1)
@njit(cache=True)
def paths(mu, w, e, v, c):
    """growth a year and worst fall of each history; w 0/1 by day"""
    B, T = e.shape; G = np.zeros(B); F = np.zeros(B)
    for b in range(B):
        x = 0.; pk = 0.; f = 0.
        for t in range(T):
            x += c + w[b, t] * (mu[b, t] * v + v * e[b, t] - v * v / 2)
            if x > pk: pk = x
            elif pk - x > f: f = pk - x
        G[b] = x / T * 365; F[b] = 1 - np.exp(-f)
    return G, F
n = 1500; e = g.standard_normal((n, T)).astype(np.float32); s = .72 / 365 ** .5; day = np.arange(T)[None]
for h in (.05, .10):
    for after in (0., -.5):
        d = (g.exponential(1 / h, n) * 365).astype(int)[:, None]; mu = np.where(day < d, s, after / 365 ** .5).astype(np.float32); one = np.ones((n, T), np.float32); G0, F0 = paths(mu, one, e, v, .026 / 365); o = {}
        for lag in (0, 3, 6, 12, 24, 36):
            for fa in (0., .05, .1, .3):
                w = (day < d + lag * 30.4).astype(np.float32)
                if fa:
                    k = g.poisson(fa * 10, n); a = [g.integers(0, T, q) for q in k]
                    for b in range(n):
                        for t in a[b]: w[b, t:t + 365] = 0
                G1, F1 = paths(mu, w, e, v, .026 / 365); o[f"{lag} months late, {fa} false alarms a year"] = [100 * float(G1.mean() - G0.mean()), 100 * float(np.median(F1)), 100 * float(np.median(F0)), 100 * float((G1 - G0).std() / n ** .5)]
        O[f"death {h}, after {after}"] = o; print(h, after, "fall without", round(100 * float(np.median(F0)), 1)); print("   ", {k.replace(" months late,", "m").replace(" false alarms a year", "f"): [round(q[0], 2), round(q[1], 1)] for k, q in o.items()})
save("k8", O)
