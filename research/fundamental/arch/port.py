from lib import *
def universe(M, classes, a=None, b=None):
    ms = [m for c in classes for m in M[c]]; ix = pd.DatetimeIndex(sorted(set().union(*[m.ix for m in ms]))); ix = ix[(ix >= (a or '1900')) & (ix <= (b or '2100'))]
    if 'coins' not in classes: ix = ix[ix.dayofweek < 5]
    f = lambda g: np.column_stack([pd.Series(g(m), m.ix).reindex(ix).values for m in ms]); R = np.nan_to_num(f(lambda m: m.r)); w = f(lambda m: np.where(np.arange(len(m.r)) >= m.start, m.z, np.nan)); sd = f(lambda m: m.sd)
    w = pd.DataFrame(w).ffill(limit=5).values; sd = pd.DataFrame(sd).ffill(limit=5).values; return dict(ix=ix, R=R, z=w, sd=sd, two=np.array([m.two for m in ms]), cost=np.array([m.cost for m in ms]), lag=0 if 'coins' in classes else 1, ppy=365 if 'coins' in classes else 252, names=[m.name for m in ms], cls=np.array([m.cls for m in ms]))
def weights(z, two, how, q=1 / 3):
    """risk units per market (rows = days); the sum of |units| is the same for every rule"""
    d = np.where(two, np.sign(z), z > 0); d = np.where(np.isfinite(z), d, 0.); on = d != 0; n = on.sum(1); s = np.where(on, np.abs(z), 0.)
    if how == 'equal': w = on * 1.
    elif how == 'top':
        k = np.ceil(n * q).astype(int); rk = np.argsort(np.argsort(-np.where(on, s, -1.), 1, kind='stable'), 1); w = (rk < k[:, None]) & on; w = w * 1.
    elif how == 'prop': w = np.minimum(s, 3.)
    t = w.sum(1, keepdims=True); return np.where(t > 0, w / np.where(t > 0, t, 1) * n[:, None], 0.) * d
def run(U, how, q=1 / 3, every=5, cm=1., W=None):
    T = len(U['ix']); W = weights(U['z'], U['two'], how, q) if W is None else W; i = np.arange(T) // every * every; X = np.nan_to_num(W[i] / np.maximum(U['sd'][i], 1e-5)); L = 1 + U['lag']; H = np.vstack([np.zeros((L, X.shape[1])), X[:-L]]); tr = np.abs(np.diff(H, axis=0, prepend=0)); return (H * U['R']).sum(1) - (tr * U['cost'] * cm).sum(1)
UNI = {'1974-1999': (('shares', 'bonds', 'fx', 'raw'), '1974-01-01', '1999-12-31'), '2000-2025': (('shares', 'bonds', 'fx', 'raw'), '2000-01-01', '2025-06-30'), 'coins': (('coins',), '2018-01-01', '2025-06-30')}
def rank_test(Us, how='top', q=1 / 3, cm=1.):
    V, E, C = [], [], {}
    for k, U in Us.items():
        a, b = run(U, 'equal', cm=cm), run(U, how, q, cm=cm); v, e = boot(norm(b, U['ppy']) - norm(a, U['ppy']), U['ppy']); C[k] = [round(v, 3), round(e, 3), round(a.mean() / a.std() * U['ppy'] ** .5, 2), round(b.mean() / b.std() * U['ppy'] ** .5, 2)]; V.append(v); E.append(e)
    return dict(pool(V, E), universes=C)
