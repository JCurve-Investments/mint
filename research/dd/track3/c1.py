"""C1: halving below the 200-day average on 20 share indexes before 2005 and on coins before 2019 (PREREG_TRACK3.md). Also the neighbours and the recovery fixes F1 to F4."""
import sys; sys.path[:0] = ["/home/user/mint/research/dd", "/home/user/mint/research/dd/teams/entry"]
from dd import *; from cands import sbook
T3 = "/tmp/t3"; OUT = f"{HERE}/track3/out"; os.makedirs(OUT, exist_ok=True)
IDX = "^GSPC ^IXIC ^NYA ^RUT ^GSPTSE ^FTSE ^GDAXI ^FCHI ^AEX ^SSMI ^N225 ^HSI ^STI ^AORD ^KS11 ^TWII ^BSESN ^JKSE ^BVSP ^MXX".split()
def avg(p, n): return pd.Series(p).rolling(n).mean().values
def state(p, sig, n, low, fix, m):
    """Size factor. m: marks in a 30-day month (21 sessions or 30 days)."""
    a = avg(p, n); below = p < a
    if fix == "F1": below &= a < np.r_[np.full(m, np.nan), a[:-m]]
    if fix == "F2": s = pd.Series(p).pct_change().rolling(2 * m, min_periods=m).std().values; z = np.r_[np.full(m, np.nan), np.log(p[m:] / p[:-m])] / (s * m ** .5); below &= ~(z > 2)
    if fix == "F3": below &= p < avg(p, n // 2)
    if fix == "F4": k = np.arange(len(p)); st = np.where(sig > 0, 0, k); st = np.maximum.accumulate(st); below &= (k - st) <= m
    return np.where(below, low, 1.)
def market(p, m, target, ppy, cost, coin=False):
    p = np.asarray(p, float); r = np.r_[np.nan, p[1:] / p[:-1] - 1]; v = np.maximum(ewsd(r), 1e-6); sig = np.zeros(len(p)); sig[m:] = p[m:] > p[:-m]; own = np.nanstd(r) * ppy ** .5
    if coin: size, dd_ = np.minimum(.4 / (v * ppy ** .5), 1), .15
    else: size, dd_ = target * pd.Series(v).expanding(60).mean().values / v, .15 * own / .65
    def run(n=None, low=.5, fix=None, late=0):
        mu = np.ones(len(p)) if n is None else state(p, sig, n, low, fix, m); w = sbook(p, np.nan_to_num(sig * size), mu, .2, .85, dd_, .5); w = np.r_[np.zeros(1 + late), w][:len(p)]; return w * np.nan_to_num(r) - np.abs(np.diff(w, prepend=0)) * cost
    return run
def rpf(x, ppy): return x.mean() * ppy / max(float(mdd(x)), .01)
def compare(P, ppy, m, cost, n0, coin, B=2000, blocks="Y", tag=""):
    """P: name -> price Series. Gain in return per point of worst fall at equal volatility, whole years of all markets redrawn together."""
    V = {"MAIN": dict(n=n0), "half as long": dict(n=n0 // 2), "shorter": dict(n=round(n0 * .71)), "longer": dict(n=round(n0 * 1.43)), "to zero": dict(n=n0, low=0.), "to a quarter": dict(n=n0, low=.25), "to three quarters": dict(n=n0, low=.75), "one step late": dict(n=n0, late=1)} | {f: dict(n=n0, fix=f) for f in ("F1", "F2", "F3", "F4")}
    X = {}
    for k, s in P.items(): run = market(s.values, m, .62, ppy, cost, coin); X[k] = (s.index.to_period(blocks).year.values if blocks == "Y" else (s.index.year.values * 2 + (s.index.month.values > 6)), run(), {q: run(**a) for q, a in V.items()}, run(late=1))
    yrs = np.unique(np.concatenate([x[0] for x in X.values()])); rng = np.random.default_rng(31); dr = rng.choice(yrs, (B, len(yrs))); O = {}; cache = {k: {y: np.flatnonzero(x[0] == y) for y in yrs} for k, x in X.items()}; ixs = {k: [np.concatenate([cache[k][y] for y in d]) for d in dr] for k in X}
    B0 = {k: np.array([rpf(x[1][i], ppy) if len(i) > 250 else np.nan for i in ixs[k]]) for k, x in X.items()}
    for q in V:
        g, z, sr, zs, fall = {}, [], {}, [], {}
        for k, x in X.items():
            b = x[3] if q == "one step late" else x[1]; a = x[2][q]; a = a * b.std() / a.std(); g[k] = rpf(a, ppy) - rpf(b, ppy); f = lambda y: y.mean() / y.std() * ppy ** .5; sr[k] = f(a) - f(b); fall[k] = [100 * float(mdd(a)), 100 * float(mdd(b))]
            base = B0[k] if q != "one step late" else np.array([rpf(b[i], ppy) if len(i) > 250 else np.nan for i in ixs[k]])
            z.append(np.array([rpf(a[i], ppy) if len(i) > 250 else np.nan for i in ixs[k]]) - base)
            if q in ("MAIN", "F1", "F2", "F3", "F4"): zs.append([f(a[i]) - f(b[i]) if len(i) > 250 else np.nan for i in ixs[k]])
        z = np.nanmean(np.array(z), 0); G = np.mean(list(g.values())); se = z.std(); O[q] = dict(gain=G, se=se, p=float((z - z.mean() + 0 >= G).mean()), better=float(np.mean([v > 0 for v in g.values()])), sharpe_gain=float(np.mean(list(sr.values()))), sharpe_se=float(np.nanmean(np.array(zs), 0).std()) if zs else None, fall=np.mean(list(fall.values()), 0).tolist(), each={k: round(v, 3) for k, v in g.items()} if q == "MAIN" else None)
        m_ = G * .1 ** 2 / (.1 ** 2 + se ** 2); O[q]["chance_after_shrinkage"] = float(__import__("scipy.stats").stats.norm.cdf(m_ / (1 / (1 / .01 + 1 / se ** 2)) ** .5)); print(tag, q, json.dumps(clean({a: c for a, c in O[q].items() if c is not None})), flush=True)
    O["base_rpf"] = float(np.mean([rpf(x[1], ppy) for x in X.values()])); O["base_sharpe"] = float(np.mean([x[1].mean() / x[1].std() * ppy ** .5 for x in X.values()])); print(tag, "MINT form", O["base_rpf"], O["base_sharpe"]); return O
if __name__ == "__main__":
    P = {t: pd.read_parquet(f"{T3}/y/{t}.parquet").c for t in IDX}; P = {k: s for k, s in P.items() if len(s) >= 1500}; assert max(s.index.max() for s in P.values()) < pd.Timestamp("2005-01-01"); R = dict(indexes=compare(P, 252, 21, .0005, 140, False, tag="IDX"))
    P70 = {k: s["1970":] for k, s in P.items()}; R["indexes_1970_on"] = compare(P70, 252, 21, .0005, 140, False, B=1000, tag="IDX70")
    D = pd.read_parquet(f"{T3}/y/coins_old.parquet"); D = {k: D[k].dropna() for k in D}; D = {k: s for k, s in D.items() if len(s) >= 700}; assert max(s.index.max() for s in D.values()) < pd.Timestamp("2019-01-02"); R["coins_before_2019"] = compare(D, 365, 30, .0015, 200, True, blocks="H", tag="COIN")
    json.dump(clean(R), open(f"{OUT}/c1.json", "w"), indent=1)
