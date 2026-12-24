"""Panel of markets and the common position engine. Nothing dated 2025-07-01 or later is kept."""
import sys, json, numpy as np, pandas as pd
from numba import njit
from scipy import stats as st
RAW = '/tmp/e8/raw'; A = f'{RAW}/fund1_arch'; END = pd.Timestamp('2025-07-01'); HERE = '/home/user/mint/research/fundamental/arch'
COST = dict(shares=.0003, bonds=.0004, fx=.0004, raw=.0004, coins=.0015)
def fred(s):
    x = pd.read_csv(f'{A}/{s}.csv', index_col=0, parse_dates=True).iloc[:, 0]; x = pd.to_numeric(x, errors='coerce').dropna(); return x[x.index < END]
def panel():
    """{class: {market: daily return above T-bills}}"""
    tb = fred('DTB3') / 100; tb = tb.reindex(pd.date_range('1928-01-01', END - pd.Timedelta('1D'))).ffill(); tb = tb.fillna(.015)      # before 1954: a flat 1.5%, stated
    ex = lambda r: r - (tb.shift(1).reindex(r.index) * r.index.to_series().diff().dt.days.clip(upper=5) / 365).fillna(0)
    P = dict(shares={}, bonds={}, fx={}, raw={}, coins={})
    y = pd.read_parquet(f'{RAW}/tech1/yahoo.parquet', columns=['date', 'c', 'm']); y['date'] = pd.to_datetime(y.date); y = y[y.date < END]
    old = {}
    for k in ('GSPC', 'N225', 'IXIC'):
        r = json.load(open(f'{A}/y_{k}.json'))['chart']['result'][0]; s = pd.Series(r['indicators']['quote'][0]['close'], pd.to_datetime(r['timestamp'], unit='s').normalize()).dropna(); old['^' + k] = s[(s > 0) & (s.index < '1985-01-01')]
    old['^GSPC'] = old['^GSPC']['1928-01-01':]
    for m, g in y.groupby('m'):
        s = g.set_index('date').c.dropna(); s = s[s > 0]
        if m.startswith('^') and m not in ('^IRX', '^VIX', '^TNX'):
            if m in old: s = pd.concat([old.pop(m), s])
            P['shares'][m] = ex(s.pct_change().dropna() + .03 / 252)
        elif m.endswith('=F') and m != 'GC=F' and m[:2] not in ('ZB', 'ZF', 'ZN', 'ZT') and not (m[0] == '6'): P['raw'][m] = s.pct_change().dropna()
    for m, s in old.items(): P['shares'][m] = ex(s.pct_change().dropna() + .03 / 252)
    for n in (1, 2, 3, 5, 7, 10, 20, 30):
        v = fred(f'DGS{n}') / 100
        if n == 20: v = v[v.index >= '1962-01-02']
        d = (1 - (1 + v / 2) ** (-2 * n)) / v; r = (v.shift(1) * v.index.to_series().diff().dt.days / 365 - d.shift(1) * v.diff()).dropna(); g = v.index.to_series().diff().dt.days; r = r[g[r.index] < 30]; P['bonds'][f'DGS{n}'] = ex(r)
    for s, sg in dict(DEXUSUK=1, DEXJPUS=-1, DEXCAUS=-1, DEXSZUS=-1, DEXSDUS=-1, DEXNOUS=-1, DEXDNUS=-1, DEXUSAL=1, DEXUSNZ=1, DEXSFUS=-1, DEXSIUS=-1, DEXKOUS=-1).items(): P['fx'][s] = (fred(s)['1974-01-01':] ** sg).pct_change().dropna()
    for s in ('DCOILWTICO', 'DCOILBRENTEU', 'DGASNYH', 'DHOILNYH', 'DPROPANEMBTX'):
        x = fred(s); x = x[x > 1e-3 * x.median()]; x = x[x > 0]; P['raw'][s] = x.pct_change().dropna()
    c = pd.read_parquet(f'{RAW}/income/coins.parquet', columns=['s', 'date', 'c', 'qv']); c = c[c.date < END]
    bad = {'BTC', 'USDC', 'BUSD', 'TUSD', 'PAX', 'USDP', 'USDS', 'USDSB', 'FDUSD', 'DAI', 'UST', 'USTC', 'SUSD', 'AEUR', 'EURI', 'EUR', 'GBP', 'AUD', 'PAXG', 'WBTC', 'BTCST', 'XUSD', 'USD1', 'BETH', 'WBETH', 'BNSOL', 'STBT'}
    for m, g in c.groupby('s'):
        b = m[:-4]
        if b in bad or b.endswith(('UP', 'DOWN', 'BULL', 'BEAR')) and b not in ('JUP', 'SYRUP') or len(g) < 400 or g.qv.iloc[:90].median() < 1e6: continue
        s = g.set_index('date').c; P['coins'][m] = s.pct_change().dropna()
    for k in P:
        for m in P[k]: x = P[k][m].copy(); x[x > 2] = 0; P[k][m] = x.clip(-.95, 2.)      # above +200% in a day = new coin under an old name
    P['shares']['^BVSP'] = P['shares']['^BVSP']['1995-01-01':]      # before the real: inflation, not trend
    return P
def ewsd(r, hl=20):
    return np.sqrt((pd.Series(r) ** 2).ewm(halflife=hl, min_periods=20).mean().values)
def kgap(a, b):
    k = np.arange(1, b + 1); f = lambda n: np.clip(1 - k / n, 0, None); return float(np.sqrt(((f(b) - f(a)) ** 2).sum()))
def z_mom(r, L):
    lp = np.log1p(r).cumsum(); sd = ewsd(r); m = np.full(len(r), np.nan); m[L:] = lp[L:] - lp[:-L]; return m / (sd * L ** .5)
def z_gap(r, a, b):
    p = pd.Series(np.exp(np.log1p(r).cumsum())); A_, B_ = p.rolling(a).mean(), p.rolling(b).mean(); return ((A_ - B_) / B_).values / (ewsd(r) * kgap(a, b))
def unit(r):
    s = ewsd(r); m = pd.Series(s).expanding(100).median().values; return np.minimum(1.3, m / s), s
@njit(cache=True)
def book(r, tgt, lag, cost, band, start, cap=99.):
    """tgt[t] decided at the end of day t. Earns r[t+1+lag]. Returns net daily return and position in force on each day."""
    n = len(r); o = np.zeros(n); h = np.zeros(n); held = 0.
    for t in range(start, n - 1 - lag):
        x = tgt[t]; c = 0.
        if x != x: x = 0.
        x = min(cap, max(-cap, x))
        if abs(x - held) > band or (x == 0. and held != 0.) or x * held < 0: c = abs(x - held) * cost; held = x
        o[t + 1 + lag] = held * r[t + 1 + lag] - c; h[t + 1 + lag] = held
    return o, h
class Mk:
    """One market with the signal of its class."""
    def __init__(s, cls, name, r):
        s.cls, s.name, s.ix, s.r = cls, name, r.index, r.values.astype(float); s.two = cls == 'fx'; s.lag = 0 if cls == 'coins' else 1; s.cost = COST[cls] * (min(1., (1 - 1.04 ** -int(name[3:])) / .04 / 8) if cls == 'bonds' else 1.); s.ppy = 365 if cls == 'coins' else 252
        s.u, s.sd = unit(s.r); s.z = z_mom(s.r, 30) if cls == 'coins' else z_gap(s.r, 50, 200); s.start = 100 if cls == 'coins' else 200
    def run(s, F, band=.25, cm=1., lag=None, r=None):
        o, h = book(s.r if r is None else r, np.nan_to_num(s.u * F), s.lag if lag is None else lag, s.cost * cm, band, s.start); return o[s.start:], h[s.start:]
def F_on(z, two): return np.sign(z) if two else (z > 0) * 1.
def F_prop(z, two, cap=2.): return np.clip(z, -cap if two else 0, cap)
def F_abst(z, two, on=.5, off=.25):
    o = np.zeros(len(z)); s = 0
    for i, x in enumerate(z):
        if x != x: continue
        if s == 0 and abs(x) > on: s = 1 if x > 0 else -1
        elif s != 0 and s * x < off: s = 0 if abs(x) <= on else int(np.sign(x))
        o[i] = s if two or s > 0 else 0
    return o
def norm(x, ppy): s = x.std() * ppy ** .5; return x / s if s > 0 else x * 0      # yearly risk of 1, so a yearly mean is a Sharpe ratio
def daily(D):
    """list of Series -> equal average over the markets live on each day"""
    d = pd.concat(D, axis=1); return d.mean(axis=1)
def boot(x, ppy, L=None, B=3000, seed=5):
    """annualised mean of a daily series with 1-year block bootstrap."""
    x = np.asarray(x, float); n = len(x); L = L or ppy; L = min(L, n // 5); k = n // L; C = np.r_[0, np.cumsum(x)]; a = np.random.default_rng(seed).integers(0, n - L + 1, (B, k)); m = (C[a + L] - C[a]).sum(1) / (k * L) * ppy; return float(x.mean() * ppy), float(m.std())
def pool(v, e):
    """random effects over classes"""
    v, e = np.array(v), np.array(e); w = 1 / e ** 2; m = (w * v).sum() / w.sum(); Q = (w * (v - m) ** 2).sum(); t2 = max(0, (Q - len(v) + 1) / (w.sum() - (w ** 2).sum() / w.sum())); w = 1 / (e ** 2 + t2); m = (w * v).sum() / w.sum(); s = w.sum() ** -.5
    return dict(est=round(float(m), 4), se=round(float(s), 4), p=round(float(st.norm.sf(m / s)), 5), lo=round(float(m - 1.645 * s), 4), hi=round(float(m + 1.645 * s), 4), tau=round(t2 ** .5, 4))
def compare(M, fn, fo=F_on, band=.25, cm=1., band_o=None, detail=False):
    """Difference in Sharpe new minus old: average over a class's markets, block error, pooled."""
    out = {}; V = []; E = []
    for cls in M:
        D = []; 
        for m in M[cls]:
            a, b = m.run(fo(m.z, m.two), band if band_o is None else band_o, cm)[0], m.run(fn(m.z, m.two), band, cm)[0]; D.append(pd.Series(norm(b, m.ppy) - norm(a, m.ppy), m.ix[m.start:]))
        d = daily(D).dropna(); v, e = boot(d.values, M[cls][0].ppy); out[cls] = [round(v, 3), round(e, 3), len(D)]; V.append(v); E.append(e)
    return dict(pool(V, E), classes=out)
def save(k, v):
    f = f'{HERE}/results.json'
    try: o = json.load(open(f))
    except FileNotFoundError: o = {}
    o[k] = v; json.dump(o, open(f, 'w'), indent=1, default=lambda x: round(float(x), 4))
def markets(P=None): P = P or panel(); return {k: [Mk(k, m, r) for m, r in P[k].items() if len(r) > (400 if k == 'coins' else 1000)] for k in P}
