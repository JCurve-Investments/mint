"""Changed later prices must not move earlier decisions; engine equals the bench; Holm."""
from q3 import *
import q1lib, q1, q2
O = {}
s0 = Sim(real()); r = account(s0.M, mint(s0.M)); O["engine less bench, largest day"] = float(np.abs(r.values - s0.base).max())
R, V, c, u, ppy, cost, wk, cut = panel("coin", "B"); t = 1800; g = np.random.default_rng(1); R2 = R.copy(); R2.iloc[t:] = R2.iloc[t:] * (1 + g.standard_normal(R2.iloc[t:].shape)); c2 = c.copy(); c2.iloc[t:] *= 1.7; V2 = V.copy(); V2.iloc[t:] *= g.random(V2.iloc[t:].shape); u2 = V2.rolling(30, min_periods=20).mean().gt(1e6) & (R2.notna().cumsum() > 90)
def w3(R, V, c, u): Z, s = signals(R, V, c, u, ppy, wk); X, G = experts(Z, s, R, u, ppy, wk, cost=cost); return Z[:, :t], X[:t], learner("share", weeks(X, wk), (.3, .002))[: t // wk - 1]
a, b = w3(R, V, c, u), w3(R2, V2, c2, u2); O["Q3 signals, expert returns, weights before the change: largest move"] = [float(np.nanmax(np.abs(x - y))) for x, y in zip(a, b)]
def w1(R): H, act = q1lib.trend_books(R, 365, True); act = act.values; X = H.values * np.nan_to_num(R.values); return H.values[:t], q1.beliefs(X, act, 365, 30, 1., None)[0][: t - 30]
a, b = w1(R), w1(R2); O["Q1 holdings, weights"] = [float(np.nanmax(np.abs(x - y))) for x, y in zip(a, b)]
T = coins(); k = halves(T["r"].columns)[1]; T2 = {x: y.copy() for x, y in T.items()}
for x in ("o", "h", "l", "c", "r", "qv"): T2[x].iloc[t:] *= .9
def w2(T): l, r, st, q, ix = q2.events(T, k); return np.where(l, q2.learn(l, r, st, .03, .02, None), 0)[:t]
O["Q2 weights"] = float(np.abs(w2(T) - w2(T2)).max())
J3 = json.load(open(OUT + "/q3_B.json")); P = {"Q1": json.load(open(OUT + "/q1_B.json"))["both"]["p"], "Q2": json.load(open(OUT + "/q2_B.json"))["main"]["p"], "Q3": J3["Q3"]["share"]["p"], "Q5": J3["Q5"]["p"]}; h = {}; m = 0
for i, (q, p) in enumerate(sorted(P.items(), key=lambda z: z[1])): m = max(m, min(1, p * (4 - i))); h[q] = m
O["p"] = P; O["Holm"] = h; O["Q3 half and half against"] = {z: fmt(join(J3["coin"]["share"][z], J3["other"]["share"][z])) for z in ("less cash", "less fitted once", "less renamed", "double cost")}
print(json.dumps(clean(O), indent=1)); save("check", O)
