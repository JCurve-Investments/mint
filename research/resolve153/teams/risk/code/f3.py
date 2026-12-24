"""Sizing ideas on shares and coins against twins of the same average holding. usage: f3.py regime|conf"""
from common import *
import sizes as SZ
def go(code, w1, w0, risk_scaled):
    """w1: new size, w0: size it is compared with (None = constant). Same average holding, .05% a side, two sessions late."""
    S = {m: mkt(m) for m in shares()}; C = coins(); D_ = {m: d for m, d in (S | C).items() if len(d) >= 1200}; N, T, K, X, N0 = {}, {}, {}, {}, {}
    for m, d in D_.items():
        r = np.expm1(d.r); a = w1(d).shift(2); o = (w0(d).shift(2) if w0 else a * 0 + 1); k = a.notna() & o.notna(); a, o, q = a[k], o[k], r[k]
        if k.sum() < 700 or not a.mean() > 0: continue
        o = o * a.mean() / o.mean(); c = .0005 if m in S else .0015; N[m] = a * q - a.diff().abs().fillna(0) * c; T[m] = o * q - o.diff().abs().fillna(0) * c; X[m] = N[m] / N[m].std() - T[m] / T[m].std()
    R = tails(N, T); O = {}
    for g, s in (("shares", S), ("coins", C)): z = mean_se(pd.DataFrame({m: X[m] for m in X if m in s}).mean(axis=1).dropna(), 60); O[g] = tails({m: v for m, v in N.items() if m in s}, {m: v for m, v in T.items() if m in s}) | dict(sharpe_gain=z["gain"] * 252 ** .5, se=z["se"] * 252 ** .5, better=float(np.mean([v.mean() > 0 for m, v in X.items() if m in s])))
    z = mean_se(pd.DataFrame(X).mean(axis=1).dropna(), 60); sv(code, dict(all=R | dict(sharpe_gain=z["gain"] * 252 ** .5, se=z["se"] * 252 ** .5), **O))
def regime(): f = lambda d: SZ.regime(d, 250); go("MI1-E-REGIME", f, None, False); v = lambda d: (lambda s: (s.expanding(250).median().shift(1) / s).clip(upper=2))(np.sqrt(ewma(d))); go("MI1-E-REGIME_on_vol_sized", lambda d: f(d) * v(d), v, True)
def conf():
    usual = lambda d: d.r.std() * 252 ** .5 * .7; old = lambda d: (usual(d) / (SZ.SD(d, 20) * 252 ** .5)).clip(upper=1); go("MI1-E-CONF", lambda d: SZ.conf(d, usual(d), 252) * old(d), old, True)
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
