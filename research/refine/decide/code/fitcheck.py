"""Does the fit find planted drift and stay silent without? Made-up panels with the real panel's shape: shared shocks (link .6 in coins, .3 others), fat tails, changing volatility."""
from fit import *
def world(nm, nd, ppy, H, s, link, rng, fam="W"):
    phi = .5 ** (1 / H); A = ppy ** .5; z = lambda k: rng.standard_t(4, (nd, k)) / 2 ** .5; e = link ** .5 * z(1) + (1 - link) ** .5 * z(nm); lv = np.zeros((nd, nm)); d = np.zeros((nd, nm)); g = rng.normal(size=(nd, nm)) * .06; q = s / A * (1 - phi * phi) ** .5; dn = link ** .5 * rng.normal(size=(nd, 1)) + (1 - link) ** .5 * rng.normal(size=(nd, nm)); st = np.where(rng.random(nm) < .5, 1., -1.); fl = rng.random((nd, nm)) < 1 / H
    d[0] = dn[0] * s / A
    for t in range(1, nd):
        lv[t] = .99 * lv[t - 1] + g[t]
        if fam == "W": d[t] = phi * d[t - 1] + q * dn[t]
        else: st = np.where(fl[t], -st, st); d[t] = st * s / A
    return np.cumprod(1 + np.clip(.01 * np.exp(lv) * (e + d + .3 / A), -.9, 2), 0)
if __name__ == "__main__":
    rng = np.random.default_rng(8); O = {}
    for g, nm, nd, ppy, link in (("coin", 60, 1500, 365, .6), ("other", 60, 5000, 252, .3)):
        for H, s in ((20, 0.), (20, 1.5), (40, 1.), (80, .5)):
            R = []
            for k in range(6):
                p = world(nm, nd, ppy, H, s, link, rng); ix = pd.date_range("2005-01-01", periods=nd, freq="D" if ppy == 365 else "B"); L = [(str(i), scaled(p[:, i]), ix[100:].year.values.astype(np.int64) - 1980, ppy) for i in range(nm)]; L = [(a, x / x.std(), y, q) for a, x, y, q in L]; b = best(grid(L, .3, .2, "W", [0.]), 50); R.append((b["half_life"], b["spread"], b["gain"]))
            O[f"{g} planted half-life {H} spread {s}"] = R; print(g, H, s, [(a, b, round(c, 1)) for a, b, c in R], flush=True)
    save("fitcheck", O)
