"""C2 control: made-up country-theme returns with the real covariance; none planted, or each theme's yearly mean moves slowly (factor momentum), same costs."""
from core import *
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import c12 as z
H, K, v = z.base; X = H["1995":].dropna(axis=1); X = X - X.mean(); U, s, Vt = np.linalg.svd(X.values, full_matrices=False); A = s[:, None] * Vt / len(X) ** .5; g = np.random.default_rng(4); ix = pd.date_range("2002-01-31", "2025-06-30", freq="ME"); sd = X.std().values; O = {}; th = [c[1] for c in X]; ut = sorted(set(th)); jt = np.array([ut.index(t) for t in th])
for nm, s_, cm in (("none, no costs", 0., 0.), ("none, base costs", 0., 1.), ("planted slow means (theme-wide yearly reward spread .8), no costs", .8, 0.), ("the same, base costs", .8, 1.)):
    c = 0; Q = []
    for i in range(100):
        m = np.zeros((len(ix), len(ut))); e = g.standard_normal(m.shape); m[0] = e[0]
        for t in range(1, len(ix)): m[t] = .95 * m[t - 1] + (1 - .95 ** 2) ** .5 * e[t]
        Y = pd.DataFrame(g.standard_normal((len(ix), len(A))) @ A + s_ * m[:, jt] * sd / 12 ** .5, ix, X.columns); V = Y.rolling(36, min_periods=24).std().shift(1); S = np.sign(Y.rolling(12).sum()).shift(1); fl = S.diff().abs().fillna(0); yc = pd.Series({k: ycost(*k) / 12 for k in Y}); sc = pd.Series({k: side(k[0]) for k in Y}); n = ((S * Y - cm * (yc + fl * 2 * sc)) / V)["2005":].mean(axis=1).dropna(); r = sr(n, B=500); c += r["p"] < .05; Q.append(r["sr"])
    O[nm] = dict(found=c / 100, average_sr=float(np.mean(Q))); print(nm, O[nm])
save("c2control", O)
