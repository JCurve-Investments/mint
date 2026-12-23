"""N1, N2 and the shown news tables. usage: newstest.py"""
from nv import *
from common import _sums
from news import releases
W0, W1 = pd.Timestamp("2019-11-10"), pd.Timestamp("2023-12-31"); C = hours("BTC").c["2018-01-01":"2024-01-20"]; lc = np.log(C); R1 = lc.diff(); H1 = pd.Timedelta(hours=1)
def outcome(ix, h, q0=1):
    """Squared moves, squared falls, lowest point and end point of the h days starting q0 hours after each midnight."""
    a = lc.values; r = R1.values; p = lc.index.get_indexer(ix + q0 * H1); n = 24 * h; J = p[:, None] + np.arange(1, n + 1); x = r[J]; path = a[J] - a[p][:, None]; return pd.DataFrame(dict(rv=(x ** 2).sum(1), down=(np.minimum(x, 0) ** 2).sum(1), low=path.min(1), end=path[:, -1]), ix)
def base(ix):
    k = (R1.index - H1).normalize() + D; v = (R1 ** 2).groupby(k).sum(); dn = (np.minimum(R1, 0) ** 2).groupby(k).sum() + 1e-7; q = lc[lc.index.hour == 0]; s = np.sqrt(v.rolling(22).mean()); X = pd.DataFrame({f"v{n}": np.log(v.rolling(n).mean()) for n in (1, 5, 22)} | {f"d{n}": np.log(dn.rolling(n).mean()) for n in (1, 5, 22)}); X["r7"], X["r30"] = (q - q.shift(7)) / s / 7 ** .5, (q - q.shift(30)) / s / 30 ** .5
    for i in range(6): X[f"w{i}"] = (X.index.dayofweek == i).astype(float)
    rl = releases(); 
    for k_ in ("cpi", "nfp", "fomc"): t = rl[rl.kind == k_].t.values; X[k_] = [((t > a) & (t <= a + 5 * np.timedelta64(1, "D"))).sum() for a in X.index.values]
    X["iv"] = np.log(ivs("BTC").reindex(X.index).ffill(limit=5)); return X.reindex(ix)
GR = {"price": ["r7", "r30"], "volatility": ["v1", "v5", "v22", "d1", "d5", "d22"], "calendar": [f"w{i}" for i in range(6)] + ["cpi", "nfp", "fomc"]}
def measures(ix):
    d = pd.read_parquet(f"{OUTN}/days.parquet").asfreq("D").fillna(0); z = lambda s: ((s - s.shift(1).rolling(60, min_periods=25).mean()) / (s.shift(1).rolling(60, min_periods=25).std() + .05 * s.shift(1).rolling(60, min_periods=25).mean().abs() + 1e-3)).clip(-4, 4); f = d.fresh.clip(lower=1); N_ = pd.DataFrame(dict(count=z(np.log1p(d.n)), fresh=z(d.fresh / d.n.clip(lower=1)), bad=z((d.bad + .5) / (f + 5)), contradiction=z(d.contradiction)))
    for k in ("failure", "regulation", "etf", "macro"): N_[k] = z(np.log1p(d[k]))
    N_["commentary"] = z((d.commentary + 1) / (f + 4)); return N_.reindex(ix), d.reindex(ix)
ix = pd.date_range(W0 + 30 * D, W1); X = base(ix); M, days = measures(ix); assert M.notna().all().all(), M.isna().sum()
def ql(y, f): q = np.log(y) - f; return np.exp(q) - q - 1
def walk(y, X, M, pen=300., h=5, first="2021-01-01"):
    """Past-only quarterly refits. Base loss and loss with news."""
    ly = np.log(y + 1e-8).values; Xv, Mv = X.fillna(X.median()).values, M.values; o = []
    for q in pd.date_range(first, "2023-10-01", freq="QS"):
        tr = ix < q - (h + 1) * D; te = (ix >= q) & (ix < q + pd.DateOffset(months=3)); A = np.c_[np.ones(tr.sum()), Xv[tr]]; b = np.linalg.lstsq(A, ly[tr], rcond=None)[0]; e = ly[tr] - A @ b; m, s = Mv[tr].mean(0), Mv[tr].std(0) + 1e-9; Zt, Ze = (Mv[tr] - m) / s, (Mv[te] - m) / s; g = np.linalg.solve(Zt.T @ Zt + pen * np.eye(Zt.shape[1]), Zt.T @ e); f0 = np.c_[np.ones(te.sum()), Xv[te]] @ b; f1 = f0 + Ze @ g; c0, c1 = np.log(np.exp(e).mean()), np.log(np.exp(e - Zt @ g).mean()); yy = np.exp(ly[te]); o.append(pd.DataFrame(dict(a=ql(yy, f0 + c0), b=ql(yy, f1 + c1)), ix[te]))
    return pd.concat(o)
def g_(o, L=60): x = o.a - o.b; t = mean_test(x.values, 1, L); lb = o.a.mean(); return dict(gain_pct=t["mean"] / lb, se_pct=t["se"] / lb, p=t["p"], days=len(x), base_loss=lb)
def n1():
    Y = {h: outcome(ix, h) for h in (1, 3, 5)}; o = walk(Y[5].down, X, M); O = dict(N1=g_(o)); sh = lambda *a, **k: {n: v for n, v in g_(walk(*a, **k)).items() if n != "p"}
    O["without_year"] = {y: 100 * float((o.a - o.b)[o.index.year != y].mean() / o.a.mean()) for y in (2021, 2022, 2023)}; O["shown"] = {"falls 1 day": sh(Y[1].down, X, M, h=1), "falls 3 days": sh(Y[3].down, X, M, h=3), "all movement 5 days": sh(Y[5].rv, X, M), "all movement 1 day": sh(Y[1].rv, X, M, h=1), "penalty 30": sh(Y[5].down, X, M, 30.), "penalty 3000": sh(Y[5].down, X, M, 3000.), "one day late": sh(Y[5].down, X, M.shift(1).bfill())} | {f"against {k} alone": sh(Y[5].down, X[c], M) for k, c in GR.items()} | {f"only {c}": sh(Y[5].down, X, M[[c]], 30.) for c in M}
    g = np.random.default_rng(4); b = walk(Y[5].down, X, M); pl = {}                      # planted: a tenth measure with a true link to what the base misses
    ly = np.log(Y[5].down + 1e-8); A = np.c_[np.ones(len(ix)), X.fillna(X.median())]; e = ly - A @ np.linalg.lstsq(A, ly, rcond=None)[0]; e = (e / e.std()).values
    for t in (.1, .2, .3):
        P_ = []
        for _ in range(20): n = pd.Series(g.normal(size=len(ix))).rolling(3, min_periods=1).mean().values; M2 = M.assign(planted=t * e + (1 - t * t) ** .5 * n / n.std()); q = g_(walk(Y[5].down, X, M2)); P_.append((q["gain_pct"], q["p"] < .05))
        pl[t] = dict(gain_pct=float(np.mean([a for a, _ in P_])), found=float(np.mean([a for _, a in P_])))
    O["planted_link_found"] = pl; save(HERE, "n1", O)
def resid(y, X): A = np.c_[np.ones(len(X)), X]; return y - A @ np.linalg.lstsq(A, y, rcond=None)[0]
def corr_test(a, b, L=60, B=10000, seed=1):
    a, b = (a - a.mean()) / a.std(), (b - b.mean()) / b.std(); s = _sums([a, b, a * a, b * b, a * b], L, B, seed); r = (s[4] - s[0] * s[1]) / np.sqrt((s[2] - s[0] ** 2) * (s[3] - s[1] ** 2)); v = float((a * b).mean()); return dict(link=v, se=float(r.std()), p=float((r - r.mean() >= v).mean()), range90=[v - 1.645 * float(r.std()), v + 1.645 * float(r.std())])
def n2():
    op = books().btc.reindex(ix).fillna(0).astype(float).values > .02; Y = outcome(ix, 5); XX = X.fillna(X.median()); fc = np.exp(X.v22 / 2) * 5 ** .5; I = M[["count", "bad", "failure", "regulation", "contradiction"]].mean(axis=1).values; O = {}
    def one(ind, c, m=op): big = (Y.low < -c * fc).values.astype(float); x = XX.values[m]; return corr_test(resid(ind[m], x), resid(big[m], x)), big
    r, big = one(I, 1.5); O["N2"] = dict(r, open_days=int(op.sum()), big_losses=int(big[op].sum()), separate_big_losses=int(((np.diff(np.r_[0, (big * op)]) > 0)).sum())); hi = I >= np.quantile(I[op], .8); O["rate_top_fifth_and_rest_pct"] = [100 * float(big[op & hi].mean()), 100 * float(big[op & ~hi].mean())]; O["average_5day_result_top_fifth_and_rest_pct"] = [100 * float(Y.end[op & hi].mean()), 100 * float(Y.end[op & ~hi].mean())]
    nop = lambda q: {k: v for k, v in q.items() if k != "p"}; O["shown"] = {"mark 1.0": nop(one(I, 1.)[0]), "mark 2.0": nop(one(I, 2.)[0]), "all days": nop(one(I, 1.5, np.ones(len(ix), bool))[0]), "one day late": nop(one(np.r_[I[0], I[:-1]], 1.5)[0])} | {c: nop(one(M[c].values, 1.5)[0]) for c in M}; O["by_year"] = {int(y): one(I, 1.5, op & (ix.year == y))[0]["link"] for y in (2020, 2021, 2023)}; save(HERE, "n2", O)
def abstain():
    P = books(); h = P.book0.reindex(ix).fillna(0).astype(float).values; r = np.expm1(lc.reindex(ix + 25 * H1).values - lc.reindex(ix + H1).values); con = ((days.good >= 2) & (days.bad >= 2) & (days.contradiction >= .6)).values; sh = (days.commentary + 1) / (days.fresh + 4); com = ((days.confirmed == 0) & (sh > sh.shift(1).rolling(180, min_periods=30).quantile(.8))).values; O = {}
    net = lambda w, c=.001: w * r - c * np.abs(np.diff(w, prepend=0)); b = net(h); rng = np.random.default_rng(2)
    for n, f in (("contradictory", con), ("commentary only", com), ("either", con | com)):
        for m, lab in ((0., "out"), (.5, "half")):
            w = h * np.where(f, m, 1.); tw = h * (w.sum() / h.sum()); y, t = net(w), net(tw); g = gain(t, y); rnd = []
            for _ in range(200): k = rng.integers(20, len(f) - 20); rnd.append(gain(t, net(h * np.where(np.roll(f, k), m, 1.)), B=2)["gain"])
            on = h > 0; O[f"{n}, {lab}"] = dict(days_flagged=int((f & on).sum()), of_open_days=int(on.sum()), gain=g["gain"], se=g["se"], range90=g["range90"], gain_cost_doubled=gain(net(tw, .002), net(w, .002), B=2)["gain"], beats_random_placements_pct=100 * float(np.mean(np.array(rnd) < g["gain"])), next_day_flagged_and_other_pct=[100 * float((h * r)[f & on].mean()), 100 * float((h * r)[~f & on].mean())], size_of_move_flagged_and_other_pct=[100 * float(np.abs(r[f & on]).mean()), 100 * float(np.abs(r[~f & on]).mean())], power_for_1_3_5_10=[power(q, g["se"]) for q in (1, 3, 5, 10)], chance_of_flag_by_year={int(q): float(f[ix.year == q].mean()) for q in (2020, 2021, 2022, 2023)})
    save(HERE, "abstain", O)
def families():
    s = pd.read_parquet(f"{OUTN}/stories.parquet"); s = s[(s.rel > 0) & s.t2.notna() & (s.t2 >= ix[0]) & (s.t2 < W1 - 6 * D)]; m = pd.read_parquet(f"{RAW}/t3/btc1m.parquet"); tc = [c for c in m if c.lower() in ("t", "time")][0] if any(c.lower() in ("t", "time") for c in m) else None; mt = m[tc] if tc else m.index.to_series(); mt = np.asarray(mt).astype("int64") if np.issubdtype(np.asarray(mt).dtype, np.number) else pd.DatetimeIndex(mt).as_unit("s").asi8 // 60
    if mt.max() > 1e11: mt = mt // 60000
    elif mt.max() > 1e9: mt = mt // 60
    lo = int(mt.min()); px = np.full(int(mt.max()) - lo + 1, np.nan); px[mt - lo] = np.log(m.c.values if "c" in m else m.close.values); px = pd.Series(px).ffill().values; O = {}; rng = np.random.default_rng(3); XX = X.fillna(X.median()); Y1, Y5 = outcome(ix, 1), outcome(ix, 5); fit = lambda y: np.c_[np.ones(len(ix)), XX] @ np.linalg.lstsq(np.c_[np.ones(len(ix)), XX], np.log(y + 1e-8), rcond=None)[0]; e1, e5 = np.log(Y1.rv + 1e-8) - fit(Y1.rv), np.log(Y5.down + 1e-8) - fit(Y5.down)
    def around(T):
        """Average squared-root-free size of the move: |price change| from 60 min before to first outlet, first to second outlet, second outlet to 24 h later."""
        a = (pd.DatetimeIndex(T.t).as_unit("s").asi8 // 60 - lo).astype(int); b = np.maximum((pd.DatetimeIndex(T.t2).as_unit("s").asi8 // 60 - lo).astype(int), a); q = lambda i: px[i]; return np.abs(q(a) - q(a - 60)), np.abs(q(a + 60) - q(a)), np.abs(q(b) - q(a - 60)), np.abs(q(a + 1440) - q(a - 60)), np.sign(q(b) - q(a - 60)) * (q(a + 1440) - q(b)), (b - a) / 60
    for f in ["failure", "etf", "regulation", "macro", "adoption", "commentary", "other", "big failure"]:
        e = s[s.fam == ("failure" if f == "big failure" else f)]; e = e[e.sources >= 4] if f == "big failure" else e; e = e.sort_values("t2"); keep = []; last = pd.Timestamp("2000-01-01")
        for i, t in zip(e.index, e.t2):
            if t - last >= 5 * D: keep.append(i); last = t
        k = e.loc[keep]; d = k.t2.dt.floor("D") + D; d = d[d.isin(ix)]; n = len(d); a, b1, w2, tot, cont, lag = around(k); rnd = k.assign(t=k.t + pd.to_timedelta(rng.integers(8, 25, len(k)) * np.where(rng.random(len(k)) < .5, 7, -7), unit="D")); rnd["t2"] = rnd.t + (k.t2 - k.t); a0, b0, *_ = around(rnd); q = lambda x: (float(x.mean()), float(x.std() / max(n, 2) ** .5))
        O[f] = dict(stories=len(e), separate_events=n, move_1day_against_base_pct=100 * (np.exp(q(e1[d])[0]) - 1), z1=q(e1[d])[0] / q(e1[d])[1], falls_5day_against_base_pct=100 * (np.exp(q(e5[d])[0]) - 1), z5=q(e5[d])[0] / q(e5[d])[1], smallest_visible_falls_pct=100 * (np.exp(2.49 * e5.std() / n ** .5) - 1), next_5day_return_pct=100 * float(Y5.end[d].mean()), se_return=100 * float(Y5.end[d].std() / n ** .5), hour_before_pct=100 * np.nanmean(a), hour_after_first_pct=100 * np.nanmean(b1), usual_hour_pct=100 * np.nanmean((a0 + b0) / 2), hours_to_second_outlet=float(np.median(lag)), done_at_second_outlet_pct=100 * float(np.nanmean(w2) / np.nanmean(tot)), continuation_after_second_outlet_pct=100 * float(np.nanmean(cont)), se_continuation=100 * float(np.nanstd(cont) / n ** .5))
        O[f]["power_1pct_return"] = power(1., O[f]["se_return"])
    save(HERE, "families", O); print(pd.DataFrame(O).T.round(2).to_string())
if __name__ == "__main__": n1(); n2(); abstain(); families()
