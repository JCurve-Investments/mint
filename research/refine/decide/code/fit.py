"""Pooled likelihood of a wandering (W) and a switching (S) drift on volatility-scaled daily returns. x_t = m_i + d_t + noise."""
from com import *
HL = [5, 10, 20, 40, 80, 160, 320]; SP = [0., .25, .5, .75, 1., 1.5, 2., 3., 4.]; RHO = [-.06, -.03, 0., .03, .06]
@njit(cache=True)
def kal(x, phi, s, M0, tm, ll, yr):
    """x unit variance; states m (constant, prior N(M0, tm^2)) and d (AR1, lasting spread s). Adds log-likelihood to ll by year index."""
    R = max(1 - s * s, .05); q = s * s * (1 - phi * phi); m, d = M0, 0.; a, b, c = tm * tm, 0., s * s
    for t in range(len(x)):
        d *= phi; b *= phi; c = c * phi * phi + q
        S = a + 2 * b + c + R; e = x[t] - m - d; ll[yr[t]] += -.5 * (np.log(S) + e * e / S); k1 = (a + b) / S; k2 = (b + c) / S; m += k1 * e; d += k2 * e; a, b, c = a - k1 * (a + b), b - k1 * (b + c), c - k2 * (b + c)
@njit(cache=True)
def swi(x, stay, s, mg, pg, ll, yr):
    """two states +s / -s with chance stay to remain; m on a grid mg with prior pg"""
    K = len(mg); lw = np.log(pg); p = np.full(K, .5); R = max(1 - s * s, .05); sr = 1 / R
    for t in range(len(x)):
        tot = 0.; mx = -1e300
        for k in range(K):
            q = p[k] * stay + (1 - p[k]) * (1 - stay); a = q * np.exp(-.5 * (x[t] - mg[k] - s) ** 2 * sr); b = (1 - q) * np.exp(-.5 * (x[t] - mg[k] + s) ** 2 * sr); f = a + b; p[k] = a / f; lw[k] += np.log(f)
            if lw[k] > mx: mx = lw[k]
        for k in range(K): tot += np.exp(lw[k] - mx)
        z = mx + np.log(tot)
        for k in range(K): lw[k] -= z
        ll[yr[t]] += z - .5 * np.log(R)
BAD = {"BTC","USDC","BUSD","TUSD","PAX","USDP","USDS","USDSB","FDUSD","DAI","UST","USTC","SUSD","AEUR","EURI","EUR","GBP","AUD","PAXG","WBTC","BTCST","XUSD","USD1","BETH","WBETH","BNSOL","STBT"}
def coins():
    c = pd.read_parquet(f"{RAW}/income/coins.parquet", columns=["s", "date", "c", "qv"]); c = c[c.date < END]; o = {}
    for m, g in c.groupby("s"):
        b = m[:-4]
        if b in BAD or b.endswith(("UP", "DOWN", "BULL", "BEAR")) and b not in ("JUP", "SYRUP") or len(g) < 400 or g.qv.iloc[:90].median() < 1e6: continue
        s = g.set_index("date").c; r = s.pct_change(); r[r > 2] = 0; o["c_" + m] = ((1 + r.fillna(0)).cumprod(), 365, "coin")
    return o
def old():
    P = {k: v for k, v in panel().items() if v[2] != "coin"}; P.update(coins()); return P
def scaled(p, lo=100, clip=4.):
    r = np.r_[np.nan, p[1:] / p[:-1] - 1]; v = ewsd(r); x = np.full(len(p), np.nan); x[1:] = r[1:] / np.maximum(v[:-1], 1e-6); return np.clip(x[lo:], -clip, clip)
def prep(P):
    """name -> (price series, periods, kind). Returns the two groups of scaled returns."""
    G = dict(coin=[], other=[])
    for k, (s, ppy, kind) in P.items():
        if kind in ("fund", "coin") or True:
            x = scaled(s.values.astype(float)); ok = np.isfinite(x); x = x[ok]
            if len(x) < 400 or x.std() == 0: continue
            y = s.index[100:][ok].year.values - 1980; G["coin" if kind == "coin" else "other"].append((k, x / x.std(), y.astype(np.int64), ppy))
    return G
def grid(L, M0y, tmy, fam, rhos=RHO):
    """log-likelihood by (rho, half-life, spread, year), summed over markets"""
    o = np.zeros((len(rhos), len(HL), len(SP), 60))
    for (k, x, y, ppy) in L:
        A = ppy ** .5
        for i, rho in enumerate(rhos):
            z = np.r_[x[0], x[1:] - rho * x[:-1]] / (1 - rho * rho) ** .5
            for j, h in enumerate(HL):
                for l, s in enumerate(SP):
                    if fam == "W": kal(z, .5 ** (1 / h), s / A, M0y / A, tmy / A, o[i, j, l], y)
                    else: g = np.array([-1.5, -.75, 0, .75, 1.5]); w = np.exp(-g * g / 2); swi(z, 1 - 1 / h, s / A, (M0y + tmy * g) / A, w / w.sum(), o[i, j, l], y)
    return o
def best(o, B=1000, seed=1):
    """best setting, likelihood relative to no drift, and spread of the best setting over redrawn years"""
    T = o.sum(-1); i, j, l = np.unravel_index(T.argmax(), T.shape); yrs = np.flatnonzero(np.abs(o).sum((0, 1, 2)) > 0); rng = np.random.default_rng(seed); w = np.stack([np.bincount(rng.integers(0, len(yrs), len(yrs)), minlength=len(yrs)) for _ in range(B)]); Tb = np.tensordot(w, o[..., yrs], (1, 3)); a = Tb.reshape(B, -1).argmax(1); jj, ll = np.unravel_index(a, T.shape)[1:]
    prof = T.max(0) - T[:, 0, 0].max(); draws = np.zeros((len(HL), len(SP))); np.add.at(draws, (jj, ll), 1 / B); return dict(rho=RHO[i] if T.shape[0] == len(RHO) else None, half_life=HL[j], spread=SP[l], gain=float(prof[j, l]), gain_se=float((Tb[:, i, j, l] - Tb[:, i, 0, 0]).std()), profile=prof.round(2).tolist(), draws=draws.round(3).tolist(), mean_spread_draws=float(np.array(SP)[ll].mean()), q_spread=np.quantile(np.array(SP)[ll], [.1, .5, .9]).tolist(), q_half=np.quantile(np.array(HL)[jj], [.1, .5, .9]).tolist())
def acf_blocks(L, edges=((1, 1), (2, 5), (6, 20), (21, 60), (61, 120), (121, 250)), B=500):
    """sum over lags of autocovariance of x (each market's mean removed), market average, with errors from redrawn markets-by-year"""
    o = {}
    for a, b in edges:
        v, w, yy = [], [], []
        for k, x, y, ppy in L:
            z = x - x.mean(); c = np.r_[0, np.cumsum(z)]; n = len(z); t = np.arange(b, n); s = c[t - a + 1] - c[t - b]; u = z[t] * s; g = pd.Series(u).groupby(y[t]).agg(["sum", "size"]); v.append(g["sum"]); w.append(g["size"])
        V = pd.concat(v, axis=1).fillna(0).sum(axis=1); N = pd.concat(w, axis=1).fillna(0).sum(axis=1); m = V.sum() / N.sum(); rng = np.random.default_rng(2); i = rng.integers(0, len(V), (B, len(V))); q = V.values[i].sum(1) / N.values[i].sum(1); o[f"{a}-{b}"] = [float(m / (b - a + 1)), float(q.std() / (b - a + 1))]
    return o
if __name__ == "__main__":
    import time; t0 = time.time(); P = old(); G = prep(P); O = {}
    for g, L in G.items():
        mu = np.array([x.mean() * p ** .5 for _, x, _, p in L]); se = np.array([(p / len(x)) ** .5 for _, x, _, p in L]); M0 = float(np.average(mu, weights=1 / se ** 2)); tm = float(max(mu.var() - (se ** 2).mean(), .04) ** .5); O[g] = dict(markets=len(L), days=int(sum(len(x) for _, x, _, _ in L)), mean_sharpe=M0, spread_of_means=tm, autocov=acf_blocks(L))
        for fam in "WS": o = grid(L, M0, tm, fam); O[g][fam] = best(o); b = O[g][fam]; print(g, fam, {k: v for k, v in b.items() if k not in ("profile", "draws")}, round(time.time() - t0), flush=True); print(pd.DataFrame(b["profile"], HL, SP).round(1).to_string())
        print(g, {k: v for k, v in O[g].items() if k not in "WS"})
    save("fit", O)
