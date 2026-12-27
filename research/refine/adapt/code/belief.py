"""Belief about MINT's yearly Sharpe: history, detection, action, reading days."""
from lib import *
SW = .142; M0, S0 = (.14 - .03) / SW, .075 / 1.2816 / SW; GR = np.arange(-2.5, 4.01, .1); nrm = lambda m, s: (lambda w: w / w.sum())(np.exp(-.5 * ((GR - m) / s) ** 2)); PRI = nrm(M0, S0); NEW = .5 * nrm(0, .3) + .5 * PRI; O = dict(prior=[M0, S0])
def post(Z, haz, step=7, p0=None):
    """Z [sims, periods] = sum of unit-variance daily moves over `step` days. Returns E, chance of zero or less, per period."""
    n, T = Z.shape; p = np.repeat((PRI if p0 is None else p0)[None], n, 0); h = haz * step / 365; mu = GR / 365 ** .5 * step; E = np.zeros((n, T)); Q = np.zeros((n, T)); SD = np.zeros((n, T))
    for t in range(T):
        p = (1 - h) * p + h * NEW; p = p * np.exp(-.5 * (Z[:, t:t + 1] - mu) ** 2 / step + .5 * (Z[:, t:t + 1] ** 2) / step); p /= p.sum(1, keepdims=True); E[:, t] = p @ GR; Q[:, t] = p[:, GR < .05].sum(1); SD[:, t] = np.sqrt(np.maximum(p @ GR ** 2 - E[:, t] ** 2, 0))
    return E, Q, SD
M = real(); A = account(M, mint(M), parts=True); c = rf(M); ex = {"MINT": A.total - c, "Bitcoin half": A.btc + A.btc_cost + A.funding}
H = {}
for k, r in ex.items():
    sd = pd.Series(r).rolling(250).std().shift(2); sd = sd.fillna(r.iloc[:250].std() if k != "MINT" else SW / 365 ** .5); z = np.clip((r / sd).values, -4, 4); n = len(z) // 7; Z = z[:n * 7].reshape(n, 7).sum(1)[None]; d = r.index[6::7][:n]; H[k] = dict(sharpe=float(r.mean() / r.std() * 365 ** .5), swing=float(r.std() * 365 ** .5))
    for nm, hz in (("fixed", 0.), ("living", .1)):
        E, Q, SD = post(Z, hz); T = pd.DataFrame(dict(E=E[0], sd=SD[0], Q=Q[0]), d); H[k][nm] = dict(yearend={str(y): T[T.index.year == y].iloc[-1].round(3).tolist() for y in range(2015, 2026)}, lowest_E=[float(T.E.min()), str(T.E.idxmin().date())], highest_Q=[float(T.Q.max()), str(T.Q.idxmax().date())], share_weeks_E_below_quarter=float((T.E < .25).mean()))
O["history"] = H
# ---- detection. MINT's own days in 91-day blocks, mean removed, moved to the wanted Sharpe
r = ex["MINT"].values; bv = pd.Series(btc_vol(M)[::4], M.days).reindex(A.index).values; gv = pd.Series(gold_vol(M), M.days).reindex(A.index).values; risk = np.nan_to_num(np.hypot(.5 * A.wb.values * bv, .5 * A.wg.values * gv)); risk = risk / risk.mean()      # a lower Sharpe is taken from days in proportion to the risk held: idle days earn and lose nothing (a constant daily charge made bad years 4 points too bad)
z = r / r.std(); z0 = z - risk * z.mean(); n = len(z); WK = 15 * 52; rng = np.random.default_rng(6)
def sims(S, N=1500, path=None):
    j = rng.integers(0, n - 91, (N, WK // 13 + 1)); i = (j[..., None] + np.arange(91)).reshape(N, -1)[:, :WK * 7]; w = lambda a: a[i].reshape(N, WK, 7).sum(2); return w(z0) + w(risk) * (np.full(WK, S) if path is None else path) / 365 ** .5
def cusum(Z, a, b):
    k = (b - a) / 365 ** .5; g = np.zeros(len(Z)); o = np.zeros_like(Z)
    for t in range(Z.shape[1]): g = np.maximum(0, g + k * (Z[:, t] - 7 * (a + b) / 2 / 365 ** .5)); o[:, t] = g
    return o
def alarm(X, mark, up): a = X > mark if up else X < mark; return np.where(a.any(1), a.argmax(1), 10 ** 6)
def tune(X, up, W0=0, yrs=10):
    """mark with one first alarm in ten years: 1 - exp(-1) = 63% alarmed within ten years"""
    Y = X[:, W0:W0 + yrs * 52]; e = Y.max(1) if up else Y.min(1); return float(np.quantile(e, 1 - .632 if up else .632))
G5 = 5 * 52; base = {}; al = sims(M0)
for nm, hz in (("fixed", 0.), ("living", .1)): base[nm] = post(al, hz)
D = {}; EXTRA = {S: sims(S, path=np.where(np.arange(WK) < G5, M0, S)) for S in (0., -.5)}; FR = {S: sims(S) for S in (0., -.5)}
mk = lambda a: [None if x > 10 ** 5 else x for x in np.quantile(a, [.25, .5, .75]) * 12 / 52]
def det(lab, f, mark, up, W=G5):
    o = {"mark": mark}; a0 = f(al); w = np.maximum.accumulate(a0, 1) if False else a0; o["false alarms: share of good histories alarmed within 5 / 10 years of the start"] = [float((alarm(a0, mark, up) < y * 52).mean()) for y in (5, 10)]
    for S in (0., -.5):
        a = f(EXTRA[S]); ok = alarm(a[:, :G5], mark, up) > 10 ** 5; q = alarm(a[ok, G5:], mark, up); o[f"months, after 5 good years, to {S:g}"] = mk(q); o[f"seen within 1, 2, 3, 5 years, to {S:g}"] = [float((q < y * 52).mean()) for y in (1, 2, 3, 5)]; q = alarm(f(FR[S]), mark, up); o[f"months, bad from the first day, {S:g}"] = mk(q)
    D[lab] = o
for nm, hz in (("fixed", 0.), ("living", .1)):
    f = {i: (lambda X, i=i, hz=hz: post(X, hz)[i]) for i in (0, 1)}; det(nm + ": belief E below 0", f[0], 0., False); det(nm + ": chance of zero or less above 50%", f[1], .5, True); m = tune(f[0](al), False); det(nm + ": E below the mark with one false alarm in ten years", f[0], m, False)
f = lambda X: cusum(X, M0, 0.); det("CUSUM, one false alarm in ten years (best possible)", f, tune(f(al), True), True); f = lambda X: cusum(X, M0, -.5); det("CUSUM tuned to -.5, same false alarms", f, tune(f(al), True), True)
O["detection"] = D
# ---- best action
O["action"] = {f"E {e:g}": {f"caution {l}": float(np.clip(e / (l * SW * (1 + (.35 * SW) ** 2)), 0, 1)) for l in (1, 2, 4)} for e in (.8, .5, .4, .3, .2, .1, 0., -.2)}
# worth of acting on the belief, when the truth lives by the living prior or never changes: growth in points a year over always full size, first ten years
def truth(N, hz):
    s = rng.choice(GR, N, p=PRI); P_ = np.zeros((N, WK))
    for t in range(WK): u = rng.random(N) < hz * 7 / 365; s = np.where(u, rng.choice(GR, N, p=NEW), s); P_[:, t] = s
    return P_
V = {}
for nm, tz in (("truth lives", .1), ("truth fixed", 0.), ("truth dies after 3 years and returns after 6", None), ("truth is planning level", -1), ("truth is zero from the start", -2)):
    N = 3000; P_ = truth(N, tz) if tz is not None and tz >= 0 else np.full((N, WK), M0); P_ = np.zeros_like(P_) if tz == -2 else P_
    if tz is None: P_[:, 3 * 52:6 * 52] = 0.
    Z = sims(0, N, P_); E, Q, _ = post(Z, .1); T = 520; gain = lambda w: 100 * float((((w - 1) * P_[:, :T] * SW - .5 * 2 * (w ** 2 - 1) * SW ** 2)).mean()); lag = lambda w: np.hstack([np.ones((N, 1)), w[:, :T - 1]]); st = np.ones((N, T)); on = np.ones(N, bool)
    for t in range(T): st[:, t] = on; on = np.where(on, E[:, t] > 0, E[:, t] > .2)
    V[nm] = dict(size_by_belief=gain(lag(np.clip(E / (2 * SW), 0, 1))), half_when_E_below_quarter=gain(lag(np.where(E < .25, .5, 1.))), stop_below_0_back_at_02=gain(st), perfect=gain(np.clip(P_[:, :T] / (2 * SW), 0, 1)), time_below_full=float((E[:, :T] < 2 * SW).mean()))
O["worth of acting (points a year, caution 2)"] = V
# ---- reading days for the forward test: total above T-bills from the start
F = {}; cs = {S: np.cumsum(sims(S, 6000), 1) * SW / 365 ** .5 * 100 for S in (1.4, M0, .4, 0., -.5)}
for mo in (3, 6, 12, 24, 36):
    w = int(mo * 52 / 12) - 1; g = cs[M0][:, w]; lo, vlo = np.quantile(g, [.05, .01]); F[f"{mo} months"] = dict(middle=float(np.median(g)), mark5=float(lo), mark1=float(vlo), chance_below_mark5={f"{S:g}": float((cs[S][:, w] < lo).mean()) for S in cs}, chance_below_mark1={f"{S:g}": float((cs[S][:, w] < vlo).mean()) for S in cs}); X = cs[M0][:, :w + 1] / 100; e = np.exp(X - np.arange(1, w + 2) * 7 / 365 * SW ** 2 / 2); dd = 1 - (e / np.maximum.accumulate(np.maximum(e, 1), 1)).min(1); F[f"{mo} months"]["fall_95_99"] = (100 * np.quantile(dd, [.95, .99])).tolist(); q = sims(M0, 1500); z7 = q[:, :w + 1]; F[f"{mo} months"]["swing_90_range"] = (100 * SW * np.quantile((z7 ** 2).mean(1) ** .5 / 7 ** .5, [.05, .95])).tolist()
O["reading days"] = F; print(json.dumps(clean(O), indent=1)); save("belief", O)
