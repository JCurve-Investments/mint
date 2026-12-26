"""Part 1. What Sharpe does '30% a year with a worst fall below 1%' need? Formula and transfer matrix, no simulation (simulation only checks them)."""
import sys, json, numpy as np, pandas as pd
from scipy.optimize import brentq
from scipy.integrate import quad
from scipy.stats import norm, t as tdist
R = {}
# ---- continuous marking: E exp(-q tau) for the first fall of size D (log) below the peak, drift m, vol s; inverted by Talbot
def lap(q, m, s, D):
    a = m / s**2; g = np.sqrt(a * a + 2 * q / s**2 + 0j); z = g * D          # scaled to avoid overflow
    return 2 * np.exp(-z - a * D) / ((1 + np.exp(-2 * z)) - (a / g) * (1 - np.exp(-2 * z)))
def surv_cont(T, m, s, D, n=40):
    k = np.arange(1, n); th = k * np.pi / n; r = 2 * n / (5 * T)
    p = r * th * (1 / np.tan(th) + 1j); sig = th + (th / np.tan(th) - 1) / np.tan(th)
    F = lambda q: (1 - lap(q, m, s, D)) / q
    return (r / n) * (0.5 * np.exp(r * T) * F(np.array([r + 0j]))[0].real + np.sum((np.exp(T * p) * F(p) * (1 + 1j * sig)).real))
# ---- marking every dt years: chain of the distance y below the peak, on Gauss points of (0,D) plus an atom at 0
def surv_disc(T, m, s, D, per, nu=None, n=80, rho=None):
    n = int(max(n, min(3 * D * per**.5 / s, 700))); x, w = np.polynomial.legendre.leggauss(n); x = D * (x + 1) / 2; w = w * D / 2; mu, sd = m / per, s / per**.5
    if nu: c = sd / np.sqrt(nu / (nu - 2)); pdf = lambda z: tdist.pdf((z - mu) / c, nu) / c; sf = lambda z: tdist.sf((z - mu) / c, nu)
    else: pdf = lambda z: norm.pdf(z, mu, sd); sf = lambda z: norm.sf(z, mu, sd)
    y = np.r_[0, x]; P = np.empty((n + 1, n + 1)); P[:, 0] = sf(y); P[:, 1:] = pdf(y[:, None] - x[None]) * w
    return np.linalg.matrix_power(P, int(round(T * per)))[0].sum()
def need(growth, fall, T, p, per=None, cash=0.0, nu=None):
    m, D = np.log(1 + growth), -np.log(1 - fall)
    f = (lambda s: surv_cont(T, m, s, D)) if per is None else (lambda s: surv_disc(T, m, s, D, per, nu))
    grid = np.geomspace(m / 40, m / .3, 60); v = np.array([f(s) for s in grid]); i = np.flatnonzero(v < p)[0]
    s = brentq(lambda s: f(s) - p, grid[max(i - 1, 0)], grid[i]); return (m + s * s / 2 - np.log(1 + cash)) / s, s
# ---- best sizing under a hard floor (never more than d below the peak), continuous paths: long-run log growth g solves
#      integral_{r/g}^{1} 2(gu-r)/(u(S^2-2(gu-r))) du = -ln(1-d);  r=0 gives g = d S^2/2
def floor_sharpe(growth, d, r):
    g = np.log(1 + growth)
    h = lambda S: quad(lambda u: 2 * (g * u - r) / (u * (S * S - 2 * (g * u - r))), max(r / g, 1e-12), 1)[0] + np.log(1 - d)
    return brentq(h, np.sqrt(2 * (g - r)) * 1.0001, 200)
def sim(m, s, D, T, per, n, seed, nu=None, rho=0.0, garch=False, smart=None):
    g = np.random.default_rng(seed); N = int(T * per); X = np.zeros(n); M = np.zeros(n); W = np.zeros(n); z0 = np.zeros(n); h = np.ones(n)
    for _ in range(N):
        e = g.standard_normal(n) if nu is None else g.standard_t(nu, n) / np.sqrt(nu / (nu - 2))
        if garch: x = np.sqrt(h) * e; h = .02 + .08 * x * x + .90 * h; e = x
        z = rho * z0 + np.sqrt(1 - rho**2) * e; z0 = z
        X += m / per + s / per**.5 * z; M = np.maximum(M, X); W = np.maximum(W, M - X)
    return W, X

if __name__ == "__main__":
    # validation
    V = {}; D = .02; s = .05; k = np.arange(60)
    V["zero drift, closed series against inversion"] = [float((4 / np.pi * ((-1.)**k / (2 * k + 1) * np.exp(-(2 * k + 1)**2 * np.pi**2 * s * s * .3 / (8 * D * D))).sum())), float(surv_cont(.3, 1e-9, s, D))]
    m, s, D = .26, .08, .03; a = 2 * m / s**2
    V["mean wait in years, closed form against sum of matrix survival (5000 marks a year)"] = [float((np.exp(a * D) - 1 - a * D) / (a * m)), None]
    x, w = np.polynomial.legendre.leggauss(120); 
    ts = np.linspace(1e-6, 40, 4001); V["mean wait in years, closed form against sum of matrix survival (5000 marks a year)"][1] = float(np.trapezoid([surv_cont(t, m, s, D) for t in ts], ts))
    V["mean wait: closed form against inversion"] = V.pop("mean wait in years, closed form against sum of matrix survival (5000 marks a year)")
    m, s, D = np.log(1.3), np.log(1.3) / 7, -np.log(.99); W, _ = sim(m, s, D, 3, 365, 20000, 1)
    V["daily, Sharpe 7, 3 years: matrix against 20,000 simulated paths"] = [float(surv_disc(3, m, s, D, 365)), float((W < D).mean())]
    W, _ = sim(m, s, D, 3, 365, 20000, 2, nu=4); V["same, fat tails"] = [float(surv_disc(3, m, s, D, 365, 4)), float((W < D).mean())]
    V["200 marks a day against continuous with the textbook correction of 2 x .5826 x one step"] = [float(surv_disc(1, m, s, D, 73000, n=200)), float(surv_cont(1, m, s, D + 2 * .5826 * s / 73000**.5))]
    V["best sizing without cash: root against closed form sqrt(2g/d)"] = [floor_sharpe(.3, .01, 1e-9), float(np.sqrt(2 * np.log(1.3) / -np.log(.99) * 0 + 2 * np.log(1.3) / .01))]
    R["validation"] = V
    # main table
    tab = []
    for T in (1, 3, 5.5, 10):
        for p in (.5, .9):
            row = dict(years=T, chance=p)
            for nm, per in (("continuous", None), ("daily", 365), ("trading days", 252), ("monthly", 12), ("quarterly", 4)): row[nm] = round(need(.3, .01, T, p, per)[0], 2)
            row["daily, above 4% cash"] = round(need(.3, .01, T, p, 365, .04)[0], 2); row["daily, fat tails"] = round(need(.3, .01, T, p, 365, nu=4)[0], 2)
            tab.append(row)
    R["sharpe_needed_30pct_1pct"] = tab
    R["sharpe_needed_other_falls_daily_5.5y_half"] = {f"{int(f*100)}% fall": round(need(.3, f, 5.5, .5, 365)[0], 2) for f in (.01, .02, .03, .05, .10, .15)}
    R["growth_possible_at_sharpe_above_cash_with_1pct_fall_5.5y_half"] = {}
    for S in (1.0, 1.5, 2, 3, 5, 8):   # constant size, cash 4%: largest vol whose daily fall stays below 1% half the time
        f = lambda s: surv_disc(5.5, np.log(1.04) + S * s - s * s / 2, s, -np.log(.99), 365) - .5
        s = brentq(f, 1e-4, .3); R["growth_possible_at_sharpe_above_cash_with_1pct_fall_5.5y_half"][S] = [round(100 * (np.exp(np.log(1.04) + S * s - s * s / 2) - 1), 2), round(100 * s, 2)]
    R["best_possible_sizing_under_hard_floor"] = {f"fall {int(d*100)}%, cash {r}": round(floor_sharpe(.3, d, np.log(1 + r) + 1e-9), 2) for d in (.01, .02, .05, .10) for r in (0, .04)}
    # serial links and volatility clusters: chance of staying under 1% at the size that gives 50% with independent days
    S, s = need(.3, .01, 5.5, .5, 365); m = np.log(1.3); D = -np.log(.99); out = {}
    for lab, kw in {"independent": {}, "AR -0.2": dict(rho=-.2), "AR -0.1": dict(rho=-.1), "AR +0.1": dict(rho=.1), "AR +0.2": dict(rho=.2), "AR +0.3": dict(rho=.3), "volatility clusters": dict(garch=True), "clusters and fat tails": dict(garch=True, nu=6)}.items():
        # scale so that chance is 50%: worst fall depends on m and s, so search s with common random numbers
        g = lambda s: (sim(m, s, D, 5.5, 365, 1500, 5, **kw)[0] < D).mean() - .5
        lo, hi = s * .3, s * 2
        for _ in range(9):
            mid = (lo * hi)**.5
            if g(mid) > 0: lo = mid
            else: hi = mid
        rho = kw.get("rho", 0); q = (lo * hi)**.5; out[lab] = dict(sharpe_from_daily=round((m + q * q / 2) / q, 2), sharpe_from_monthly=round((m + q * q / 2) / (q * np.sqrt((1 + rho) / (1 - rho))), 2))
    R["serial_links_5.5y_half"] = out
    # lopsided payoffs: a steady loss of c a year, wins of equal size at random times. Fall<1% means no gap longer than .01/c
    lop = []
    for lam in (1, 2, 4, 12, 24):
        rng = np.random.default_rng(3); T = 5.5; med = []
        for _ in range(4000):
            n = rng.poisson(lam * T); tt = np.sort(rng.uniform(0, T, n)); med.append(np.diff(np.r_[0, tt, T]).max())
        gap = np.median(med); c = .01 / gap; J = np.exp((np.log(1.3) + c) / lam) - 1
        lop.append(dict(wins_a_year=lam, longest_wait_years=round(float(gap), 2), loss_a_year_pct=round(100 * c, 2), size_of_win_pct=round(100 * J, 1), won_per_dollar_lost=round(lam * J / c, 1), sharpe=round((lam * J - c) / (J * lam**.5), 2)))
    R["lopsided_payoffs"] = lop
    json.dump(R, open(sys.argv[1], "w"), indent=1); print(json.dumps(R, indent=0))
