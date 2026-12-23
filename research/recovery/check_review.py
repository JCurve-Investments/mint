"""After the independent review: my own check of its two findings that change a verdict. Downgrades only."""
import warnings; warnings.filterwarnings("ignore"); import correct as C
from correct import *
d, K, _, f, q = R.haki(True); y = q.rv5.values; X = np.c_[np.ones(len(q)), q[["h1", "h5", "h22"] + K].values]; ad = f(K).values; fit = lambda t: np.linalg.lstsq(X[t], np.log(y[t]), rcond=None)[0]; b = fit(np.arange(496)); raw = np.exp(X @ b); fr = np.mean(y[:496] / raw[:496]) * raw; lv = np.full(len(y), np.nan)
for i in range(500, len(y)):
    if (i - 500) % 30 == 0: k0 = np.mean(y[:i - 4] / raw[:i - 4])
    lv[i] = k0 * raw[i]
k = np.isfinite(ad); L = lambda p: R.QL(y[k], p[k]); no = lambda n: np.array([i for i in range(n) if not pd.Timestamp("2020-03-04") <= q.index[i] <= pd.Timestamp("2020-04-05")]); t = no(496); b2 = fit(t); f2 = np.mean(y[t] / np.exp(X[t] @ b2)) * np.exp(X @ b2); a2 = np.full(len(y), np.nan)
for i in range(500, len(y)):
    if (i - 500) % 30 == 0: t = no(i - 4); bb = fit(t); kk = np.mean(y[t] / np.exp(X[t] @ bb))
    a2[i] = kk * np.exp(X[i] @ bb)
save("review_check_R8", dict(registered=loss_stats(L(fr), L(ad)), only_the_level_refreshed_vs_frozen=loss_stats(L(fr), L(lv)), full_refit_vs_level_refresh=loss_stats(L(lv), L(ad)), without_march_2020_in_training=loss_stats(L(f2), L(a2))))
