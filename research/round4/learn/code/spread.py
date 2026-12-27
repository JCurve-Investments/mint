"""How different are markets really, how long does a difference last, and how many independent bets are there? Uses both halves; description after the looks."""
from q1 import *
O = {}
def gp(n, h):
    G = load(h)[n]; R, V, p, s, c = G; H, act = trend_books(R, p, p == 365); act = act.values; r = np.nan_to_num(R.values); hh = H.values; X = hh * r - c * np.abs(np.diff(hh, axis=0, prepend=hh[:1] * 0)); return np.where(act, X, np.nan), p
for n in ("coin", "other", "share"):
    A, p = gp(n, "A"); B, _ = gp(n, "B"); m = min(len(A), len(B)); X = np.hstack([A[-m:], B[-m:]]); X = X / np.nanstd(X, 0); hy = p // 2; T = len(X) // hy; Y = np.array([np.where(np.isfinite(X[i * hy:(i + 1) * hy]).mean(0) > .9, np.nanmean(np.nan_to_num(X[i * hy:(i + 1) * hy]), 0), np.nan) for i in range(T)]) * p ** .5
    D = Y - np.nanmean(Y, 1, keepdims=True); C = {}
    for lag in (1, 2, 4, 6, 10, 20):
        if lag >= T: continue
        q = D[:-lag] * D[lag:]; per = np.nanmean(q, 1); per = per[np.isfinite(per)]; v = float(per.mean()); C[f"{lag/2} years apart"] = [float(np.sign(v) * abs(v) ** .5), v, float(per.std() / max(len(per) ** .5, 1))]
    L = pd.DataFrame(X).corr(min_periods=250).values; L = L[np.triu_indices(len(L), 1)]; L = float(np.nanmean(L)); N = float(np.isfinite(X).sum(1).mean()); eff = N / (1 + (N - 1) * max(L, 0)); O[n] = dict(lasting_spread=C, average_link=L, markets_alive=N, independent=eff, own_noise_after_market=float(np.nanstd(D))); print(n, clean(O[n]))
save("spread", O)
