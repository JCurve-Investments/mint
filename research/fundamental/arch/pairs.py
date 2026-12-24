"""How to split money between two halves: MINT and 200 unlike pairs of panel markets. Weights use data two days old, set monthly (the gate and idle rule daily)."""
from port import *; import mintsim as ms
def schemes(r, h, ppy, cost=.001):
    """r, h: T x 2 net leg returns and positions. Returns {scheme: daily return}. Weight 1 = half the money in each leg."""
    r = np.asarray(r); d = pd.DataFrame(r); T = len(d); mon = np.arange(T) // 21 * 21; lag = lambda x: np.nan_to_num(np.asarray(x.shift(2))[mon], nan=1.); hold = lambda W: (.5 * W * r).sum(1) - .5 * (np.abs(np.diff(W, axis=0, prepend=W[:1])) * cost * np.abs(h)).sum(1); O = dict(fixed=hold(np.ones((T, 2))))
    v = lag(d.rolling(60, min_periods=30).std() + 1e-9); vl = lag(d.rolling(250, min_periods=60).std() + 1e-9)
    share = lambda x: 2 * np.clip(x / x.sum(1, keepdims=True), .2, .8); f2 = lambda x: (lambda s: s / s.sum(1, keepdims=True) * 2)(share(x))
    O['inverse vol 60d (repeat)'] = hold(f2(1 / np.maximum(v, 1e-6))); O['equal risk, one-year'] = hold(f2(1 / np.maximum(vl, 1e-6)))
    m = d.expanding(250).mean(); s = d.expanding(250).std(); sr = (m / s).clip(lower=-.05); c = .75 * sr.mean(axis=1).values[:, None] + .25 * sr; c = np.maximum(lag(c.clip(lower=.002)), .002); c[lag(s) == 1.] = 1.; O['shrunken mean-variance'] = hold(f2(c / np.maximum(vl, 1e-6)))
    g = d.rolling(180, min_periods=90).sum().shift(2) < 0; O['performance gate'] = hold(np.where(g, .5, 1.)); on = np.abs(h) > 1e-9; O['idle budget to the other half'] = hold(np.where(on & ~on[:, ::-1], 1.5, 1.))
    return O
if __name__ == '__main__':
    bt, gd = ms.btc_leg(), ms.gold_leg(); ix = ms.M0.index; f = lambda x: x.reindex(ix).fillna(0).values; r = np.column_stack([f(bt[0]) + ms.M0.carry.values, f(gd[0])]); h = np.column_stack([f(bt[1]), f(gd[1])]); S = {k: pd.Series(v, ix) for k, v in schemes(r, h, 365).items()}; R = {}
    pd.DataFrame(S).to_parquet(f'{A}/split_schemes.parquet')
    for k in S:
        if k != 'fixed': g = b_ = ms.b.gain(S['fixed'], S[k]); R[k] = {i: round(g[i], 2) for i in ('gain', 'se', 'lo', 'hi', 'p')}
    print(json.dumps(R)); save('split_on_mint', R)
    M = markets(); al = [m for c in M for m in M[c] if c != 'coins'] + M['coins'][::4]; g = np.random.default_rng(3); D = {k: [] for k in R}; leg = {}
    def L(m):
        if m.name not in leg: o, h_ = m.run(np.nan_to_num(F_on(m.z, m.two))); s = np.nanstd(m.r[m.start:]); leg[m.name] = pd.DataFrame(dict(r=o, h=h_), m.ix[m.start:])
        return leg[m.name]
    n = 0
    while n < 200:
        a, c = g.choice(len(al), 2, replace=False); a, c = al[a], al[c]
        if a.cls == c.cls: continue
        x = pd.concat([L(a), L(c)], axis=1, join='inner')
        if len(x) < 1250: continue
        x = x.values; s = schemes(x[:, [0, 2]] / x[:, [0, 2]].std(0) * .01, x[:, [1, 3]], 252); n += 1
        for k in R: D[k].append(16 * (s[k].mean() / s[k].std() - s['fixed'].mean() / s['fixed'].std()))
    # pairs share markets: error from the spread over disjoint groups of first markets is not available, so 20 random groups of 10 pairs
    Q = {k: [round(np.mean(v), 4), round(np.std(v) / 200 ** .5, 4), round(np.mean(np.array(v) > 0), 2)] for k, v in D.items()}; print(Q); save('split_on_200_pairs', Q)
