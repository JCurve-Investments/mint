"""Many versions of the Bitcoin half at once (own code; the gold half, bills and constants come from the independent engine). Plus shared statistics."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "/home/user/mw/research/external/audit/rebuild_mint"); import engine as e
CACHE = "/tmp/ext/rebuild_mint/cache"; LONG = ("2015-10-01", "2025-06-30"); SHORT = ("2020-01-01", "2025-06-26")
def data(): return e.load(CACHE, "gcf")
def grid(D):
    h = D["coinbase"].close.copy(); h.index = h.index + pd.Timedelta(hours=1)
    f = h.reindex(pd.date_range(h.index[0].ceil("6h"), e.CUT, freq="h"), method="ffill"); f = f[f.index <= e.CUT]; return f[f.index.hour % 6 == 0]
def funding(D, idx, kind):
    F = pd.Series(0.03 / 365 / 4, index=idx)
    if kind == "real":
        k = D["funding"].copy(); k.index = (k.index - pd.Timedelta(seconds=1)).floor("6h"); G = k.groupby(level=0).sum().reindex(idx).fillna(0.0); F = G.where(idx >= D["funding"].index[0], F)
    return F.to_numpy()
def run(D, P, idx, kind="real", trend=30, halflife=20, target=.4, band=.2, cap=.85, brake=.85, ma200=False, always=None):
    """P: steps x K prices (or steps x 1). Each setting may be one number or K numbers. always: fixed size held instead of the rule.
    Returns MINT daily returns (days x K, all costs) and the mean size of the four books at each step."""
    par = [np.atleast_1d(np.asarray(x, float)) for x in (trend, halflife, target, band, cap, brake)]
    K = max([P.shape[1]] + [len(x) for x in par]); trend, halflife, target, band, cap, brake = (np.broadcast_to(x, K) for x in par)
    P = np.asarray(P, float); one = P.shape[1] == 1; n, g0 = len(P), idx.searchsorted(e.START); W = np.zeros((n, K)); cost = np.zeros((n, K)); Vm = np.zeros((n, P.shape[1] if halflife.min() == halflife.max() else K)); fee, vf = .0008, .02
    for hr in range(4):
        pos = np.flatnonzero(idx.hour == 6 * hr); p = P[pos]; r = p[1:] / p[:-1] - 1; m = len(p); V = np.full((m, K), np.nan); S = np.zeros((m, K), bool)
        for hl in np.unique(halflife):
            L = .5 ** (1 / hl); v = np.empty_like(p); v[0] = np.nan; v[1] = r[0]**2
            for i in range(1, len(r)): v[i + 1] = L * v[i] + (1 - L) * r[i]**2
            c = halflife == hl; V[:, c] = np.sqrt(v) if one else np.sqrt(v[:, c])
        for T in np.unique(trend).astype(int): c = trend == T; s = np.zeros_like(p, bool); s[T:] = p[T:] > p[:-T]; S[:, c] = s if one else s[:, c]
        half = np.zeros((m, 1), bool)
        if ma200: a = np.cumsum(np.r_[np.zeros((1, p.shape[1])), p], 0); half = np.zeros_like(p, bool); half[199:] = p[199:] < (a[200:] - a[:-200]) / 200
        f = np.flatnonzero(pos >= g0)[0]
        with np.errstate(divide="ignore", invalid="ignore"): wish = np.nan_to_num(np.where(S, np.minimum(target / (V * 365**.5), 1), 0))
        held = np.zeros((m, K)); w0 = np.zeros(K); ix = np.ones(K); top = np.ones(K); ph = np.zeros(half.shape[1], bool)
        for i in range(f, m):
            if i > f: ix = ix * (1 + w0 * r[i - 1]); top = np.maximum(top, ix)
            w = np.where(ix < brake * top, .5, 1.0) * wish[i]
            if ma200: w = np.where(half[i], .5, 1.0) * w
            w = np.minimum(w, cap); go = (np.abs(w - w0) > band) | ((w == 0) & (w0 > 0)) | ((half[i] != ph) & (w > 0)); ph = half[i]
            if always is not None: w = np.broadcast_to(always, K); go = np.full(K, i == f)
            w0 = np.where(go, w, w0); held[i] = w0
        d = np.abs(np.diff(held, axis=0, prepend=0)); cost[pos] = d * (fee + vf * np.nan_to_num(V)) / 4
        rep = np.zeros(n, int); rep[pos] = 1; q = np.cumsum(rep) - 1; W += np.where(q[:, None] >= 0, held[np.maximum(q, 0)], 0) / 4; vq = V[np.maximum(q, 0)][:, :Vm.shape[1]]; Vm += np.where(q[:, None] >= 0, np.nan_to_num(vq), 0) / 4
    keep = (idx >= e.START) & (idx < e.CUT); st = np.vstack([P[1:] / P[:-1] - 1, np.zeros((1, P.shape[1]))])[keep]; W, cost, Vm = W[keep], cost[keep], Vm[keep]; I = idx[keep]
    F = funding(D, I, kind)[:, None]; r = W * st - cost - (W - .75) * F - .01 / 1460
    nd = len(I) // 4; fold = lambda x: x.reshape(nd, 4, -1); R = np.prod(1 + fold(r), 1) - 1; pr = np.prod(1 + fold(st), 1) - 1; wb = W[3::4]; vb = Vm[3::4]; days = I[::4]
    G = gold(D, days); gr, gw, grr, gv = (G[k].to_numpy()[:, None] for k in ("ret", "w", "r", "vol")); x = .5 * R + .5 * gr
    x = x - np.abs(.5 * wb * ((1 + pr) / (1 + x) - 1)) * (fee + vf * vb) - np.abs(.5 * gw * ((1 + grr) / (1 + x) - 1)) * (.0032 + vf * gv) - .5 * gw * .004 / 365
    return pd.DataFrame(x, index=days), W
_G = {}
def gold(D, days):
    if "g" not in _G: _G["g"] = e.gold_half(D["gold"], D["tbill"], days, e.BASE)
    return _G["g"]
def growth(r): r = np.asarray(r); return 100 * (np.prod(1 + r, 0) ** (365 / len(r)) - 1)
def fall(r): q = np.cumprod(1 + np.asarray(r), 0); return 100 * (q / np.maximum(np.maximum.accumulate(q, 0), 1) - 1).min(0)
def sharpe(x): x = np.asarray(x); return x.mean(0) / x.std(0, ddof=1) * 365**.5
def blocks(rng, T, L, kind="circular"):
    """One bootstrap order of T days."""
    if kind == "circular": s = rng.integers(0, T, T // L + 1); return ((s[:, None] + np.arange(L)) % T).ravel()[:T]
    new = rng.random(T) < 1 / L; new[0] = True; s = rng.integers(0, T, T); k = np.maximum.accumulate(np.where(new, np.arange(T), 0)); return (s[k] + np.arange(T) - k) % T
if __name__ == "__main__":
    import time; D = data(); g = grid(D); P = g.to_numpy()[:, None]; t = time.time()
    for kw in ({}, dict(ma200=True)):
        a, _ = run(D, P, g.index, **kw); b = e.mint(D, "coinbase", "real", True, **kw); print(kw, "largest daily gap to the engine", float(np.abs(a[0] - b).max()), growth(a[0][LONG[0]:]).round(2))
    s = pd.read_csv("/tmp/ext/series_daily.csv", index_col=0, parse_dates=True); print("gap to series file", float((s.rule200 - a[0]).abs().max()), time.time() - t)
    a, _ = run(D, P, g.index, trend=[10, 60], halflife=[10, 40], target=[.3, .5], band=[.1, .3], cap=[.7, 1], brake=[0, 0])
    for i, kw in enumerate((dict(trend=10, halflife=10, target=.3, band=.1, cap=.7, brake=0.), dict(trend=60, halflife=40, target=.5, band=.3, cap=1., brake=0.))):
        k = dict(kw); BB = e.btc_half(D["coinbase"], {**e.BASE, **k}); B = e.btc_daily(BB, D["funding"], e.BASE); print("bitcoin half other settings, growth of mix", growth(a[i][LONG[0]:]).round(2), "engine before resets", growth((.5 * B + .5 * gold(D, B.index).ret)[LONG[0]:]).round(2))
