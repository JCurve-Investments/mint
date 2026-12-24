"""Test 9 TWO-STATE: rising/falling model with fat tails and a floor on state length, fitted on set A before each January, exam on set B."""
from t_trend import *
from numba import njit, prange
import itertools
@njit(cache=True)
def filt(z, mu, md, su, sd, sc):
    """Chance of the rising state after each day; log likelihood. Student t with 4 degrees, common scale."""
    n = len(z); p = .5; L = 0.; o = np.full(n, np.nan)
    for t in range(n):
        x = z[t]
        if x != x: continue
        q = p * su + (1 - p) * (1 - sd); a = (1 + ((x - mu) / sc) ** 2 / 4) ** -2.5; b_ = (1 + ((x - md) / sc) ** 2 / 4) ** -2.5; m = q * a + (1 - q) * b_; L += np.log(m / sc); p = q * a / m; o[t] = p
    return o, L
@njit(cache=True, parallel=True)
def liks(Z, P, sc):
    out = np.zeros(len(P))
    for i in prange(len(P)):
        for j in range(Z.shape[1]): out[i] += filt(Z[:, j], P[i, 0], P[i, 1], P[i, 2], P[i, 3], sc)[1]
    return out
GR = np.array([g for g in itertools.product((.01, .02, .03, .05, .08, .12, .20), (.01, 0., -.02, -.04, -.07, -.12, -.20), (.95, .97, .98, .99, .995, .998), (.95, .97, .98, .99, .995, .998)) if g[0] > g[1]])
def fit(Z, sc=.72): return GR[int(np.argmax(liks(Z, GR, sc)))]
daily = lambda w: w
def go(r, A, B, first=2019, cost=.0015, fit_it=True):
    z = (r / ewv(r).shift(1)).clip(-8, 8); prob = pd.DataFrame(np.nan, r.index, B); par = {}
    for y in range(first, r.index[-1].year + 1):
        zi = z[A][:f"{y - 1}-12-31"]; q = fit(zi.values); par[y] = q.tolist(); m = z.index.year == y
        for k in B: prob.loc[m, k] = filt(z[k][:f"{y}-12-31"].values, *q, .72)[0][-int((m & (z.index <= f"{y}-12-31")).sum()):]
    nxt = prob.copy()
    for y, q in par.items(): m = z.index.year == y; nxt[m] = prob[m] * q[2] + (1 - prob[m]) * (1 - q[3])
    on = (nxt > .5).astype(float).where(nxt.notna()); lp = np.log1p(r[B].fillna(0)).cumsum().where(r[B].notna()); tr = (lp.diff(30) > 0).astype(float).where(lp.diff(30).notna() & nxt.notna()); on = on.where(tr.notna()); a = f"{first}-01-01"
    P, _ = book(on[a:], r[B][a:], cost, hold=daily); Q, _ = book(tr[a:], r[B][a:], cost, hold=daily); H, _ = book(tr.notna().astype(float).where(tr.notna())[a:], r[B][a:], cost, hold=daily); return P, Q, H, par, on, tr, nxt
if __name__ == "__main__":
    W = coins(); r = W["r"]; A = [c for c in r if half(c) == "A"]; B = [c for c in r if half(c) == "B"]; O = {}
    rng = np.random.default_rng(25009); G = []                          # control: made-up markets with two real states of 40 days, fat tails
    for i in range(3):
        n, m = 1500, 60; s = np.zeros((n, m)); s[0] = rng.random(m) < .5
        for t in range(1, n): s[t] = np.where(rng.random(m) < 1 / 40, 1 - s[t - 1], s[t - 1])
        x = pd.DataFrame(.04 * (rng.standard_t(4, (n, m)) / 2 ** .5 + np.where(s > 0, .18, -.12)), pd.date_range("2020-01-01", periods=n), [f"m{j}" for j in range(m)]); P, Q, H, par, *_ = go(x, list(x)[:30], list(x)[30:], 2022); G.append([sr(P[1])["sr"], sr(Q[1])["sr"]])
    O["control, two true states: model against 30-day trend (reward for risk)"] = np.round(np.mean(G, 0), 2).tolist()
    P, Q, H, par, on, tr, nx = go(r, A, B); O["PRIMARY model against 30-day trend, set B"] = eqgain(Q[1], P[1]); O["doubled"] = eqgain(Q[2], P[2])["gain"]; O["model"] = sr(P[1]); O["trend"] = sr(Q[1])["sr"]; O["always long"] = sr(H[1])["sr"]; O["fitted"] = par; O["coins"] = len(B); O["same call on days"] = round(float((on == tr)[on.notna() & tr.notna()].stack().mean()), 3); O["mint"] = mint(*[P[k] for k in (0, 1, 2)]); series("TWO-STATE", P[1])
    bt = b.rets().btc["2014-10-01":].to_frame("BTC"); zz = (bt / ewv(bt).shift(1)).clip(-8, 8).BTC; o = []
    for y, q in par.items(): p = pd.Series(filt(zz[:f"{y}-12-31"].values, *q, .72)[0], zz[:f"{y}-12-31"].index); o.append((p * q[2] + (1 - p) * (1 - q[3]))[str(y)])
    p = pd.concat(o); t30 = np.log1p(bt.BTC).cumsum().diff(30) > 0; u = (.4 / 365 ** .5 / ewv(bt.BTC)).clip(upper=.85); f = lambda s: money((s * u.reindex(s.index)), bt.BTC.reindex(s.index), .001); O["Bitcoin, used history"] = eqgain(f(t30[p.index] * 1.), f((p > .5) * 1.), vol=100 * float(f(t30[p.index] * 1.).std() * 365 ** .5))
    save("state", O)
