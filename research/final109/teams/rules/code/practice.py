"""Practice on made-up markets: does the paired panel see a true gain of the size that pays, and does it cry wolf? usage: practice.py"""
from rl import *
from numba import njit
from timing import run, rs, HALFT
@njit(cache=True)
def world(eps, f, sg, beta, d1, d2, spread):
    """Prices whose drift depends on the age of the 30-day signal: d1 a day in units of volatility in the first ten days, d2 afterwards."""
    T, n = eps.shape; l = np.zeros((T, n)); age = np.zeros(n)
    for t in range(1, T):
        for j in range(n):
            on = t > 31 and l[t - 1, j] > l[t - 31, j]; age[j] = age[j] + 1 if on else 0; m = 0. if not on else (d1 + spread[j] if age[j] <= 10 else d2); s = sg[t, j]; l[t, j] = l[t - 1, j] + s * (m + beta * f[t] + (1 - beta ** 2) ** .5 * eps[t, j])
    return l
def make(seed, d1, d2, sp=0., n=150, T=1825):
    g = np.random.default_rng(seed); t5 = lambda k: np.clip(g.standard_t(4, size=k) / 2 ** .5, -8, 8); f = t5(T); eps = t5((T, n)); h = np.zeros((T, n)); c = 0.; q = np.zeros(n); a, b1 = g.normal(size=T) * .12, g.normal(size=(T, n)) * .12
    for t in range(1, T): c = .97 * c + a[t]; q = .97 * q + b1[t]; h[t] = c + q
    sg = .05 * np.exp(h - .5) * np.exp(g.normal(size=n) * .3); return np.exp(np.clip(world(eps, f, np.minimum(sg, .25), .7, d1, d2, g.normal(size=n) * sp), -12, 12))
IX = pd.date_range("2016-01-01", periods=1825)
def test(seed, d1, d2, sp=0., B=300, n=150):
    X = make(seed, d1, d2, sp, n); T_ = {}
    for j in range(X.shape[1]): c = pd.Series(X[:, j], IX); o = c.values > c.shift(30).values; T_[str(j)] = sums(run(c, rs(HALFT, 10)(c, o), .0015, 0.)[200:], run(c, o, .0015, 0.)[200:])
    dr = draws(T_, 365, B); k = klass(dr); x, _ = predict({"coins": k}, "coins"); s = summ(KB * x); return float(np.mean(dr[0])) * KB, s["est"], s["se"], s["upper95"], k["mean"] * KB, k["se"] * KB, k["tau"] * KB
if __name__ == "__main__":
    base = 10_900_000; O = {}; cal = {}
    for d1 in (.08, .04, .0, -.04): cal[d1] = float(np.mean([test(base + i, d1, .08, B=20)[0] for i in range(1, 9)])); print("drift", d1, "true points", round(cal[d1], 2), flush=True)
    ks = sorted(cal, key=lambda k: cal[k]); need = lambda y: float(np.interp(y, [cal[k] for k in ks], ks))
    for nm, y, sp in (("same as the old rule", 0., 0.), ("+.10", .1, 0.), ("+.5", .5, 0.), ("+1", 1., 0.), ("0, markets truly differ", 0., .06)):
        d1 = need(y); R = np.array([test(base + 100 + i, d1, .08, sp) for i in range(40)]); tr = R[:, 0].mean(); O[nm] = dict(drift=d1, true=float(tr), mean_est=float(R[:, 1].mean()), claimed_se=float(R[:, 2].mean()), class_se=float(R[:, 5].mean()), real_spread=float(R[:, 4].std()), seen=float((R[:, 4] / R[:, 5] > 1.645).mean()), rejected=float((R[:, 3] <= .10).mean()), rejected_on_average=float((R[:, 4] + 1.645 * R[:, 5] <= .10).mean()), true_above_upper=float((R[:, 3] < tr).mean()), tau=float(R[:, 6].mean())); print(nm, {k: round(v, 3) for k, v in O[nm].items()}, flush=True)
    json.dump(dict(calibration={str(k): v for k, v in cal.items()}, worlds=O), open(f"{WD}/practice.json", "w"), indent=1)
