"""Tests 15 SIM1-LEARNER, 20 C5-COMBINED, 22 MISTAKES, 23 DEADCLUE on the coin panel. usage: t_panel.py learner | combined | mistakes | dead"""
from t_trend import *
LAGS = 20
def nwt(s):
    """t of the mean of a daily series, 20 lags."""
    s = s[np.isfinite(s)]; n = len(s); m = s.mean(); u = s - m; g = (u * u).sum(); g += 2 * sum((1 - l / (LAGS + 1)) * (u[l:] * u[:-l]).sum() for l in range(1, LAGS + 1)); return m / (max(g, 1e-30) ** .5 / n), m
def facts(W):
    p, r, qv, f = W["c"], W["r"], W["qv"], W["f"]; lp = np.log1p(r.fillna(0)).cumsum().where(r.notna()); v = ewv(r); m = lambda k: lp.diff(k) / (v * k ** .5); hi = np.log(W["h"] / W["l"]); lq = np.log(qv.where(qv > 0)); bt = b.rets().btc.reindex(r.index); lb = np.log1p(bt.fillna(0)).cumsum(); vb = ewv(bt); wide = lambda s: pd.DataFrame(np.repeat(s.values[:, None], r.shape[1], 1), r.index, r.columns).where(r.notna()); br = (lp.diff(30) > 0).where(lp.diff(30).notna()).mean(axis=1)
    return {"yesterday": m(1), "week": m(5), "month": m(30), "quarter": m(90), "half year": m(180), "swings against usual": np.log(ewv(r, 5) / ewv(r, 60)), "day range": hi.rolling(5).mean() / hi.rolling(60).mean() - 1, "volume jump": lq.rolling(3).mean() - lq.rolling(60).mean(), "volume trend": lq.rolling(30).mean() - lq.rolling(180, min_periods=90).mean(), "below the high": (lp - lp.rolling(180, min_periods=90).max()) / (v * 180 ** .5), "biggest day": r.rolling(20).max() / v, "lopsided": r.rolling(60).skew(), "funding": f.rolling(7, min_periods=5).mean() * 1000, "funding change": (f.rolling(3).mean() - f.rolling(30, min_periods=20).mean()) * 1000, "Bitcoin week": wide(lb.diff(5) / (vb * 5 ** .5)), "Bitcoin month": wide(lb.diff(30) / (vb * 30 ** .5)), "share of coins rising": wide(br - br.rolling(180, min_periods=90).mean())}
def target(r, h=5): lp = np.log1p(r.fillna(0)).cumsum().where(r.notna()); return (lp.shift(-h) - lp) / (ewv(r) * h ** .5)
def scale(x, tr): q = x[tr].stack(); return ((x - q.mean()) / q.std()).clip(-3, 3)
def learner(X, y, A, B, start="2020-01-01", alpha=.025, drop=None):
    """One clue at a time, pooled over the coins of A, refitted each quarter on finished outcomes; passing clues forecast the coins of B."""
    N = st.norm.isf(alpha / 2 / len(X)); ix = y.index; Q = pd.date_range(start, ix[-1], freq="QS"); f = pd.DataFrame(0., ix, B); act = {k: [] for k in X}; ya = y[A].clip(-3, 3); T_ = {}
    for i, q in enumerate(Q):
        tr = ix < q - 6 * D; te = (ix >= q) & (ix < (Q[i + 1] if i + 1 < len(Q) else END)); n = 0
        for k, x in X.items():
            z = scale(x, tr); s = (z[A][tr] * ya[tr]).astype(float); d = s.sum(axis=1).values / np.maximum(s.notna().sum(axis=1).values, 1); ok = s.notna().sum(axis=1).values >= 10
            if ok.sum() < 500: continue
            t, m = nwt(d[ok]); T_[k] = round(float(t), 2)
            if abs(t) > N and not (drop and drop(d[ok], np.sign(t))): act[k].append(str(q)[:7]); f.loc[te] = f.loc[te].add((z[B][te] * m).fillna(0).values); n += 1
        if n: f.loc[te] /= n
    return f, act, T_
def trade(f, r, fd, cost=.0015, start="2020-01-01"):
    s = f.stack(); s = s[s != 0]; sg = (f / f.abs().where(f != 0).expanding(1).mean().mean(axis=1).replace(0, np.nan).ffill().values[:, None]).clip(-2.5, 2.5) if len(s) else f; sg = sg.fillna(0).where((sg >= 0) | fd.notna(), 0.).rolling(5, min_periods=1).mean(); P, _ = book(sg.where(r.notna())[start:], r[start:], cost, fd.fillna(0)[start:], hold=lambda w: w); return P
def fake(n, m, rho, days, seed, hl=5):
    """Fat-tailed markets with a common part (link .5 between markets) and, in each, its own clue known the day before; `rho` = daily link, one value per day."""
    g = np.random.default_rng(seed); c = g.standard_t(4, (days, 1)) / 2 ** .5; e = .7071 * c + .7071 * g.standard_t(4, (days, m)) / 2 ** .5; a = .5 ** (1 / hl); x = np.zeros((days, m)); u = g.standard_normal((days, m)); x[0] = u[0]
    for t in range(1, days): x[t] = a * x[t - 1] + (1 - a * a) ** .5 * u[t]
    e[1:] += np.asarray(rho)[1:, None] * x[:-1]; return x, e
if __name__ == "__main__":
    which = sys.argv[1]; O = {}
    if which == "learner":
        for nm, rho in (("nothing planted", 0.), ("weak clue .03", .03), ("clue .05", .05)):
            F_, H = 0, 0
            for s in range(30):
                x, e = fake(1, 40, np.full(2200, rho), 2200, 25150 + s); y = (np.cumsum(np.vstack([e, np.zeros((5, 40))]), 0)[5:] - np.cumsum(e, 0))[:-5] / 5 ** .5; g = np.random.default_rng(s); Z = [x] + [fake(1, 40, np.zeros(2200), 2200, 90000 + 20 * s + k)[0] for k in range(16)]; T = [abs(nwt((z[:-5] * np.clip(y, -3, 3)).mean(1))[0]) > st.norm.isf(.025 / 2 / 17) for z in Z]; F_ += T[0]; H += any(T[1:])
            O["control " + nm] = dict(found=round(F_ / 30, 2), any_false_clue=round(H / 30, 2))
        W = coins(); r = W["r"]; A = [c for c in r if half(c) == "A"]; B = [c for c in r if half(c) == "B"]; X = {k: x.astype(float) for k, x in facts(W).items()}; y = target(r).astype(float); pd.to_pickle((X, y), f"{F}/facts{PANEL}.pkl"); f, act, T_ = learner(X, y, A, B); P = trade(f, r[B], W["f"][B]); O["PRIMARY clues that passed on A, traded on B"] = sr(P[1]); O["gross"] = sr(P[0])["sr"]; O["doubled"] = sr(P[2])["sr"]; O["quarters each clue passed (of 22)"] = {k: len(v) for k, v in act.items()}; O["last t"] = T_; O["mint"] = mint(P[0], P[1], P[2]); O["forecast link on B"] = panel_link(f.where(f != 0)["2020":], y[B]["2020":]); O["by year"] = {int(q): round(100 * float(z.sum()), 1) for q, z in P[1].groupby(P[1].index.year)}; series("SIM1-LEARNER", P[1])
        tr_ = book((X["month"][B] > 0).astype(float).where(X["month"][B].notna())["2020":], r[B]["2020":], .0015, hold=lambda w: w)[0][1]; O["link with a plain coin trend book"] = round(float(tr_.corr(P[1])), 2); O["over the plain coin trend book"] = eqgain(tr_, P[1])
        f2, _, _ = learner(X, y, B, A); P2 = trade(f2, r[A], W["f"][A]); O["halves swapped"] = sr(P2[1])
    if which == "dead":
        def run(m, rho, seeds, hs, back=250):
            """Clue alive four years, dead two. Watch: one-sided running sum of (half the learned strength - today's strength)."""
            R = {h: [0, 0, 0] for h in hs}; found = 0
            for s in seeds:
                x, e = fake(1, m, np.r_[np.full(1460, rho), np.zeros(730)], 2190, s); q = (x[:-1] * np.clip(e[1:], -4, 4)).mean(1); t0 = 730; mu, sd = q[:t0].mean(), q[:t0].std()
                if mu / sd * t0 ** .5 < 2.24: continue
                found += 1; inc = (mu / 2 - q[t0:]) / sd; c = 0.; hit = {h: None for h in hs}
                for t, z in enumerate(inc):
                    c = max(0., c + z)
                    for h in hs:
                        if hit[h] is None and c > h: hit[h] = t
                for h in hs:
                    R[h][0] += hit[h] is not None and hit[h] < 730; R[h][1] += hit[h] is not None and 730 <= hit[h] < 1095; R[h][2] += not (hit[h] is not None and hit[h] < 730)
            return {h: dict(wrongly_dropped_a_year=round(1 - (1 - a / max(found, 1)) ** .5, 3), dead_dropped_within_a_year=round(c / max(d, 1), 3)) for h, (a, c, d) in R.items()}, round(found / len(seeds), 3)
        hs = (4, 6, 8, 10, 12, 15, 20, 25, 30, 40)
        for nm, m, rho in (("one market, link .10 (the old test)", 1, .10), ("40 markets, link .10", 40, .10), ("40 markets, link .03", 40, .03), ("40 markets, link .02", 40, .02)):
            pr, _ = run(m, rho, range(252300, 252450), hs); ok = [h for h in hs if pr[h]["wrongly_dropped_a_year"] <= .08]; h = min(ok) if ok else max(hs); ex, fo = run(m, rho, range(253000, 253400), (h,)); O[nm] = dict(limit=h, found=fo, **ex[h])
        W = coins(); r = W["r"]; A = [c for c in r if half(c) == "A"]; B = [c for c in r if half(c) == "B"]; X, y = pd.read_pickle(f"{F}/facts{PANEL}.pkl"); H_ = O["40 markets, link .03"]["limit"]
        def drop(d, sg):
            q = d[::5] * sg; n = len(q); a = q[:-52]; mu, sd = a.mean(), a.std(); c = 0.
            for z in (mu / 2 - q[-104:]) / sd: c = max(0., c + z)
            return c > H_ / 5 ** .5
        f, act, _ = learner(X, y, A, B, drop=drop); P = trade(f, r[B], W["f"][B]); f0, _, _ = learner(X, y, A, B); P0 = trade(f0, r[B], W["f"][B]); O["real coins: with the drop rule against without"] = eqgain(P0[1], P[1]); O["with"] = sr(P[1]); O["without"] = sr(P0[1])["sr"]; O["mint"] = mint(P[0], P[1], P[2]); O["quarters kept"] = {k: len(v) for k, v in act.items()}; series("DEADCLUE", P[1])
    if which == "combined":
        W = coins(); r = W["r"]; A = [c for c in r if half(c) == "A"]; B = [c for c in r if half(c) == "B"]; v = ewv(r); lp = np.log1p(r.fillna(0)).cumsum().where(r.notna()); wide = lambda s: pd.DataFrame(np.repeat(s.values[:, None], r.shape[1], 1), r.index, r.columns).where(r.notna())
        S = lambda n: pd.read_csv(f"/home/user/wt/ll06yn/research/timemachine/data/store/{n}.csv.gz").assign(t=lambda q: pd.to_datetime(q.t, utc=True).dt.tz_localize(None).dt.normalize()).set_index("t").close.pipe(lambda q: q[~q.index.duplicated()][:END - D]).reindex(r.index, method="ffill", limit=5)
        vx, dx = np.log(S("y_vix")).diff(7), np.log(S("y_dxy")).diff(7); sd = lambda s: s / s.rolling(365, min_periods=180).std().shift(1)
        C = {"week down is good": -lp.diff(7) / (v * 7 ** .5), "quarter up is good": lp.diff(90) / (v * 90 ** .5), "calm is good": -np.log(ewv(r, 5) / ewv(r, 60)) / .35, "falling share fear is good": -wide(sd(vx.shift(1))), "falling dollar is good": -wide(sd(dx.shift(1))), "low funding is good": -(W["f"].rolling(7, min_periods=5).mean() - .0003) / .0006}; C = {k: x.clip(-2.5, 2.5) for k, x in C.items()}; y = target(r); O["each clue on set B"] = {k: panel_link(x[B]["2019":], y[B]["2019":]) for k, x in C.items()}; O["each clue on set A"] = {k: panel_link(x[A]["2019":], y[A]["2019":])["link"] for k, x in C.items()}
        ev = sum(x.fillna(0) for x in C.values()) / 6; P = trade(ev[B].where(r[B].notna(), 0), r[B], W["f"][B], start="2019-01-01"); O["PRIMARY equal votes, set B"] = sr(P[1]); O["gross"] = sr(P[0])["sr"]; O["doubled"] = sr(P[2])["sr"]; O["mint"] = mint(P[0], P[1], P[2]); f = ev * 0.; Wt = {}
        for q in range(2020, 2026):
            tr = r.index < pd.Timestamp(f"{q}-01-01") - 6 * D; M_ = np.column_stack([x[A][tr].fillna(0).values.ravel() for x in C.values()]); yy = y[A][tr].clip(-3, 3).values.ravel(); k = np.isfinite(yy); M_, yy = M_[k], yy[k]; G = M_.T @ M_; w = np.linalg.solve(G + np.eye(6) * np.trace(G) / 6, M_.T @ yy); Wt[q] = np.round(w, 4).tolist(); m = r.index.year == q; f.loc[m] = sum(a * x.fillna(0) for a, x in zip(w, C.values())).loc[m].values
        P2 = trade(f[B].where(r[B].notna(), 0), r[B], W["f"][B]); O["learned small weights, set B"] = sr(P2[1]); O["weights"] = Wt; O["learned, mint"] = mint(P2[0], P2[1], P2[2])["points"]; series("C5-COMBINED", P[1])
        P3 = trade(ev[A].where(r[A].notna(), 0), r[A], W["f"][A], start="2019-01-01"); O["equal votes, set A"] = sr(P3[1])
    if which == "mistakes":
        W = coins(); r = W["r"]; X = facts(W); lp = np.log1p(r.fillna(0)).cumsum().where(r.notna()); m = lp.diff(30); on = m > 0; buy = on & ~on.shift(1).fillna(False).astype(bool) & m.shift(1).notna(); FN = ["week", "quarter", "half year", "swings against usual", "volume jump", "below the high", "biggest day", "Bitcoin week", "Bitcoin month", "share of coins rising"]; R = []
        for c in r:
            o_, l_ = on[c].values, lp[c].ffill().values
            for i in np.flatnonzero(buy[c].values):
                j = i + 1
                if j >= len(o_): continue
                while j < len(o_) - 1 and o_[j]: j += 1
                if np.isfinite(l_[i]) and np.isfinite(l_[j]): R.append((c, r.index[i], r.index[j], np.exp(l_[j] - l_[i]) - 1 - .003, *[X[k][c].values[i] for k in FN]))
        T = pd.DataFrame(R, columns=["c", "t", "out", "ret"] + FN).dropna().sort_values("t").reset_index(drop=True); T["w"] = (T.ret > 0) * 1.; T["set"] = T.c.map(half)
        def fitl(M_, y, wt, lam=30.):
            w = np.zeros(M_.shape[1] + 1); X1 = np.c_[np.ones(len(M_)), M_]; L = np.diag([1e-6] + [lam] * M_.shape[1])
            for _ in range(25): p = 1 / (1 + np.exp(-X1 @ w)); g = X1.T @ (wt * (p - y)) + L @ w; w = w - np.linalg.solve((X1 * (wt * p * (1 - p))[:, None]).T @ X1 + L, g)
            return w
        def predict(tr, te, k):
            mu, sd = tr[FN].mean(), tr[FN].std(); Z = lambda q: ((q[FN] - mu) / sd).clip(-4, 4).values; wt = np.where(tr.w == 0, k, 1.); w = fitl(Z(tr), tr.w.values, wt); s = Z(te) @ w[1:] + w[0]; s0 = Z(tr) @ w[1:] + w[0]; off = 0.
            for _ in range(30): p = 1 / (1 + np.exp(-(s0 + off))); off += (tr.w.mean() - p.mean()) / max((p * (1 - p)).mean(), 1e-6)      # overall chance put back to the true win rate, so only the ranking can differ
            return 1 / (1 + np.exp(-(s + off)))
        def walk(T, a, b_):
            L = []
            for y in range(2020, 2026):
                tr = T[(T.set == a) & (T.out < f"{y}-01-01")]; te = T[(T.set == b_) & (T.t.dt.year == y)].copy(); te["p0"] = tr.w.mean(); te["p1"] = predict(tr, te, 1.); te["p2"] = predict(tr, te, 2.); te["cut"] = float(np.median(predict(tr, tr, 2.))); L.append(te)
            return pd.concat(L)
        ll = lambda y, p: -(y * np.log(p) + (1 - y) * np.log(1 - p))
        def comp(E, a, c): d = (ll(E.w, E[a]) - ll(E.w, E[c])); g = pd.DataFrame(dict(d=d, n=1.)).groupby(E.t).sum().reindex(r.index[r.index >= "2020-01-01"], fill_value=0); s = b._sums(g.values.T, 91, 2000, 5); v = d.mean(); e = float((s[0] / np.maximum(s[1], 1e-9)).std()); return dict(gain=round(1000 * float(v), 2), se=round(1000 * e, 2), p=round(float(st.norm.sf(v / e)), 4))
        def auc(y, p): o = pd.Series(p).rank().values; n1 = (y == 1).sum(); return round(float((o[np.asarray(y) == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1))), 3)
        g = np.random.default_rng(22); T2 = T.copy(); s_ = .5 * ((T["volume jump"] - T["volume jump"].mean()) / T["volume jump"].std()).clip(-3, 3) - .8; T2["w"] = (g.random(len(T)) < 1 / (1 + np.exp(-s_))) * 1.; E = walk(T2, "A", "B"); O["control, a real fact planted (thousandths of log loss over the plain win rate)"] = [comp(E, "p0", "p1"), auc(E.w, E.p1)]
        E = walk(T, "A", "B"); O["buy signals"] = [int((T.set == "A").sum()), len(E)]; O["win rate"] = round(float(E.w.mean()), 3); O["PRIMARY double weight on losses against single"] = comp(E, "p1", "p2"); O["single against the plain win rate"] = comp(E, "p0", "p1"); O["double against the plain win rate"] = comp(E, "p0", "p2"); O["ranking .5 is chance"] = [auc(E.w, E.p1), auc(E.w, E.p2)]; O["halves swapped"] = comp(walk(T, "B", "A"), "p1", "p2")
        E["take"] = E.p2 >= E["cut"]; q = E.groupby("take").ret.agg(["mean", "count", "std"]); O["average result a trade, % (upper half taken, lower half skipped)"] = {str(k): [round(100 * v["mean"], 2), int(v["count"])] for k, v in q.iterrows()}
        B = [c for c in r if half(c) == "B"]; tk = pd.DataFrame(np.nan, r.index, B)
        for c, t, o, k in zip(E.c, E.t, E.out, E["take"]): tk.loc[t:o - D, c] = 1. if k else 0.
        a = "2020-01-01"; full_ = on[B].astype(float).where(m[B].notna())[a:]; P0, _ = book(full_, r[B][a:], .0015, hold=lambda w: w); P, _ = book((full_ * tk[a:].fillna(1.)), r[B][a:], .0015, hold=lambda w: w); O["money, filtered against all buys, set B"] = eqgain(P0[1], P[1]); O["doubled"] = eqgain(P0[2], P[2])["gain"]; O["mint"] = mint(P[0], P[1], P[2]); series("MISTAKES", P[1])
    save("panel_" + which, O)
