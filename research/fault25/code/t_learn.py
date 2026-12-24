"""Tests 18 CLONE1, 19 CLONE2S-TEN, 24 MI1-A-BTC. Learning on real coins (set A) instead of remade weeks; exam on set B."""
from t_trend import *
from numba import njit
@njit(cache=True)
def rules(lp, v, L1, L2, stop):
    """Enter when the L1-day move is up, leave when the L2-day move is down or the price is `stop` monthly swings below its high since entry. Holding in force at each day's end."""
    n, m = lp.shape; o = np.zeros((n, m))
    for j in range(m):
        on = 0.; hi = -1e9; k = max(L1, L2)
        for t in range(k, n):
            if lp[t, j] != lp[t, j] or lp[t - k, j] != lp[t - k, j]: on = 0.; o[t, j] = np.nan; continue
            a = lp[t, j] - lp[t - L1, j]; c = lp[t, j] - lp[t - L2, j]
            if on == 0. and a > 0 and c > 0: on = 1.; hi = lp[t, j]
            elif on == 1.:
                hi = max(hi, lp[t, j])
                if c <= 0 or (stop > 0 and lp[t, j] < hi - stop * v[t, j] * 30 ** .5): on = 0.
            o[t, j] = on
        o[:k, j] = np.nan
    return o
daily = lambda w: w
LK = (10, 15, 20, 30, 45, 60, 90, 120); STOPS = (0., 1., 2., 3.); SET = [(a, c, s) for a in LK for c in LK for s in STOPS]
def acc(H, r, u, cost=.0015):
    w = (H * u).shift(1); x = w * r - w.diff().abs() * cost; return x.where(w.notna() & r.notna())
def best(X, a, z): return max(X, key=lambda q: (lambda s: s.mean() / s.std())(X[q][a:z]))
def clone1(r, A, B, first=2020, cost=.0015):
    lp = np.log1p(r.fillna(0)).cumsum().where(r.notna()); v = ewv(r); u = (.10 / 365 ** .5 / v).clip(upper=1.5); X, Y = {}, {}
    for q in SET: H = pd.DataFrame(rules(lp.values, v.values, *q), r.index, r.columns); x = acc(H, r, u, cost); X[q] = x[A].mean(axis=1).fillna(0); Y[q] = x[B]
    pick = {y: best(X, None, f"{y - 1}-12-25") for y in range(first, r.index[-1].year + 1)}; n = pd.concat([Y[q].loc[str(y)] for y, q in pick.items()]); o = Y[(30, 30, 0.)].loc[n.index]; ok = n.notna() & o.notna(); return pool(o.where(ok).fillna(0), ok), pool(n.where(ok).fillna(0), ok), pick
# ---- ten sizing knobs, one at a time
KN = dict(half_life=(10, 40, 60), slow_weight=(.25, .5, 1.), power=(.5, .75, 1.25, 1.5), spike_trigger=(1.4, 1.8, 2.2), spike_share=(0., .5), range_weight=(.5, 1.), first_day=(.33, .5), days_to_full=(10, 20), brake_level=(.10, .15, .25), brake_share=(0., .5)); NEEDS = dict(spike_share=dict(spike_trigger=1.6), spike_trigger=dict(spike_share=.5), first_day=dict(days_to_full=10), days_to_full=dict(first_day=.33), brake_level=dict(brake_share=.5), brake_share=dict(brake_level=.15)); BASE = dict(half_life=20, slow_weight=0., power=1., spike_trigger=99., spike_share=1., range_weight=0., first_day=1., days_to_full=0, brake_level=9., brake_share=1.)
def pre(r, hl): return dict(r=r, hl=hl, V={h: ewv(r, h) for h in (5, 10, 20, 40, 60, 120)}, on=(np.log1p(r.fillna(0)).cumsum().where(r.notna()).diff(30) > 0).astype(float).where(r.notna()))
def sized(M, k, cost, ppy=365, cap=1.5):
    V = M["V"]; v = V[k["half_life"]]; v = v * (1 - k["slow_weight"]) + V[120] * k["slow_weight"]; v = v if not k["range_weight"] or M["hl"] is None else v * (1 - k["range_weight"]) + M["hl"] * k["range_weight"]; med = V[120].expanding(100).median(); u = (.10 / ppy ** .5) / (v ** k["power"] * med ** (1 - k["power"])); w = M["on"] * u.clip(upper=cap); w = w * np.where(V[5] / V[60] > k["spike_trigger"], k["spike_share"], 1.)
    if k["days_to_full"]: on = M["on"].fillna(0); g = on.cumsum(); age = g - g.where(on == 0).ffill().fillna(0); w = w * np.clip(k["first_day"] + (1 - k["first_day"]) * (age - 1) / k["days_to_full"], k["first_day"], 1)
    if k["brake_level"] < 1: e = (w.shift(1) * M["r"]).fillna(0).cumsum(); w = w * np.where(e.cummax() - e > k["brake_level"] * .5, k["brake_share"], 1.)
    w = w.shift(1); x = w * M["r"] - w.diff().abs() * cost; ok = w.notna() & M["r"].notna(); return pool(x.where(ok).fillna(0), ok, ppy=ppy)
def learn_knobs(P, t_need=1.):
    """P: practice panels [(M, cost, ppy, cap)]. Each knob alone; kept only if its best value beats today by more than one error, then moved half of the evidence (value kept, size of the change shrunk by averaging holdings later)."""
    T0 = [sized(M, BASE, c, y, cp) for M, c, y, cp in P]; got = {}
    for kn, vals in KN.items():
        R = {}
        for v in vals:
            k = BASE | NEEDS.get(kn, {}) | {kn: v}; g = [eqgain(a, sized(M, k, c, y, cp), ppy=y, B=300) for a, (M, c, y, cp) in zip(T0, P)]; w = [1 / q["se"] ** 2 if q["se"] > .001 else 0. for q in g]; R[v] = (sum(a * q["gain"] for a, q in zip(w, g)) / max(sum(w), 1e-9), max(sum(w), 1e-9) ** -.5)
        v = max(R, key=lambda z: R[z][0] / R[z][1]); got[kn] = dict(value=v, gain=round(R[v][0], 2), se=round(R[v][1], 2), kept=bool(R[v][0] / R[v][1] > t_need))
    return got
def exam(got, M, cost, ppy=365, cap=1.5):
    a = sized(M, BASE, cost, ppy, cap); K = [sized(M, BASE | NEEDS.get(k, {}) | {k: g["value"]}, cost, ppy, cap) for k, g in got.items() if g["kept"]]; return a, (pd.concat(K, axis=1).mean(axis=1) if K else a)
def shuffled(r, seed, L=30):
    g = np.random.default_rng(seed); n = len(r); i = np.concatenate([np.arange(s, s + L) for s in g.integers(300, n - L, n // L + 1)])[:n]; return i
if __name__ == "__main__":
    which = sys.argv[1]; W = coins(); r = W["r"]; A = [c for c in r if half(c) == "A"]; B = [c for c in r if half(c) == "B"]; O = {}
    if which == "clone1":
        i = shuffled(r["2019":], 25018); base = r["2019":]; base = base.loc[:, base.notna().sum() > 1200].fillna(0); G = {}
        for nm, amp, sd in (("nothing to learn, 1", 0., 11), ("nothing to learn, 2", 0., 12), ("nothing to learn, 3", 0., 13), ("slow trends planted", .10, 7)):
            g = np.random.default_rng(sd); q = pd.DataFrame(base.values[g.integers(0, len(base), len(base))], base.index, base.columns); q = q - q.mean()
            if amp: x = np.zeros(q.shape); e = g.standard_normal(q.shape); [x.__setitem__(t, .99 * x[t - 1] + .141 * e[t]) for t in range(1, len(x))]; q = q + amp * x * q.std().values
            a, n, pk = clone1(q, [c for c in q if half(c) == "A"], [c for c in q if half(c) == "B"], 2021); G[nm] = dict(eqgain(a, n), last_pick=pk[2025])
        O["controls"] = G; a, n, pk = clone1(r, A, B); O["PRIMARY learned against 30-day rule, set B"] = eqgain(a, n); a2, n2, _ = clone1(r, A, B, cost=.003); O["doubled"] = eqgain(a2, n2)["gain"]; O["learned settings by year (enter, leave, stop)"] = pk; O["sharpe"] = [sr(a)["sr"], sr(n)["sr"]]; O["mint"] = mint(n, n, n2); a, n, _ = clone1(r, B, A); O["halves swapped"] = eqgain(a, n); series("CLONE1", n)
    if which == "ten":
        hl = (np.log(W["h"] / W["l"]) ** 2 / (4 * np.log(2))).ewm(halflife=20, min_periods=20).mean() ** .5; I = {s: yh(s).c for s in "^GSPC ^IXIC ^N225 ^FTSE ^GDAXI ^HSI ^FCHI ^GSPTSE ^AORD ^STI ^KS11 ^TWII ^BSESN ^AEX ^SSMI ^KLSE ^BFX ^ATX".split()}; q = pd.DataFrame(I)["1970":"2025"]; q = q[q.index.dayofweek < 5].ffill(limit=5).pct_change(fill_method=None).clip(-.4, .4); odd = list(q)[::2]; ev = list(q)[1::2]
        PA = [(pre(r[A], hl[A]), .0015, 365, 1.5), (pre(q[odd], None), .0005, 252, 3.)]
        s5 = (ewv(r, 5) / ewv(r, 60) > 1.5).shift(1).fillna(False).astype(bool); on = (np.log1p(r.fillna(0)).cumsum().diff(30) > 0).shift(1).fillna(False).astype(bool); pl = r - .03 * (s5 & on)      # planted lesson: the day after a jump in swings is poor while the trend is up
        gp = learn_knobs([(pre(pl[A], hl[A]), .0015, 365, 1.5)]); a, n = exam(gp, pre(pl[B], hl[B]), .0015); told = sized(pre(pl[B], hl[B]), BASE | dict(spike_trigger=1.4, spike_share=0.), .0015); O["control: planted lesson"] = dict(recovered=eqgain(a, n), told_the_answer=eqgain(a, told), kept={k: v for k, v in gp.items() if v["kept"]})
        got = learn_knobs(PA); O["learned"] = got; a, n = exam(got, pre(r[B], hl[B]), .0015); a2, n2 = exam(got, pre(r[B], hl[B]), .003); O["PRIMARY learned size against today's, set B"] = eqgain(a, n); O["doubled"] = eqgain(a2, n2)["gain"]; O["sharpe"] = [sr(a)["sr"], sr(n)["sr"]]; a, m = exam(got, pre(q[ev], None), .0005, 252, 3.); O["other half of the indexes"] = eqgain(a, m, ppy=252); O["mint"] = mint(n, n, n2); series("CLONE2S-TEN", n)
    if which == "ev":
        lp = np.log1p(r.fillna(0)).cumsum().where(r.notna()); v = ewv(r); z = lp.diff(30) / (v * 30 ** .5); fw = (lp.shift(-10) - lp).where(lp.shift(-10).notna()) / (v * 10 ** .5); edges = [0, .25, .5, 1, 1.5, 2.5, 99]; F_ = r.copy() * np.nan; Pr = F_.copy(); BR = []
        bt = b.rets().btc["2014-10-01":].to_frame("BTC"); lb = np.log1p(bt).cumsum(); vb = ewv(bt); zb = lb.diff(30) / (vb * 30 ** .5); hb = zb.copy() * np.nan; tab = {}
        for y in range(2019, 2026):
            s = z.index < f"{y}-01-01"; s &= z.index < pd.Timestamp(f"{y}-01-01") - 12 * D; Z, Y = z[A][s].stack(), fw[A][s].stack(); q = pd.concat([Z, Y], axis=1, keys=["z", "y"]).dropna(); q = q[q.z > 0]; p0 = float((q.y > 0).mean()); a0 = float(q.y[q.y > 0].mean()); l0 = float(q.y[q.y <= 0].mean()); T = {}
            for i in range(6):
                g = q[(q.z > edges[i]) & (q.z <= edges[i + 1])].y; n = len(g) / 200.; k = 20.                                          # about 200 overlapping, linked coin-days make one independent case
                T[i] = ((n * float((g > 0).mean() if len(g) else p0) + k * p0) / (n + k), (n * float(g[g > 0].mean() if (g > 0).any() else a0) + k * a0) / (n + k), (n * float(g[g <= 0].mean() if (g <= 0).any() else l0) + k * l0) / (n + k))
            tab[y] = {str(edges[i]): [round(x, 3) for x in T[i]] for i in T}; ev = np.array([T[i][0] * T[i][1] + (1 - T[i][0]) * T[i][2] for i in range(6)]); pr = np.array([T[i][0] for i in range(6)])
            for tgt, zz, vv, cost in ((F_, z, v, .0015), (hb, zb, vb, .001)):
                m = zz.index.year == y; q = zz[m]; idx = np.clip(np.digitize(q.values, edges) - 1, 0, 5); tgt[m] = np.where(q.values > 0, (ev[idx] * vv[m].values * 10 ** .5 > 2 * cost) * 1., np.where(np.isfinite(q.values), 0., np.nan))
            m = z.index.year == y; q = pd.concat([z[B][m].stack(), fw[B][m].stack()], axis=1, keys=["z", "y"]).dropna(); q = q[q.z > 0]; w_ = (q.y > 0) * 1.; BR.append(((w_ - p0) ** 2 - (w_ - pr[np.clip(np.digitize(q.z, edges) - 1, 0, 5)]) ** 2).groupby(level=0).mean())
        br = pd.concat(BR); e = float(b._sums([br.values], 91, 2000, 5)[0].std()); O["chance forecast against the plain win rate (Brier gain, thousandths)"] = [round(1000 * float(br.mean()), 3), round(1000 * e, 3)]
        on = (z > 0).astype(float).where(z.notna()); a = "2019-01-01"; go_ = lambda s, k: book(s[B][a:], r[B][a:], .0015, hold=daily)[0][k]; O["PRIMARY expected-value filter against the plain rule, set B"] = eqgain(go_(on, 1), go_(F_, 1)); O["doubled"] = eqgain(go_(on, 2), go_(F_, 2))["gain"]; O["share of buy days kept"] = round(float((F_[B][a:] == 1).sum().sum() / (on[B][a:] == 1).sum().sum()), 3); O["table"] = tab
        ub = (.4 / 365 ** .5 / vb).clip(upper=.85); f = lambda s, k: money((s * ub), bt, .001, None, k)[a:].BTC; ob = (zb > 0) * 1.; O["Bitcoin, used history"] = dict(eqgain(f(ob, 1), f(hb, 1), vol=100 * float(f(ob, 1).std() * 365 ** .5)), kept=round(float((hb[a:] == 1).sum().iloc[0] / (ob[a:] == 1).sum().iloc[0]), 3)); O["mint"] = mint(go_(F_, 0), go_(F_, 1), go_(F_, 2)); series("MI1-A-BTC", go_(F_, 1))
    save("learn_" + which, O)
