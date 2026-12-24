"""FINAL-109 rules team: new panels, paired rules, and the three-level model. Run from /tmp/work/f109_rules."""
import sys, os, pickle, json, warnings; warnings.filterwarnings("ignore")
sys.path[:0] = ["/home/user/mint/research/resolve153/teams/quant/code", "/home/user/mint/research/final109"]
import qx; from qx import *; import status
F1 = f"{b.RAW}/f109_rules"; WD = "/tmp/work/f109_rules"; KB, KG = 13.48, 4.65          # points a year per 1.0 of yearly reward for risk: Bitcoin half, gold half
def early():
    """CoinMetrics coins: never on Binance's list = all days; else only days before the listing there. Bitcoin apart."""
    A = pd.read_parquet(f"{F1}/cm.parquet"); assert A.date.max() < END; B_ = pd.read_parquet(f"{b.RAW}/income/coins.parquet", columns=["s", "date"]).groupby("s").date.min(); O = {}; btc = None; drop = 0
    bt = A[A.s == "btc"].set_index("date").p.sort_index(); rb = np.log(bt).diff()
    for m, g in A.groupby("s"):
        c = g.set_index("date").p.sort_index(); c.index = c.index.astype("datetime64[ns]"); c = c[~c.index.duplicated()].reindex(pd.date_range(c.index[0], c.index[-1])).ffill(limit=5)
        if c.isna().any(): c = c[c.isna().cumsum() == 0] if c.isna().values.argmax() > 400 else c[c[::-1].isna().cumsum()[::-1] == 0]
        if m == "btc": btc = c[:"2015-07-19"]; continue
        l = B_.get(m.upper() + "USDT")
        if l is not None: c = c[:l - D]
        if "_" in m or len(c) < 400: drop += 1; continue
        r = np.log(c).diff(); j = pd.concat([r, rb.reindex(r.index)], axis=1).dropna(); v = r.std() * 365 ** .5
        if v < .35 or v > 6 or (r.abs() < 1e-9).mean() > .25 or j.corr().iloc[0, 1] > .95: drop += 1; continue
        c = c.iloc[0] * (1 + c.pct_change().clip(-.9, 3).fillna(0)).cumprod(); O[m] = c
    return O, btc, drop
def yahoo_new(ohlcv=False):
    N = pd.read_parquet(f"{F1}/new.parquet"); assert N.date.max() < END; P = {}
    for (k, m), g in N.groupby(["kind", "m"]):
        g = g.drop_duplicates("date").set_index("date").sort_index(); g.index = g.index.astype("datetime64[ns]"); g = g[g.index.dayofweek < 5]; c = repair(g.adj); q = c / g.c; F = pd.DataFrame({"c": c}); [F.__setitem__(x, g[x].where(g[x] > 0) * q) for x in "ohl"]; F["o"] = F.o.where((F.o / F.c - 1).abs() < .25, F.c); F["v"] = g.v
        if k in ("newshare", "newforeign", "miner", "cryptoshare") and ((c.pct_change().abs() < 1e-9).mean() > .25): continue
        if len(F) >= 450: P.setdefault(k, {})[m] = F if ohlcv else F.c
    return P
# ------------------------------------------------------------- bootstrap of one class, and the model
def draws(T, ppy, B=1500, seed=5):
    """T {market: block sums}. v: difference in yearly reward for risk; d: joint draws (all markets, same blocks)."""
    T = {m: s for m, s in T.items() if s[0].sum() >= 300}
    if len(T) < 1: return None
    ks = sorted(set().union(*[s.index for s in T.values()])); A = np.stack([s.reindex(ks).fillna(0).values for s in T.values()], 1); K = len(ks); p = float(ppy)
    def val(Z): n = np.maximum(Z[..., 0], 1); f = lambda x, xx: (x / n) / np.sqrt(np.maximum(xx / n - (x / n) ** 2, 1e-12)) * np.sqrt(p); return f(Z[..., 1], Z[..., 2]) - f(Z[..., 3], Z[..., 4])
    tot = A.sum(0); good = (tot[:, 2] > 1e-9) & (tot[:, 4] > 1e-9); A = A[:, good]; tot = tot[good]; v = val(tot); C = np.random.default_rng(seed).multinomial(K, np.ones(K) / K, B).astype(float); Z = np.tensordot(C, A, 1); d = val(Z); d = np.where((Z[..., 0] >= np.maximum(150, .3 * tot[:, 0])) & (Z[..., 4] > .15 * tot[:, 4]), d, np.nan); ok = (np.isfinite(d).mean(0) > .5); return v[ok], d[:, ok], np.array(list(T))[good][ok], tot[ok, 0] / p
G = np.r_[0, np.geomspace(.003, .5, 40)]; GW = np.r_[.003 / 2, np.gradient(G)[1:]]; GW = GW / GW.sum()                 # grid and flat prior weight
def klass(dr):
    """For each true spread tau between markets: class mean, its error, likelihood of tau. A market's own error is taken as (typical error of its class for one year) / root of its years: its own measured error is small exactly when the rule hardly acted there, and weighting by it would favour markets where nothing happened."""
    v, d, _, yr = dr; n = len(v); scale = lambda e: np.sqrt(np.mean(np.sort(e ** 2 * yr)[int(.025 * n):max(1, n - int(.025 * n))]) / yr); w0 = yr / yr.sum(); common = np.nansum(d * w0, 1) / np.nansum(np.isfinite(d) * w0, 1); e = np.maximum(scale(np.nanstd(d - common[:, None], 0)), 1e-4) if n > 3 else np.nanstd(d, 0); R = []
    for t in G:
        w = 1 / (e ** 2 + t ** 2); W_ = w / w.sum(); m = float(W_ @ v); q = np.nansum(d * W_, 1) / np.nansum(np.isfinite(d) * W_, 1); s2 = float(np.nanvar(q) + t ** 2 * (W_ ** 2).sum()); l = -.5 * float((np.log(e ** 2 + t ** 2) + (v - m) ** 2 * w).sum() + np.log(w.sum())) if n > 3 else 0.; R.append((m, s2, l))
    R = np.array(R); p = np.exp(R[:, 2] - R[:, 2].max()) * GW; p /= p.sum(); mu = float(p @ R[:, 0]); return dict(m=R[:, 0], s2=R[:, 1], p=p, mean=mu, se=float(np.sqrt(p @ (R[:, 1] + (R[:, 0] - mu) ** 2))), tau=float(p @ G), n=n, better=float((v > 0).mean()))
def predict(C, target, own=(), N=40000, seed=7):
    """Draws of the true D of ONE market of class `target`: class mean borrowed from all classes by the measured spread between classes, plus the spread between markets; own: [(D, se)] measured on that very market."""
    g = np.random.default_rng(seed); ks = [k for k in C if k != target]; M = np.array([C[k]["mean"] for k in ks]); S = np.array([C[k]["se"] for k in ks]) ** 2; c = C[target]; allm, alls = np.r_[M, c["mean"]], np.r_[S, c["se"] ** 2]; W_ = []; out = []
    for w, gw in zip(G, GW):
        iv = 1 / (alls + w * w); mu = (iv @ allm) / iv.sum(); W_.append(np.log(gw) - .5 * (np.log(alls + w * w) + (allm - mu) ** 2 * iv).sum() - .5 * np.log(iv.sum()))
    W_ = np.exp(np.array(W_) - max(W_)); W_ /= W_.sum(); L, P = [], []
    for w, pw in zip(G, W_):
        if pw < 1e-6: continue
        for t, pt, m, s2 in zip(G, c["p"], c["m"], c["s2"]):
            if pt < 1e-6: continue
            mean, var = m, s2
            if len(ks): iv = 1 / (S + w * w); mu, vm = (iv @ M) / iv.sum(), 1 / iv.sum() + w * w; mean = (m / s2 + mu / vm) / (1 / s2 + 1 / vm); var = 1 / (1 / s2 + 1 / vm)
            var += t * t; ll = 0.
            for x, e in own: ll += -.5 * (np.log(var + e * e) + (x - mean) ** 2 / (var + e * e)); nv = 1 / (1 / var + 1 / e ** 2); mean = nv * (mean / var + x / e ** 2); var = nv
            L.append((mean, var ** .5)); P.append(np.log(pw * pt) + ll)
    P = np.exp(np.array(P) - max(P)); P /= P.sum(); L = np.array(L); i = g.choice(len(P), N, p=P); x = L[i, 0] + L[i, 1] * g.normal(size=N); return x, float((W_ * G).sum())
def summ(x): return dict(est=float(x.mean()), se=float(x.std()), lo5=float(np.quantile(x, .05)), upper95=float(np.quantile(x, .95)), p_pos=float((x > 0).mean()))
