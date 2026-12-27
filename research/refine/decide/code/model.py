"""Made-up worlds with a drift that wanders (W) or switches (S); exact filter; best cost-aware holding by dynamic programming; MINT's rule; constant holding."""
from com import *
COIN = dict(ppy=365, vol=.6, tgt=.4, fund=.03, c0=.0008, c1=.02, lag=0, rule="mom", a=30, b=0, cap=.85, sv=.45)
GOLD = dict(ppy=252, vol=.15, tgt=.12, fund=0., c0=.0032, c1=.02, lag=1, rule="ma", a=35, b=140, cap=.85, sv=.30)
def world(K, fam, H, s, m, yrs=40, n=60, seed=1, vol=None):
    """returns (daily returns [T, n], true drift in yearly Sharpe units [T, n]). Volatility: log AR(1), half-life 60 days, spread sv; noise t with 4 degrees."""
    rng = np.random.default_rng(seed); T = yrs * K["ppy"]; phi = .5 ** (1 / H); pv = .5 ** (1 / 60); g = rng.normal(size=(T, n)); e = rng.standard_t(4, (T, n)) / 2 ** .5; f = rng.random((T, n)); z = rng.normal(size=(T, n)); return _w(K["ppy"], vol or K["vol"], K["sv"], pv, phi, 1 / H, s, m, fam == "W", g, e, z, f)
@njit(cache=True)
def _w(ppy, vol, sv, pv, phi, sw, s, m, wand, g, e, z, f):
    T, n = g.shape; r = np.zeros((T, n)); D = np.zeros((T, n)); A = ppy ** .5
    for i in range(n):
        lv = sv * g[0, i]; d = s * z[0, i] if wand else (s if f[0, i] < .5 else -s)
        for t in range(T):
            lv = pv * lv + sv * (1 - pv * pv) ** .5 * g[t, i]
            if t: d = phi * d + s * (1 - phi * phi) ** .5 * z[t, i] if wand else (-d if f[t, i] < sw else d)
            D[t, i] = m + d; r[t, i] = max(-.9, min(2., vol / A * np.exp(lv - sv * sv) * (e[t, i] + D[t, i] / A)))
    return r, D
def vols(r, half=20): return np.stack([ewsd(r[:, i], half) for i in range(r.shape[1])], 1)
def stand(r, v):
    x = np.zeros_like(r); x[1:] = np.clip(r[1:] / np.maximum(v[:-1], 1e-6), -4, 4); return x / x[100:].std()
@njit(cache=True)
def fW(x, phi, s, m):
    """steady filter; belief about TOMORROW's drift, unit-variance daily scale"""
    R = max(1 - s * s, .05); q = s * s * (1 - phi * phi); P = s * s
    for _ in range(5000): P = phi * phi * (P - P * P / (P + R)) + q
    k = P / (P + R); o = np.zeros_like(x)
    for i in range(x.shape[1]):
        d = 0.
        for t in range(x.shape[0]): d = phi * (d + k * (x[t, i] - m - d)); o[t, i] = d
    return o
@njit(cache=True)
def fS(x, sw, s, m):
    R = max(1 - s * s, .05); o = np.zeros_like(x)
    for i in range(x.shape[1]):
        p = .5
        for t in range(x.shape[0]): L = np.exp(2 * s * (x[t, i] - m) / R); p = p * L / (p * L + 1 - p); p = p * (1 - sw) + (1 - p) * sw; o[t, i] = s * (2 * p - 1)
    return o
def belief(x, ppy, fam, H, s, m):
    A = ppy ** .5
    if s == 0: return np.zeros_like(x)
    return fW(x, .5 ** (1 / H), s / A, m / A) if fam == "W" else fS(x, 1 / H, s / A, m / A)
def trans(fam, H, s, ppy, ng=41, known=False):
    """grid of beliefs (daily units) and transition matrix"""
    A = ppy ** .5; s = s / A; phi = .5 ** (1 / H); q, w = np.polynomial.hermite_e.hermegauss(31); w = w / w.sum()
    if s == 0: return np.zeros(1), np.ones((1, 1))
    R = max(1 - s * s, .05)
    if fam == "W":
        P = s * s
        for _ in range(5000): P = phi * phi * (P - P * P / (P + R)) + s * s * (1 - phi * phi)
        k = P / (P + R); sd = s if known else (k * k * phi * phi * (P + R) / (1 - phi * phi)) ** .5; g = np.linspace(-3.5 * sd, 3.5 * sd, ng); nx = phi * g[:, None] + (s * (1 - phi * phi) ** .5 if known else phi * k * (P + R) ** .5) * q[None]; wt = np.repeat(w[None], ng, 0)
    else:
        sw = 1 / H; g = np.linspace(-1, 1, ng) * s * (1 if known else (1 - 2 * sw)); p = (g / s + 1) / 2
        if known: g = np.array([-s, s]); return g, np.array([[1 - sw, sw], [sw, 1 - sw]])
        nx, wt = [], []
        for sg in (1, -1): x = sg * s + R ** .5 * q[None]; L = np.exp(2 * s * x / R); pp = p[:, None] * L / (p[:, None] * L + 1 - p[:, None]); pp = pp * (1 - sw) + (1 - pp) * sw; nx.append(s * (2 * pp - 1)); wt.append(w[None] * (p[:, None] if sg == 1 else 1 - p[:, None]))
        nx, wt = np.concatenate(nx, 1), np.concatenate(wt, 1)
    T = np.zeros((len(g), len(g))); j = np.clip(np.searchsorted(g, nx) - 1, 0, len(g) - 2); f = np.clip((nx - g[j]) / (g[j + 1] - g[j]), 0, 1)
    for a in range(len(g)): np.add.at(T[a], j[a], wt[a] * (1 - f[a])); np.add.at(T[a], j[a] + 1, wt[a] * f[a])
    return g, T
@njit(cache=True)
def _dp(mu, T, u, gam, c, beta, it):
    nb, nu = len(mu), len(u); V = np.zeros((nb, nu)); P = np.zeros((nb, nu), np.int64)
    for _ in range(it):
        Q = np.ascontiguousarray(T) @ V; ch = 0.; V2 = np.zeros((nb, nu))
        for a in range(nb):
            for h in range(nu):
                b = -1e18
                for k in range(nu):
                    x = u[k] * mu[a] - .5 * gam * u[k] ** 2 - c * abs(u[k] - u[h]) + beta * Q[a, k]
                    if x > b + 1e-15: b = x; P[a, h] = k
                V2[a, h] = b
                ch = max(ch, abs(b - V[a, h]))
        V = V2
        if ch < 1e-7: break
    return P
def dp(K, fam, H, s, m, gam, known=False, U=None, nu=31):
    """best holding in risk units (yearly volatility over the target) given belief and present holding"""
    sd = K["vol"] / K["ppy"] ** .5; U = U or K["cap"] * K["vol"] / K["tgt"]; u = np.linspace(0, U * 1.3, nu); g, T = trans(fam, H, s, K["ppy"], known=known); mu = g + m / K["ppy"] ** .5 - K["fund"] / K["ppy"] / sd; c = (K["c0"] + K["c1"] * sd) / sd; return g, u, _dp(mu, T, u, gam, c, .998, 2500)
@njit(cache=True)
def runP(r, v, B, g, u, P, tgtd, cap, fund, c0, c1, lag, clat):
    """apply a policy table. holding w = u x target / volatility, at most cap; volatility drift inside a tenth is left alone"""
    T, n = r.shape; o = np.zeros((T, n)); W = np.zeros((T, n)); nb = len(g); nu = len(u)
    for i in range(n):
        h = 0.; hist = np.zeros(lag + 2)
        for t in range(T - 1 - lag):
            if t >= 200:
                a = 0 if nb == 1 else min(nb - 1, max(0, int(round((B[t, i] - g[0]) / (g[1] - g[0]))))); sc = tgtd / max(v[t, i], 1e-6); j = min(nu - 1, max(0, int(round(h / sc / (u[1] - u[0]))))); k = P[a, j]
                want = min(cap, u[k] * sc)
                if k == j and abs(want - h) <= clat * max(h, .05): want = h
                o[t + 1 + lag, i] -= abs(want - h) * (c0 + c1 * v[t, i]); h = want
            W[t + 1 + lag, i] = h; o[t + 1 + lag, i] += h * (r[t + 1 + lag, i] - fund)
    return o, W
@njit(cache=True)
def runR(r, v, sig, tgtd, cap, fund, c0, c1, lag, band, bdd, bcut):
    """MINT's book"""
    T, n = r.shape; o = np.zeros((T, n)); W = np.zeros((T, n))
    for i in range(n):
        h = 0.; eq = pk = 1.
        for t in range(T - 1 - lag):
            eq *= 1 + W[t, i] * r[t, i]; pk = max(pk, eq)
            if t >= 200:
                w = min(sig[t, i] * min(tgtd / max(v[t, i], 1e-6), 1.) * (bcut if eq < (1 - bdd) * pk else 1.), cap)
                if abs(w - h) > band or (w == 0 and h > 0): o[t + 1 + lag, i] -= abs(w - h) * (c0 + c1 * v[t, i]); h = w
            W[t + 1 + lag, i] = h; o[t + 1 + lag, i] += h * (r[t + 1 + lag, i] - fund)
    return o, W
def signal(r, K):
    p = np.cumprod(1 + r, 0); s = np.zeros_like(p)
    if K["rule"] == "mom": s[K["a"]:] = p[K["a"]:] > p[:-K["a"]]
    else: c = np.vstack([np.zeros((1, p.shape[1])), np.cumsum(p, 0)]); a, b = K["a"], K["b"]; s[b:] = ((c[b + 1:] - c[b + 1 - a:-a]) / a > (c[b + 1:] - c[1:-b]) / b)
    return s
def mintrule(r, v, K, sig=None, brake=(.15, .5), band=.2): return runR(r, v, signal(r, K) if sig is None else sig, K["tgt"] / K["ppy"] ** .5, K["cap"], K["fund"] / K["ppy"], K["c0"], K["c1"], K["lag"], band, *brake)
def policy(r, v, B, K, fam, H, s, m, gam, known=False): g, u, P = dp(K, fam, H, s, m, gam, known); return runP(r, v, B, g, u, P, K["tgt"] / K["ppy"] ** .5, K["cap"], K["fund"] / K["ppy"], K["c0"], K["c1"], K["lag"], .1)
def sharpe(o, ppy): z = o[250:]; return float(z.mean() / z.std() * ppy ** .5)
def facts(r, W, o, ppy):
    """trade facts of a rule: win rate, days, trades a year, give-back share, win over loss, memory of its returns"""
    A = []; yrs = 0
    for i in range(r.shape[1]):
        ok = np.flatnonzero(np.isfinite(r[:, i]) & (np.arange(len(r)) >= 200)); 
        if len(ok) < 100: continue
        a0, a1 = ok[0], ok[-1] + 1; yrs += (a1 - a0) / ppy; w = W[a0:a1, i]; g = np.nan_to_num(w * r[a0:a1, i])
        for a, b in spells(w > 0): c = np.cumsum(g[a:b]); A.append((b - a, o[a0 + a:a0 + b, i].sum(), max(c.max(), 0), max(c.max(), 0) - c[-1]))
    A = np.array(A); w = A[:, 1] > 0; z = np.concatenate([(o[250:, i][np.isfinite(r[250:, i])] / max(np.nanstd(o[250:, i]), 1e-9)) for i in range(r.shape[1])]); z = np.nan_to_num(z - np.nanmean(z)); c = np.r_[0, np.cumsum(z)]; t = np.arange(61, len(z)); mem = float((z[t] * (c[t] - c[t - 60])).mean())
    return dict(win_rate=float(w.mean()), days=float(A[:, 0].mean()), trades_a_year=float(len(A) / yrs), giveback_share=float(A[w, 3].sum() / A[w, 2].sum()), win_over_loss=float(A[w, 1].mean() / -A[~w, 1].mean()), memory_1_60=mem)
