"""TECH-1 quant methods, shared code (PREREG_QUANT.md). Data end 2025-06-30."""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "confidence"), os.path.join(HERE, "..")]
from base4 import *
from numba import njit
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/out"; T1R = f"{RAW}/tech1"; os.makedirs(OUT, exist_ok=True)
def save(n, r): json.dump(r, open(f"{OUT}/{n}.json", "w"), indent=1, default=lambda o: round(float(o), 5)); print("##", n, json.dumps(r, default=lambda o: round(float(o), 3)), flush=True)
# ------------------------------------------------------------------ prices
def repair(c):
    """Bad ticks take the previous price; daily log moves limited to 30%."""
    c = c.copy()
    for _ in range(2): r = np.log(c).diff(); v = r.ewm(halflife=40, min_periods=30).std().shift(1); k = (r.abs() > 6 * v) & (r.abs() > .03) & ((r + r.shift(-1)).abs() < .3 * r.abs()); c[k] = c.shift(1)[k]
    r = np.log(c).diff().clip(-.3, .3).fillna(0); return np.exp(r.cumsum()) * c.iloc[0]
def group(m): return "fx" if m.endswith("=X") or m[:2] in ("6A", "6B", "6C", "6E", "6J", "6M", "6N", "6S", "ZF", "ZT", "ZN", "ZB") and m.endswith("=F") else "com" if m.endswith("=F") else "eq"
def markets(role):
    y = pd.read_parquet(f"{T1R}/yahoo.parquet", columns=["date", "adj", "m", "kind", "role"]); y = y[(y.date < END) & (y.role == role) & (y.kind == "other")]; O = {}
    for m, g in y.groupby("m"): c = g.set_index("date").adj; c = c[c > 0]; c = c[~c.index.duplicated()]; c.index = c.index.astype("datetime64[ns]"); O[m] = repair(c)
    return O
# ------------------------------------------------------------------ simulators
def ewvol(x): r = np.r_[np.nan, x[1:] / x[:-1] - 1]; return pd.Series(r ** 2).ewm(alpha=1 - F.LAM, min_periods=30).mean().values ** .5
@njit(cache=True)
def _sim(r, f, s, v, delay, brake, c0, c1, part):
    n = len(r); H = np.zeros(n); C = np.zeros(n); held = 0.; prev = 0.; eq = 1.; pk = 1.; was = False
    for i in range(n):
        if i and brake: eq *= 1 + (prev if delay else held) * r[i]; pk = max(pk, eq)
        w = min(f[i] * s[i] * (.5 if brake and eq < .85 * pk else 1.), .85 if brake else 9.); prev = held; on = f[i] > 0
        if part > 0: new = held + part * (w - held)
        elif abs(w - held) > .2 or on != was: new = w
        else: new = held
        C[i] = abs(new - held) * (c0 + c1 * v[i]); held = new; was = on; H[i] = held
    return H, C
def btc_run(p, fun, cost=1., part=0.):
    """fun(q, h) -> f on the daily decision times. Same marking as version 1's four books."""
    assert CAP == .85; O = {}
    for h in HOURS:
        q = p[p.index.hour == h]; x = q.values; v = ewvol(x); s = np.where(np.isfinite(v), np.minimum(.4 / (np.nan_to_num(v, nan=1.) * ann), 1.), 0.); H, C = _sim(np.r_[0., x[1:] / x[:-1] - 1], np.asarray(fun(q, h), float), s, np.nan_to_num(v, nan=.04), 0, 1, .0008 * cost, .02 * cost, part)
        hh = pd.Series(H, q.index).reindex(p.index).ffill().shift(1).fillna(0); c = pd.Series(C, q.index).reindex(p.index).fillna(0); O[h] = day(hh * p.pct_change().fillna(0) - c - hh * .03 / 1460)
    return pd.DataFrame(O).mean(axis=1)
def gold_run(g, fun, cost=1., part=0.):
    x = g.values; v = ewvol(x); s = np.where(np.isfinite(v), np.minimum(.12 / (np.nan_to_num(v, nan=1.) * 252 ** .5), 1.), 0.); r = np.r_[0., x[1:] / x[:-1] - 1]; H, C = _sim(r, np.asarray(fun(g, 0), float), s, np.nan_to_num(v, nan=.01), 1, 1, .0012 * cost, .02 * cost, part)
    H = pd.Series(H, g.index); return H.shift(2).fillna(0) * r - pd.Series(C, g.index).shift(1).fillna(0)
def pan_run(c, f, fee, part=0.):
    """One panel market: net daily result at 10% usual yearly risk."""
    x = c.values; v = ewvol(x); u = pd.Series(v).expanding(60).median().values; ok = np.isfinite(u); s = np.where(ok, np.minimum(.8 * np.nan_to_num(u, nan=1.) / np.nan_to_num(v, nan=1.), 1.), 0.); r = np.r_[0., x[1:] / x[:-1] - 1]; H, C = _sim(r, np.asarray(f, float), s, np.nan_to_num(v), 1, 0, fee, 0., part)
    H = pd.Series(H, c.index); k = (.1 / 252 ** .5 / pd.Series(u, c.index)).shift(2); return ((H.shift(2) * r - pd.Series(C, c.index).shift(1)) * k)
def fee(m): return .0004 if m.endswith("=F") or m.endswith("=X") else .0005
# ------------------------------------------------------------------ signals: fun(price series, bars a year, delay) -> f
def ref(c, btc): return (c.values > c.shift(30).values).astype(float) if btc else gold_on(c).astype(float)
rnk = lambda s, w, m: s.rolling(w, min_periods=m).rank(pct=True)
def fip(c, btc, years=1.):
    N = 365 if btc else 252; w = int(N * years); r = np.log(c).diff(); i = np.sign(np.log(c).diff(w)) * ((r < 0).astype(float).rolling(w).mean() - (r > 0).astype(float).rolling(w).mean()); a = rnk(-i, 5 * N, 250); f0 = ref(c, btc); return np.where(a.isna(), f0, f0 * np.minimum(2 * a, 1.5))
def high52(c, btc, k=.5): N = 365 if btc else 252; v = ewvol(c.values) * N ** .5; h = c.rolling(N, min_periods=N).max().values; return np.where(np.isfinite(h) & np.isfinite(v), (np.log(np.nan_to_num(h, nan=1.) / c.values) < k * v).astype(float), ref(c, btc))
def valmom(c, btc, years=5):
    N = 365 if btc else 252; l = np.log(c); a = l.rolling(N, min_periods=N // 2).mean().shift(int(N * (years - .5))) - l; k = a.expanding(N).rank(pct=True); f0 = ref(c, btc); return np.where(k.isna(), f0, .5 * f0 + .5 * k.fillna(0))
SP = np.array([5, 10, 20, 30, 40, 60, 90, 120, 180, 250, 375, 500])
@njit(cache=True)
def _exp(P, z, cz, lag, eta, share):
    T, n = P.shape; w = np.ones(n) / n; f = np.zeros(T)
    for t in range(T):
        if t > lag:
            for i in range(n):
                a = P[t - lag, i] * z[t] - cz[t] * abs(P[t - lag, i] - P[t - lag - 1, i]); w[i] *= np.exp(eta * (min(max(a, -3.), 3.) / 6))
            w /= w.sum(); w = (1 - share) * w + share / n
        f[t] = (w * P[t]).sum()
    return f
def experts(c, btc, mult=1., cost=None, eta=None):
    x = c.values; P = np.column_stack([np.r_[np.zeros(min(k, len(x))), (x[k:] > x[:-k]).astype(float)] for k in SP]); v = np.nan_to_num(np.r_[np.nan, ewvol(x)[:-1]], nan=np.inf); z = np.r_[0., np.diff(np.log(x))] / v; return _exp(P, z, (.001 if btc else .0005) / v, 1 if btc else 2, mult * (8 * np.log(12) / 1000) ** .5 if eta is None else eta, 1 / 250)
# ---- jump model
@njit(cache=True)
def _path(X, M, lam):
    T = len(X); V = np.zeros((T, 2)); B = np.zeros((T, 2), np.int8)
    for t in range(T):
        for k in range(2):
            e = .5 * ((X[t] - M[k]) ** 2).sum()
            if t: a, b = V[t - 1, k], V[t - 1, 1 - k] + lam; B[t, k] = k if a <= b else 1 - k; e += min(a, b)
            V[t, k] = e
    S = np.zeros(T, np.int8); S[-1] = 0 if V[-1, 0] <= V[-1, 1] else 1
    for t in range(T - 1, 0, -1): S[t - 1] = B[t, S[t]]
    on = np.zeros(T, np.int8)
    for t in range(T): on[t] = 0 if V[t, 0] <= V[t, 1] else 1
    return S, on, V[-1].min()
@njit(cache=True)
def _fit(X, lam, seed):
    np.random.seed(seed); best = 1e18; BM = np.zeros((2, X.shape[1])); BS = np.zeros(len(X), np.int8)
    for _ in range(10):
        M = np.zeros((2, X.shape[1])); M[0] = X[np.random.randint(len(X))]; d = ((X - M[0]) ** 2).sum(1); M[1] = X[min(np.searchsorted(np.cumsum(d) / d.sum(), np.random.random()), len(X) - 1)]; old = 1e18
        for _ in range(40):
            S, o, J = _path(X, M, lam)
            if J >= old - 1e-9: break
            old = J
            for k in range(2):
                if (S == k).any():
                    for j in range(X.shape[1]): M[k, j] = X[S == k, j].mean()
        S, o, J = _path(X, M, lam)
        if J < best: best = J; BM[:] = M; BS[:] = S
    return BM, BS
def jump(c, btc, lam=50., gate=True):
    r = np.log(c).diff().fillna(0); dn = r.clip(upper=0) ** 2; e = lambda s, h: s.ewm(halflife=h, min_periods=60).mean(); d = lambda h: np.sqrt(e(dn, h)) + 1e-6; X = np.column_stack([np.log(d(10)), e(r, 20) / d(20), e(r, 60) / d(60)]); R = r.values; Y = c.index.year.values; f0 = ref(c, btc); bull = np.full(len(c), np.nan); ok = 60
    for y in np.unique(Y):
        i = np.flatnonzero(Y == y); b = i[0]; a = max(ok, b - 3000)
        if b - a < 500: continue
        mu, sd = X[a:b].mean(0), X[a:b].std(0); Z_ = (X[a:i[-1] + 1] - mu) / sd; M, S = _fit(Z_[:b - a], lam, 7)
        if (S == 0).all() or (S == 1).all(): bull[i] = 1; continue
        up = int(R[a:b][S == 1].mean() > R[a:b][S == 0].mean()); bull[i] = (_path(Z_, M, lam)[1][b - a:] == up)
    return np.where(np.isnan(bull), f0, (f0 if gate else 1.) * np.nan_to_num(bull))
# ---- rule universe
@njit(cache=True)
def _hold(sig, hold, conf):
    """hold 0: neutral when no signal; -1: keep last; >0: fixed number of bars. conf: signal must have lasted conf bars."""
    T = len(sig); o = np.zeros(T, np.int8); cur = 0; left = 0; run = 0
    for t in range(T):
        run = run + 1 if t and sig[t] == sig[t - 1] else 1; s = sig[t] if run >= conf else 0
        if hold == 0: o[t] = s; continue
        if hold == -1:
            if s != 0: cur = s
        else:
            if cur != 0 and left == 0: cur = 0
            if cur == 0 and s != 0: cur = s; left = hold
            left = max(left - 1, 0)
        o[t] = cur
    return o
@njit(cache=True)
def _filter(l, v, x, y):
    T = len(l); o = np.zeros(T, np.int8); hi = lo = l[0]; cur = 0
    for t in range(T):
        hi = max(hi, l[t]); lo = min(lo, l[t]); X = x * v[t]; Y = y * v[t]
        if not np.isfinite(X): hi = lo = l[t]; continue
        if cur <= 0 and l[t] - lo > X: cur = 1; hi = l[t]
        elif cur >= 0 and hi - l[t] > X: cur = -1; lo = l[t]
        elif cur == 1 and hi - l[t] > Y: cur = 0; lo = l[t]; hi = l[t]
        elif cur == -1 and l[t] - lo > Y: cur = 0; hi = l[t]; lo = l[t]
        o[t] = cur
    return o
def rules(c):
    x = c.values; l = np.log(x); v = ewvol(x); S = pd.Series(x); O = []; sg = lambda d, b: (np.where(d > b, 1, 0) - np.where(d < -b, 1, 0)).astype(np.int8)
    with np.errstate(invalid="ignore"):
        ma = {n: np.log(S.rolling(n).mean().values) for n in (1, 2, 5, 10, 15, 20, 30, 50, 75, 100, 150, 200, 250)}
        for a in (1, 2, 5, 10, 15, 20, 30, 50, 75, 100):
            for b in (5, 10, 20, 30, 50, 75, 100, 150, 200, 250):
                if a < b:
                    for k in (0., .5, 1., 2., 4.):
                        s = sg(ma[a] - ma[b], k * v)
                        for cf in (1, 2, 4): O.append(_hold(s, 0, cf))
        for n in (5, 10, 15, 20, 30, 50, 75, 100, 150, 200, 250):
            h, w = np.log(S.shift(1).rolling(n).max().values), np.log(S.shift(1).rolling(n).min().values)
            for k in (0., .5, 1.):
                s = (np.where(l > h + k * v, 1, 0) - np.where(l < w - k * v, 1, 0)).astype(np.int8)
                for hd in (-1, 5, 10, 25, 50): O.append(_hold(s, hd, 1))
        G = (1., 1.5, 2., 3., 4., 5., 6., 8., 10., 12., 15., 20.)
        for a in G:
            s = _filter(l, v, a, 1e9); O.append(s); e = s * np.r_[1, s[1:] != s[:-1]].astype(np.int8)
            for hd in (5, 10, 25, 50): O.append(_hold(e, hd, 1))
            for b in G:
                if b < a: O.append(_filter(l, v, a, b))
        for n in (2, 5, 10, 15, 20, 30, 40, 60, 90, 120, 180, 250, 375, 500):
            d = np.r_[np.full(min(n, len(l)), np.nan), l[n:] - l[:-n]]
            for k in (0., .25, .5, 1.):
                s = sg(d, k * v * n ** .5)
                for hd in (0, -1): O.append(_hold(s, hd, 1))
    return np.column_stack(O)
def rule_years(P, r, Y, lag, cost):
    """Net daily result of each rule, summed by year: n, sum, sum of squares."""
    yy = np.unique(Y); A = np.zeros((len(yy), 2, P.shape[1])); n = np.zeros(len(yy)); T = len(r); q = np.zeros((lag, P.shape[1]), np.float32)
    for j, y in enumerate(yy):
        i = np.flatnonzero(Y == y); a, b = i[0], i[-1] + 1; g = lambda s: (P[max(a - s, 0):max(b - s, 0)] if a >= s else np.vstack([np.zeros((min(s - a, b - a), P.shape[1]), np.int8), P[:max(b - s, 0)]])).astype(np.float32); u, w = g(lag), g(lag + 1); z = u * r[a:b, None].astype(np.float32) - np.float32(cost) * np.abs(u - w); A[j] = z.sum(0), (z * z).sum(0); n[j] = b - a
    return yy, n, A
def pick(t, q):
    """Rules kept so that the estimated share of lucky ones among them is at most q (Storey; Bajgrowicz and Scaillet)."""
    p = 2 * norm.sf(np.abs(t)); R = len(p); pi0 = min((p > .6).sum() / (R * .4), 1.); o = np.argsort(p); win = np.cumsum(t[o] > 0); fd = .5 * pi0 * R * p[o] / np.maximum(win, 1); k = np.flatnonzero((fd <= q) & (win > 0)); m = np.zeros(R, bool)
    if len(k): m[o[:k[-1] + 1]] = True; m &= t > 0
    return m, pi0
def fdr(c, btc, qs=(.05, .1, .2), info=None, planted=None):
    """Returns one f per false share in qs."""
    P = rules(c); x = c.values; r = np.r_[0., x[1:] / x[:-1] - 1]; Y = c.index.year.values; yy, n, A = rule_years(P, r, Y, 1 if btc else 2, .001 if btc else .0005); f0 = ref(c, btc); F_ = [f0.copy() for _ in qs]
    for j in range(1, len(yy)):
        a = max(0, j - 5); N = n[a:j].sum()
        if N < 250: continue
        s, s2 = A[a:j, 0].sum(0), A[a:j, 1].sum(0); sd = np.sqrt(np.maximum(s2 / N - (s / N) ** 2, 1e-18)); t = np.where(s2 > 0, s / N / sd * N ** .5, 0.); i = Y == yy[j]
        for k, q in enumerate(qs):
            m, pi0 = pick(t, q); F_[k][i] = np.maximum(P[i][:, m].mean(1), 0) if m.any() else 0.
            if info is not None and q == .1: nx = A[j, 0] / max(n[j], 1); info.append(dict(year=int(yy[j]), rules=P.shape[1], kept=int(m.sum()), pi0=pi0, rank_link=float(st.spearmanr(t, nx)[0]), next_kept=float(nx[m].mean() * 1e4) if m.any() else None, next_all=float(nx.mean() * 1e4)))
    return F_
# ------------------------------------------------------------------ panel book and tests
def panel_book(R, w=None):
    """R: market -> net series. Equal markets in a group; group weights w (1/volatility)."""
    G = {}
    for m, s in R.items(): G.setdefault(group(m), {})[m] = s
    X = pd.DataFrame({g: pd.DataFrame(d).mean(axis=1) for g, d in G.items()}).sort_index(); X = X[X.index.dayofweek < 5]; return X.fillna(0) if w is None else (X.fillna(0) * w).sum(axis=1)
def months_boot(x, y=None, B=10000, seed=94):
    """Whole months resampled. y None: Sharpe of x; else equal-risk gain of y over x in points at 10% risk."""
    M = pd.PeriodIndex(x.index, freq="M"); c = lambda s: s.groupby(M).sum().values; K = np.column_stack([np.ones(len(x)), x, x * x] + ([y, y * y] if y is not None else [])); K = pd.DataFrame(K).groupby(M.astype("int64")).sum().values; i = np.random.default_rng(seed).integers(0, len(K), (B, len(K))); S = np.stack([K[:, j][i].sum(1) for j in range(K.shape[1])]); sh = lambda n, a, b: a / n / np.sqrt(b / n - (a / n) ** 2) * 252 ** .5; T = K.sum(0)
    g, b = (sh(T[0], T[1], T[2]), sh(S[0], S[1], S[2])) if y is None else (10 * (sh(T[0], T[3], T[4]) - sh(T[0], T[1], T[2])), 10 * (sh(S[0], S[3], S[4]) - sh(S[0], S[1], S[2])))
    return float(g), float(b.std()), float((b - b.mean() >= g).mean())
S252 = lambda x: float(x.mean() / x.std() * 252 ** .5) if x.std() > 0 else 0.
def ptest(a, b, lo="2015-01-01", hi="2025-06-30"):
    b = b[lo:hi]
    if a is None: g, se, p = months_boot(b); h = len(b) // 2; k = [S252(b[:h]), S252(b[h:])]; yr = {int(y): round(S252(z), 2) for y, z in b.groupby(b.index.year)}; return dict(gain=g, se=se, p=p, smallest_visible=2.49 * se, halves=k, years=yr, worst_fall=dd(b * .1 / (b.std() * 252 ** .5)))
    a = a.reindex(b.index).fillna(0); g, se, p = months_boot(a, b); G = lambda u, v: 10 * (S252(v) - S252(u)); h = len(a) // 2; return dict(gain=g, se=se, p=p, smallest_visible=2.49 * se, halves=[G(a[:h], b[:h]), G(a[h:], b[h:])], sharpe=[S252(a), S252(b)], years={int(y): round(G(a[a.index.year == y], b[b.index.year == y]), 1) for y in sorted(set(a.index.year))}, worst_fall=[dd(z * .1 / (z.std() * 252 ** .5)) for z in (a, b)])
dd = lambda x: round(100 * float(((1 + x).cumprod() / (1 + x).cumprod().cummax().clip(lower=1) - 1).min()), 1)
