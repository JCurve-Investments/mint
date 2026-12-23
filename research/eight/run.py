"""EIGHT-1 tests. usage: run.py <part>; parts below run independently."""
import sys, warnings; warnings.filterwarnings("ignore")
from lib import *


def sigs(a, since):
    import filter1 as F1
    S = F1.load(f"{RAW}/spot"); q = [dict(s, S=S) for r, tf in F1.RULES[a] for s in F1.signals(a, r, tf, S) if s["t0"] >= pd.Timestamp(since).timestamp()]; t = pd.to_datetime([s["t0"] for s in q], unit="s"); return q, t, np.array([s["res"] for s in q]), t.strftime("%Y%m").values


def signal_test(name, score, clues, a, since):
    q, t, y, m = sigs(a, since); g = lambda s: s.reindex(t, method="ffill", tolerance=pd.Timedelta(hours=8)).values; x = g(score); k = np.isfinite(x); r = rank_stats(x[k], y[k], m[k], t[k]); r["signals_total"] = len(y); C = {}
    for c in clues:                                                    # reported only
        z = g(clues[c]); j = np.isfinite(z)
        if j.sum() >= 60: w = rank_stats(z[j], y[j], m[j], t[j]); C[c] = [w["n"], w["rho"], w["p"]]
    r["single_clues_n_rho_p"] = C; save(name, r)


def poker():
    A, Ac, _, _ = scores(); print("coverage", Ac["2019-06":].notna().mean().round(2).to_dict()); signal_test("P1", A, Ac, "btc", "2019-06-01")
    p = px6(); r, _, _ = money(p, overlay(A), "2019-06-01"); save("P2", r)
    x = overlay(Ac["skew level"]); save("P2_skew_only_report", money(p, x, "2019-06-01")[0])
def byakugan():
    _, _, B, Bc = scores(); print("coverage", Bc["2018-06":].notna().mean().round(2).to_dict()); signal_test("B1", B, Bc, "btc", "2018-06-01"); save("B2", money(px6(), overlay(B), "2018-06-01")[0])
def poker_gold():
    r = lambda n: pd.read_csv(f"{RAW}/y_{n}.csv", index_col=0, parse_dates=True).adj
    s, m, g, d = np.log(r("SIF")), np.log(r("GDX")), np.log(r("GLD")), np.log(r("DXY.NYB")); av = pd.Timedelta(hours=22)
    C = {"silver": s - s.shift(20), "miners vs gold": (m - g.reindex(m.index)) - (m - g.reindex(m.index)).shift(20), "gold beyond the dollar": (g + d.reindex(g.index).ffill()) - (g + d.reindex(g.index).ffill()).shift(20)}
    C = {k: z90(v.dropna().set_axis(v.dropna().index + av)) for k, v in C.items()}; grid = pd.date_range("2005-06-01", END, freq="h"); X = pd.DataFrame({k: v.reindex(grid, method="ffill", tolerance=5 * D) for k, v in C.items()}); signal_test("P3", X.mean(axis=1).where(X.notna().sum(axis=1) >= 2), X, "gold", "2006-06-01")


def forced():
    c = kl("spot").c["2022-02":]; l = np.log(c); r = l.diff(); sd = r.rolling(24 * 30).std() * 24 ** .5; m = (l - l.shift(24)) / sd.shift(24); fw = (l.shift(-24) - l) / sd.shift(24); q = liqs(); L24 = np.log(q.rolling("24h").sum() + 1); x = (L24 - L24.shift(24).rolling("30D").mean()).reindex(l.index)
    ev, last = [], pd.Timestamp("2022-04-23")
    for t in l.index[(m.abs() > 2.5) & x.notna() & fw.notna()]:
        if t >= last: ev.append(t); last = t + D
    s = np.sign(m[ev]).values; y = np.clip(s * fw[ev].values, -5, 5); xx = x[ev].values; X = np.c_[np.ones(len(y)), (xx - xx.mean()) / xx.std(), m[ev].abs()]; w = pd.DatetimeIndex(ev).to_period("W").astype(str)
    def ols(i): return np.linalg.lstsq(X[i], y[i], rcond=None)[0][1]
    b = ols(slice(None)); W = {k: np.flatnonzero(w == k) for k in set(w)}; K = sorted(W); g = np.random.default_rng(94); bs = np.array([ols(np.concatenate([W[K[j]] for j in g.integers(0, len(K), len(K))])) for _ in range(5000)]); h = len(y) // 2; hi = xx > np.median(xx)
    save("B3", dict(n=len(y), weeks=len(K), slope=b, se=bs.std(), p=float((bs - bs.mean() <= b).mean()), smallest_visible=2.49 * bs.std(), halves=[ols(slice(0, h)), ols(slice(h, None))], next_move_high_liq=y[hi].mean(), next_move_low_liq=y[~hi].mean()))


def daily_btc():
    c = kl("spot").c; r2 = np.log(c).diff() ** 2; rv = r2.groupby((r2.index - pd.Timedelta(seconds=1)).normalize() + D).sum(); px = c[c.index.hour == 0]; d = pd.DataFrame(dict(px=px, rv=rv)).dropna(); d["l"] = np.log(d.px); lr = lambda k: np.log(d.rv.rolling(k).mean()); d["h1"], d["h5"], d["h22"] = lr(1), lr(5), lr(22); return d
def wf_ols(X, y, start, h, ql):
    """Expanding OLS on log targets, refit every 30 days; y[i] is known at i+h."""
    n = len(y); f = np.full(n, np.nan); X = np.c_[np.ones(n), X]
    for i in range(start, n):
        if (i - start) % 30 == 0: tr = np.arange(0, i - h + 1); tr = tr[np.isfinite(X[tr]).all(1) & np.isfinite(y[tr])]; b = np.linalg.lstsq(X[tr], np.log(y[tr]), rcond=None)[0]; k = np.mean(y[tr] / np.exp(X[tr] @ b))
        f[i] = k * np.exp(X[i] @ b)
    return f
QL = lambda y, f: y / f - np.log(y / f) - 1
def depth():
    d = daily_btc(); b = pd.read_csv(f"{RAW}/um_bookDepth.csv", index_col=0, parse_dates=True); q = np.log((b["n-1"] + b.n1) / d.px.reindex(b.index)); d["dep"] = q - q.shift(1).rolling(30, min_periods=15).mean(); d["y"] = d.rv.shift(-1); d = d["2023-01-20":"2025-06-29"]; d = d[d.dep.notna()]
    B = wf_ols(d[["h1", "h5", "h22"]].values, d.y.values, 200, 1, 0); N = wf_ols(d[["h1", "h5", "h22", "dep"]].values, d.y.values, 200, 1, 0); k = np.isfinite(B); r = loss_stats(QL(d.y.values[k], B[k]), QL(d.y.values[k], N[k])); r["corr_depth_next_logrv"] = d.dep.corr(np.log(d.y)); save("B4", r)


def haki(final=False):
    from sklearn.linear_model import LogisticRegression
    d = daily_btc(); s = skew().reindex(d.index); i1 = iv1d().reindex(d.index); rr = s.rr.ffill(limit=3); atm = s.atm.ffill(limit=3); rv20 = np.sqrt(d.rv.rolling(20).mean() * 365); d["k1"], d["k2"], d["k3"], d["k4"] = rr, rr - rr.shift(5), np.log(atm / rv20), np.log(i1.ffill(limit=3) / atm); K = ["k1", "k2", "k3", "k4"]
    sd = np.sqrt(d.rv.rolling(20).mean()); d["mom"] = (d.l - d.l.shift(30)) / (sd * 30 ** .5); d["r5"] = (d.l - d.l.shift(5)) / (sd * 5 ** .5); d["vr"] = .5 * (d.h5 - np.log(d.rv.rolling(60).mean())); d["on"] = d.l > d.l.shift(30)
    d["up5"] = (d.l.shift(-5) > d.l).astype(float).where(d.l.shift(-5).notna()); d["rv5"] = d.rv.rolling(5).mean().shift(-5); d["up10"] = (d.l.shift(-10) > d.l).astype(float).where(d.l.shift(-10).notna()); mn = pd.concat([d.l.shift(-j) for j in range(1, 6)], axis=1).min(axis=1, skipna=False); mx = pd.concat([d.l.shift(-j) for j in range(1, 6)], axis=1).max(axis=1, skipna=False); d["crash"] = ((mn - d.l) < -1.5 * sd * 5 ** .5).astype(float).where(mn.notna())
    d = d["2019-06-01":]; d = d[d[K].notna().all(axis=1)]; print("days with options", len(d), "first", d.index[0])
    def logit(base, y, h, name, mask=None):
        q = d[d[y].notna()] if mask is None else d[d[y].notna() & d[mask]]; Y = q[y].values; T = q.index; L = {}; cal = (T - d.index[0]).days.values; pr = {}
        for nm, X in (("base", base), ("new", base + K)):
            P = np.full(len(q), np.nan); M = q[X].values.astype(float); last = -99
            for i in range(len(q)):
                if cal[i] < 500: continue
                if cal[i] - last >= 30: last = cal[i]; tr = cal <= cal[i] - h; mu, sg = M[tr].mean(0), M[tr].std(0) + 1e-9; m = LogisticRegression(C=1.).fit(np.clip((M[tr] - mu) / sg, -4, 4), Y[tr])
                P[i] = m.predict_proba(np.clip((M[i:i + 1] - mu) / sg, -4, 4))[0, 1]
            pr[nm] = P
        if final: return pd.Series(pr["new"], T), pd.Series(pr["base"], T), q
        k = np.isfinite(pr["base"]); Yk = Y[k]; ll = lambda P: -(Yk * np.log(P) + (1 - Yk) * np.log(1 - P)); r = loss_stats(ll(pr["base"][k]), ll(pr["new"][k])); auc = lambda P: float(st.mannwhitneyu(P[Yk == 1], P[Yk == 0]).statistic / (Yk.sum() * (1 - Yk).sum())); r |= dict(event_rate=Yk.mean(), auc=[auc(pr["base"][k]), auc(pr["new"][k])]); save(name, r)
    if final: d["jump"] = ((mx.reindex(d.index) - d.l) > 1.5 * sd.reindex(d.index) * 5 ** .5).astype(float).where(mx.reindex(d.index).notna()); q = d[d.rv5.notna()]; f = lambda k, w=0: pd.Series(wf_ols(q[["h1", "h5", "h22"] + k].values, q.rv5.values, 500, 5, 0), q.index); return d, K, logit, f, q
    logit(["mom", "r5"], "up5", 5, "H1"); logit(["mom", "vr"], "up10", 10, "H3", "on"); logit(["mom", "vr"], "crash", 5, "H4")
    q = d[d.rv5.notna()]; B = wf_ols(q[["h1", "h5", "h22"]].values, q.rv5.values, 500, 5, 0); N = wf_ols(q[["h1", "h5", "h22"] + K].values, q.rv5.values, 500, 5, 0); k = np.isfinite(B); save("H2", loss_stats(QL(q.rv5.values[k], B[k]), QL(q.rv5.values[k], N[k])))


def haki_money():
    d, K, logit, f, q = haki(True); pn, pb, qq = logit(["mom", "vr"], "crash", 5, "x"); jn, jb, _ = logit(["mom", "vr"], "jump", 5, "x"); vf = f(K); p = px6()
    auc = lambda P, Y: (lambda k: float(st.mannwhitneyu(P[k & (Y == 1)], P[k & (Y == 0)]).statistic / ((k & (Y == 1)).sum() * (k & (Y == 0)).sum())))(P.notna()); Yc, Yj = d.crash.reindex(pn.index), d.jump.reindex(jn.index); k = jb.notna(); ll = lambda P, Y: -(Y * np.log(P) + (1 - Y) * np.log(1 - P))
    o = dict(fall_auc_base_new=[auc(pb, Yc), auc(pn, Yc)], rise_auc_base_new=[auc(jb, Yj), auc(jn, Yj)], fall_model_ranking_rises=auc(pn, Yj.reindex(pn.index).fillna(0)), rise_logloss=loss_stats(ll(jb[k], Yj[k]), ll(jn[k], Yj[k])))
    c = kl("spot").c; r2 = np.log(c).diff() ** 2; e6 = np.log(r2.rolling(6).sum()).reindex(q.index); q2 = q.assign(e6=e6); B = pd.Series(wf_ols(q2[["h1", "h5", "h22", "e6"]].values, q.rv5.values, 500, 5, 0), q.index); N = pd.Series(wf_ols(q2[["h1", "h5", "h22", "e6"] + K].values, q.rv5.values, 500, 5, 0), q.index); k = B.notna(); o["size_gain_over_stronger_base"] = loss_stats(QL(q.rv5[k].values, B[k].values), QL(q.rv5[k].values, N[k].values))
    for a in K: o["size_gain_" + {"k1": "skew", "k2": "skew change", "k3": "implied over realised", "k4": "1-day over 25-day"}[a] + "_alone"] = loss_stats(QL(q.rv5[k].values, f([])[k].values), QL(q.rv5[k].values, f([a])[k].values))["gain"]
    w = np.exp(-np.log(2) / 20); ew = q.rv.ewm(halflife=20, adjust=False).mean(); o["size_gain_model_over_20day_average"] = loss_stats(QL(q.rv5[k].values, ew[k].values), QL(q.rv5[k].values, vf[k].values)); save("haki_checks", o)
    start = vf.first_valid_index(); T = .40
    def size(h, Q):
        on = on_signal(Q).astype(float); r = pd.Series(np.r_[np.nan, Q.values[1:] / Q.values[:-1] - 1], Q.index); e = np.sqrt((r ** 2).ewm(halflife=20, adjust=False).mean() * 365); n = np.sqrt(vf.reindex(Q.index.normalize()).values * 365); o_ = np.clip(T / e.values, 0, 1); m = np.where(np.isfinite(n), np.clip(T / n, 0, 1) / o_, 1.); return on * np.nan_to_num(m, nan=1.)
    th = pn.expanding(100).quantile(.8).shift(1); hi = (pn > th).where(pn.notna())
    def crash(h, Q): return on_signal(Q) * np.where(hi.reindex(Q.index.normalize()).fillna(False).values.astype(bool), .5, 1.)
    global books; bk = books
    def money2(fn, change):
        z = lambda s: s[start:END - D]; old = V.leg
        def b(sig, cm):
            if sig is None or change: return z(bk(p, sig, cm))
            O = {}
            for h in HOURS:
                Q = p[p.index.hour == h]; g = np.asarray(sig(h, Q), float); V.signal = lambda rule, a, px, g=g: g[None]; V.leg = lambda *a, **k: old(*a, cost_mult=cm, **k)
                try: O[h] = day(P1.book(p, h)[0])
                finally: V.leg, V.signal = old, BASE
            return z(pd.DataFrame(O).mean(axis=1))
        a, n = b(None, 1.), b(fn, 1.); return gain_stats(a, n, a.index, (b(None, 2.), b(fn, 2.)))
    save("C1", money2(size, False)); r = money2(crash, True); r["days_at_half_pct"] = 100 * float(hi.dropna().astype(float).mean()); save("C2", r)
def souls():
    p = px6(); Q = {}; idx = p.index; pv = p.values
    def wait(steps, cost=1.):
        O = {}; ent = []
        for h in HOURS:
            net, H, C = P1.book(p, h); q = p[p.index.hour == h]; ref = q.reindex(idx).ffill().shift(1).values; hold = pd.Series(H, q.index).reindex(idx).ffill().fillna(0).values.copy(); co = C.values.copy() * cost; on = H > 1e-9; e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
            for a, b in zip(e[::2], e[1::2]):
                i = idx.get_loc(q.index[a]); j = idx.get_loc(q.index[b]) if b < len(q) else len(idx) - 1; k = i + steps
                while steps and k < j and not (pv[k] >= pv[i] and pv[k] > pv[k - 120]): k += 1
                k = min(k, j)
                if k > i:
                    paid = co[i:k].sum(); hold[i:k] = 0; co[i:k] = 0
                    if k < j: co[k] += abs(hold[k]) * (co[i:k].sum() or 0) + paid
                    else: co[j] = 0
                ent.append((k - i, k >= j, np.log(pv[j] / pv[i])))
            hs = np.r_[0, hold[:-1]]; O[h] = day(pd.Series(np.nan_to_num(hs * np.r_[0, np.diff(pv)] / ref) - co - hs * .03 / 1460, idx))
        return pd.DataFrame(O).mean(axis=1)["2015-10-01":END - D], pd.DataFrame(ent, columns=["steps", "skipped", "move"])
    b, _ = wait(0); print("check against version 1", float((b - books(p)["2015-10-01":END - D]).abs().max())); b2, _ = wait(0, 2.)
    for h in (12, 6, 24, 48):
        y, e = wait(h // 6); y2, _ = wait(h // 6, 2.); r = gain_stats(b, y, b.index, (b2, y2)); s = e[e.skipped]; r |= dict(trades=len(e), skipped=len(s), skipped_losers=int((s.move <= 0).sum()), skipped_big_winners=int((s.move > .15).sum())); save("D1" if h == 12 else f"D1_{h}h_report", r)
def souls_gold():
    import filter1 as F1
    q, t, y, m = sigs("gold", "2000-01-01"); d = []; sk = 0; imm = []
    for s in q:
        T, pr, _, _ = s["S"]["gold"][s["tf"]]; l = np.log(pr); o = s.setdefault("on", F1.on(s["rule"], pr)); i, j = np.searchsorted(T, s["t0"]), np.searchsorted(T, s["t1"]); u = np.diff(l)[i - 60:i].std() * 30 ** .5; c = .0064 / u; k = i + 1
        while k < j and not l[k] >= l[i]: k += 1
        a = np.clip((l[j] - l[i]) / u, -10, 10) - c; b = 0. if k >= j else np.clip((l[j] - l[k]) / u, -10, 10) - c; sk += k >= j; d.append(b - a); imm.append(a)
    d = np.array(d); se = F1.cl_se((d - d.mean()) / len(d), m); o = np.argsort(t); h = len(d) // 2; save("D2", dict(n=len(d), immediate_avg=np.mean(imm), gain=d.mean(), se=se, p=float(norm.sf(d.mean() / se)), smallest_visible=2.49 * se, halves=[d[o[:h]].mean(), d[o[h:]].mean()], skipped=int(sk)))


def souls_gold_check():
    """After D2: is it the entry or only unpaid costs? Before costs, by chart, and on MINT's own gold rule in money."""
    import filter1 as F1
    q, t, y, m = sigs("gold", "2000-01-01"); R = []
    for s in q:
        T, pr, _, _ = s["S"]["gold"][s["tf"]]; l = np.log(pr); i, j = np.searchsorted(T, s["t0"]), np.searchsorted(T, s["t1"]); u = np.diff(l)[i - 60:i].std() * 30 ** .5; k = i + 1
        while k < j and not l[k] >= l[i]: k += 1
        R.append((s["rule"] + s["tf"], np.clip((l[j] - l[i]) / u, -10, 10), 0. if k >= j else np.clip((l[j] - l[k]) / u, -10, 10), .0064 / u, k >= j))
    R = pd.DataFrame(R, columns=["rule", "now", "wait", "cost", "skip"]); d = (R.wait - R.now).values; se = F1.cl_se((d - d.mean()) / len(d), m); o = dict(before_costs_gain=d.mean(), se=se, avg_cost=R.cost.mean(), net_now=(R.now - R.cost).mean(), net_wait=(R.wait - R.cost * ~R.skip).mean()); o["by_rule_before_costs"] = {k: [len(v), (v.wait - v.now).mean(), (v.now - v.cost).mean(), (v.wait - v.cost * ~v.skip).mean()] for k, v in R.groupby("rule")}
    g, days, q = gold_long(); on = pd.Series(BASE("A0", "gold", q.values[None])[0] > 0, q.index); e = np.zeros(len(q)); st_ = 0
    for i in range(len(q)):
        if not on.iloc[i]: st_ = 0
        elif st_ == 0: st_, p0 = 1, q.iloc[i]
        elif st_ == 1 and q.iloc[i] >= p0: st_ = 2
        e[i] = st_ == 2
    f = pd.Series(e, q.index).reindex(days).ffill().values; a, b, a2, b2 = (g(x, c)["2002-01-01":] for c in (1, 2) for x in (None, f)); o["mint_own_gold_rule"] = gain_stats(a, b, a.index, (a2, b2)); save("D2_check", o)
def liq_check():
    k = liqs(); k = k.groupby((k.index - pd.Timedelta(seconds=1)).normalize() + D).sum(); b = pd.read_csv(f"{RAW}/cm_liquidationSnapshot.csv", index_col=0, parse_dates=True).sum(axis=1); j = pd.concat([k, b], axis=1).dropna(); save("liquidation_sources_agree", dict(days=len(j), rank_correlation=float(j.corr("spearman").iloc[0, 1])))


def plan_policy(px, lag, x, per, first, cap_cost=.001, gam=4., prior=None, cash=0.):
    """Planner on one price series (one row per decision). Returns the share of full size to hold."""
    l = np.log(px); r = np.r_[0, np.diff(l)]; s = pd.Series(r); v = np.sqrt((s ** 2).ewm(halflife=20, adjust=False).mean()).values; z = np.zeros(len(r)); z[1:] = np.clip(r[1:] / np.maximum(v[:-1], 1e-6), -5, 5); s60 = s.rolling(60).std().values
    mom = np.r_[np.full(30, np.nan), (l[30:] - l[:-30])] / (v * 30 ** .5); b = np.digitize(np.nan_to_num(mom), [-1, -.3, 0, .3, 1]) * 2 + (v > 1.0 * np.nan_to_num(s60, nan=9)).astype(int); A = np.array([0, 1 / 3, 2 / 3, 1.]); out = np.full(len(px), np.nan); yr = per.year; cur = None; a = 0; w0 = 120
    for i in range(len(px)):
        if per[i] < first: continue
        if yr[i] != cur:
            cur = yr[i]; k = np.arange(w0, i - 1 - lag); mu0 = z[k + 1 + lag].mean(); mu = np.zeros(12); T = np.zeros((12, 12)); fr = np.bincount(b[k], minlength=12) / len(k)
            for q in range(12): j = k[b[k] == q]; n = len(j); mu[q] = (z[j + 1 + lag].sum() + 250 * (mu0 if prior is None else prior)) / (n + 250); T[q] = (np.bincount(b[j + 1], minlength=12) + 5 * fr) / (n + 5)
            rew = A[None] * x * mu[:, None] - gam / 2 * (A[None] * x) ** 2 - cash * A[None]; W = np.zeros((12, 4))                       # value by state and position held
            for _ in range(600): U = rew + .98 * (T @ W); W = (U[:, None, :] - cap_cost * np.abs(A[None, :, None] - A[None, None, :])).max(2)
            U = rew + .98 * (T @ W)
        a = int(np.argmax(U[b[i]] - cap_cost * np.abs(A - A[a]))); out[i] = A[a]
    return out
def exits(q, m=None, stop=1., target=3., days=45):
    """Report only: stop at -1 and target at +3 normal 10-day moves, out after 45 days."""
    on = on_signal(q); p = q.values; r = pd.Series(np.log(p)).diff(); v = np.sqrt((r ** 2).ewm(halflife=20, adjust=False).mean()).values * 10 ** .5; o = np.zeros(len(p)); st_ = 0
    for i in range(len(p)):
        if not on[i]: st_ = 0
        elif st_ == 0: st_, i0 = 1, i
        if st_ == 1 and i > i0 and (np.log(p[i] / p[i0]) < -stop * v[i0] or np.log(p[i] / p[i0]) > target * v[i0] or i - i0 >= days): st_ = 2
        o[i] = st_ == 1
    return o
def shika():
    p = px6(); f0 = pd.Timestamp("2017-01-01"); K = {}
    def f(h, q): o = plan_policy(q.values, 0, .0209, q.index, f0); K[h] = np.nanmean(o); b = on_signal(q).astype(float); return np.where(np.isnan(o), b, o)
    r, _, _ = money(p, f, "2017-01-01"); r["average_share"] = np.mean(list(K.values())); r["base_share"] = float(np.mean([on_signal(p[p.index.hour == h])[600:].mean() for h in HOURS])); save("S1", r); save("S1_fixed_exits_report", money(p, lambda h, q: exits(q), "2017-01-01")[0])
    g, days, q = gold_long(); o = plan_policy(q.values, 1, .00756, q.index, pd.Timestamp("2005-01-01")); full = pd.Series(o, q.index).reindex(days).ffill().values
    a, b, a2, b2 = (g(x, c)["2005-01-01":] for c in (1, 2) for x in (None, full)); r = gain_stats(a, b, a.index, (a2, b2)); r["average_share"] = np.nanmean(full); save("S2", r)
def gold_long():
    """Version 1's gold rule on MINT's own futures series from 2000, calendar days."""
    import filter1 as F1, pit
    T, c, _, _ = F1.load(f"{RAW}/spot")["gold"]["1d"]; q = pd.Series(c, pd.to_datetime(T, unit="s") - D); q = q[~q.index.duplicated()]; days = pd.date_range(q.index[0], q.index[-1]); x = q.reindex(days); dec = x.notna().values[None]; x = x.ffill().values[None]
    L = [(r["t"][:10], float(r["close"])) for r in pit.series("y_irx") if r["close"] not in (None, "")]; ir = pd.Series(dict(L)); ir.index = pd.to_datetime(ir.index); ir = np.maximum(ir[~ir.index.duplicated()].sort_index().reindex(days, method="ffill").shift(1).fillna(0).values / 100 - .0025, 0) / 365
    def g(sig, cm):
        V.signal = lambda rule, a, y: BASE(rule, a, y) if sig is None else np.where(np.isnan(sig), BASE(rule, a, y)[0], sig)[None]
        try: n = V.leg("gold", x, dec, np.zeros_like(x), ir[None], "A0", cm, **Z.NEW)[1]
        finally: V.signal = BASE
        return pd.Series(F.realised("gold", n, dec)[0], days)
    return g, days, q


def pokemon():
    p = px6(); b = books(p); P, days = gold_world(); A = V.account(P, "A0", 1., Z.LOW, **Z.NEW); g = pd.Series(A["g"][0], days); c = pd.read_csv("/home/user/wt/ee9zkn/research/hybrid/carry/out/sleeve_btc.csv", index_col=0, parse_dates=True); X = pd.DataFrame(dict(btc=b, gold=g, carry=c.cx_net)).dropna()["2020-07-01":"2025-06-30"]
    q = p[p.index.hour == 0]; on = pd.Series(on_signal(q), q.index); vr = lambda r: np.sqrt((r ** 2).ewm(halflife=20, adjust=False).mean()) / r.rolling(60).std(); bv = vr(np.log(q).diff()); dg = P["dg"][0]; gp = pd.Series(100 * np.cumprod(1 + P["rg"][0]), days); gs = pd.Series(BASE("A0", "gold", gp.values[None])[0] > 0, days); gv = vr(np.log(gp[dg]).diff()).reindex(days).ffill(); f7 = c.f7_ann.shift(1); tb = pd.Series(P["ir"][0] * 365, days)
    w0 = np.array([.4, .4, .2]); m = lambda on_, v: 1.5 if on_ and v <= 1 else .5 if not on_ else 1.
    def run(kind, cost=.001):
        w = w0.copy(); o = []; sw = 0
        for i, d in enumerate(X.index):
            t = 0.
            if d.weekday() == 0 and kind != "frozen":
                y = d - D
                if kind == "types": n = w0 * [m(on[d], bv[d]), m(gs[y], gv[y]), 1.5 if f7[d] > tb[y] + .03 else .5 if f7[d] < tb[y] else 1.]
                else: h = X.iloc[max(0, i - 180):i]; n = w0 * (np.clip(1 + .5 * h.mean() / h.std() * ann, .5, 1.5).values if len(h) >= 90 else 1)
                n = n / n.sum(); t = np.abs(n - w).sum(); w = n; sw += t
            o.append(w @ X.loc[d].values - cost * t)
        return np.array(o), sw / (len(X) / 365)
    a, _ = run("frozen"); r = {}
    for k, n in (("types", "K1"), ("trailing", "K1_trailing_report")): y, s = run(k); r = gain_stats(a, y, X.index, (a, run(k, .002)[0])); r["moved_per_year"] = s; save(n, r)


def pokemon_early():
    p = px6(); b = books(p); g, days, gq = gold_long(); X = pd.DataFrame(dict(btc=b, gold=g(None, 1))).dropna()["2015-10-01":"2020-06-30"]; q = p[p.index.hour == 0]; on = pd.Series(on_signal(q), q.index); gs = pd.Series(BASE("A0", "gold", gq.values[None])[0] > 0, gq.index).reindex(days).ffill()
    def run(cost):
        w = np.array([.5, .5]); o = []
        for d in X.index:
            t = 0.
            if d.weekday() == 0: n = np.array([1. if on[d] else .5, 1. if gs[d - D] else .5]); n = n / n.sum(); t = np.abs(n - w).sum(); w = n
            o.append(w @ X.loc[d].values - cost * t)
        return np.array(o)
    a = X.values.mean(1); save("K2", gain_stats(a, run(.001), X.index, (a, run(.002))))
def pokemon_check():
    """After K1 (written after its result): which part of the rule did it?"""
    import re as R; src = open(__file__).read(); src = src[src.index("def pokemon():"):src.index("def pokemon_check")]; o = {}
    for nm, a in (("only trend on/off", ("1.5 if on_ and v <= 1 else .5 if not on_ else 1.", "1. if on_ else .5")), ("only carry by funding", ("1.5 if on_ and v <= 1 else .5 if not on_ else 1.", "1.")), ("no carry change", ("1.5 if f7[d] > tb[y] + .03 else .5 if f7[d] < tb[y] else 1.", "1."))):
        g = dict(globals()); g["save"] = lambda n, r, nm=nm: o.__setitem__(nm, {k: r[k] for k in ("gain", "se", "p", "years_better", "per_year", "worst_fall")}) if n == "K1" else None; exec(src.replace(*a), g); g["pokemon"]()
    save("K1_check", o)


def subaru(a, name, first):
    from sklearn.linear_model import LogisticRegression
    q, t, y, m = sigs(a, "2000-01-01"); o = np.argsort(t, kind="stable"); q = [q[i] for i in o]; t = t[o]; X = np.array([s["x"] for s in q], float); t1 = pd.to_datetime([s["t1"] for s in q], unit="s"); Y = np.array([s["good"] for s in q]).astype(int); ru = np.array([s["rule"] + s["tf"] for s in q]); f = pd.Timestamp(first); tr = np.asarray(t1 < f); Zs = np.zeros_like(X); luck = np.zeros(len(q), bool)
    for u in np.unique(ru):
        k = ru == u
        for j in range(X.shape[1]):
            g = k & tr & np.isfinite(X[:, j])
            if g.sum() >= 8 and X[g, j].std() > 0: Zs[k, j] = np.clip(np.nan_to_num((X[k, j] - X[g, j].mean()) / X[g, j].std()), -4, 4)
    for i, s in enumerate(q):
        T, pr, _, _ = s["S"][a][s["tf"]]; u, v = np.searchsorted(T, s["t0"]), np.searchsorted(T, s["t1"]); r = np.diff(np.log(pr[u:v + 1])); luck[i] = r.sum() < 0 and r.min() < .5 * r.sum()
    fz = LogisticRegression(C=.1, max_iter=1000).fit(Zs[tr], Y[tr]); W = np.ones(len(q)); P0 = fz.predict_proba(Zs)[:, 1]; PL = np.full(len(q), np.nan); PW = PL.copy(); cur = None; mod = fz; pl = fz; base = Y[tr].mean()
    for i in range(len(q)):
        if t[i] < f: continue
        c = (t[i].year, t[i].quarter)
        if c != cur:
            cur = c; k = np.asarray(t1 < pd.Timestamp(t[i].year, 3 * (t[i].quarter - 1) + 1, 1)); pr_ = np.where(np.isfinite(PL), PL, P0); wrong = ((pr_ > base) & (Y == 0) & ~luck) | ((pr_ <= base) & (Y == 1)); w = np.where(wrong, 2., 1.); mod = LogisticRegression(C=.1, max_iter=1000).fit(Zs[k], Y[k], sample_weight=w[k]); pl = LogisticRegression(C=.1, max_iter=1000).fit(Zs[k], Y[k])
        PL[i] = mod.predict_proba(Zs[i:i + 1])[0, 1]; PW[i] = pl.predict_proba(Zs[i:i + 1])[0, 1]
    k = np.isfinite(PL); ll = lambda P: -(Y * np.log(P) + (1 - Y) * np.log(1 - P))[k]; import filter1 as F1; mo = m[o][k]
    def cmp(P): d = ll(P0) - ll(P); s = F1.cl_se((d - d.mean()) / len(d), mo); h = len(d) // 2; return dict(n=len(d), gain=d.mean(), se=s, p=float(norm.sf(d.mean() / s)), smallest_visible=2.49 * s, halves=[d[:h].mean(), d[h:].mean()])
    r = cmp(PL); auc = lambda P: float(st.mannwhitneyu(P[k][Y[k] == 1], P[k][Y[k] == 0]).statistic / (Y[k].sum() * (1 - Y[k]).sum())); r |= dict(auc_frozen=auc(P0), auc_learning=auc(PL), losses_that_were_bad_luck_pct=100 * luck[k & (Y == 0)].mean(), plain_updating_report=cmp(PW), constant_logloss_minus_frozen=float((-(Y * np.log(base) + (1 - Y) * np.log(1 - base))[k] - ll(P0)).mean())); save(name, r)


def planted(worlds=400, ic=.10):
    sys.path.insert(0, os.path.join(HERE, "..", "ideal", "v1")); import learner as LR
    R = np.nan_to_num(Z.Db.ret_known); R = R[np.flatnonzero(R)[0]:]; n = 6 * 365; zc = norm.isf(.025 / 4)
    def world(g, mode):
        i = (g.integers(0, len(R) - 28, n // 28 + 1)[:, None] + np.arange(28)).ravel()[:n]; y = R[i]; rk = norm.ppf((st.rankdata(y) - .5) / n); live = np.arange(n) < (4 * 365 if mode == "dies" else n if mode == "lives" else 0); rho = 2 * np.sin(np.pi * ic / 6); return y, np.where(live, rho * rk + (1 - rho ** 2) ** .5 * g.standard_normal(n), g.standard_normal(n))
    def run(y, x, h):
        ent = None; S = 0.; 
        for i in range(500, n, 30):
            if LR.nw(x[:i], LR.rank(y[:i]))[1] > zc: ent = i; break
        if ent is None: return None, None
        yy = norm.ppf(np.clip((np.searchsorted(np.sort(y[:ent]), y[ent:]) + .5) / (ent + 1), .001, .999)); d = ic / 2 - x[ent:] * yy; c = np.cumsum(d); S = c - np.minimum.accumulate(np.r_[0, c])[:-1]; j = np.flatnonzero(S > h); return ent, (ent + j[0] if len(j) else None)
    g = np.random.default_rng(880); best = None                                    # threshold set on separate worlds: 10% wrong drops a year
    W = [world(g, "lives") for _ in range(150)]
    for h in range(8, 80, 2):
        q = [run(y, x, h) for y, x in W]; q = [(e, d) for e, d in q if e]; yrs = sum(((d or n) - e) / 365 for e, d in q); rate = sum(d is not None for _, d in q) / yrs
        if rate <= .10: best = h; break
    g = np.random.default_rng(881); O = {}; q = [run(*world(g, "lives"), best) for _ in range(worlds)]; f = [(e, d) for e, d in q if e]; O["found_pct"] = 100 * np.mean([bool(e and e <= 4 * 365) for e, _ in q]); O["median_days_to_find"] = float(np.median([e for e, _ in f])); O["live_clue_wrongly_dropped_pct_a_year"] = 100 * sum(d is not None for _, d in f) / sum(((d or n) - e) / 365 for e, d in f)
    q = [run(*world(g, "none"), best) for _ in range(worlds)]; O["found_when_nothing_planted_pct"] = 100 * np.mean([e is not None for e, _ in q]); T = 4 * 365; q = [run(*world(g, "dies"), best) for _ in range(worlds)]; f = [(e, d) for e, d in q if e and e <= T and (d is None or d > T)]; O["dead_clue_dropped_within_a_year_pct"] = 100 * np.mean([d is not None and d <= T + 365 for _, d in f]); O["median_days_to_drop"] = float(np.median([(d or n + 1) - T for _, d in f])); O["drop_threshold"] = best
    O["marks"] = [O["found_pct"] >= 80, O["found_when_nothing_planted_pct"] <= 5, O["dead_clue_dropped_within_a_year_pct"] >= 80, O["live_clue_wrongly_dropped_pct_a_year"] <= 10]; save("U3", O)


def combined():
    """Section 4: version 1 + SPLIT-1 (no EIGHT-1 part qualified) against its parts and the existing hybrid. 2020-01 to 2025-06."""
    sys.path.insert(0, f"{HERE}/../ideal"); s = P1.T0; p = px6(); P, days = gold_world(); S = lambda x: pd.Series(np.asarray(x), days); lo = Z.LOW; O = {}
    v1 = Z.run(P, "v1_low", lo); td = Z.run(P, "today_low", lo); act = Z.run(P, "today", lo); sp = books(p); one = day(P1.book(p, 0)[0]); carry = S(.75 * P["fb"][0] * lo - .01 / 365); noc = V.account(P, "A0", 1., lo, **(Z.NEW | {"cash": False})); a, z = "2020-01-01", "2025-06-30"
    g1, g0, gn = S(v1["g"][0]), S(td["g"][0]), S(noc["g"][0]); h = pd.read_csv(f"{HERE}/../ideal/data/hybf_btc.csv", index_col=0, parse_dates=True).net; h = h.shift(1)   # label = decision day; move to the day after, as in the account
    M = {"Combined system": .5 * sp + .5 * carry + .5 * g1, "Existing hybrid (published costs)": .5 * h + .5 * S(act["g"][0]), "Existing rules, same cheap venue": .5 * S(td["b"][0]) + .5 * g0, "Bitcoin trend only": sp, "Gold trend only": g1, "Bitcoin carry only": carry, "Combined without the four-part split": .5 * one + .5 * carry + .5 * g1, "Combined without carry": .5 * sp + .5 * g1, "Combined without interest on cash": .5 * sp + .5 * carry + .5 * gn, "Combined without gold": .5 * sp + .5 * carry, "Combined without Bitcoin trend": .5 * carry + .5 * g1}
    X = pd.DataFrame(M)[a:z]; print("missing", X.isna().sum().sum()); X = X.fillna(0); c = X["Combined system"]
    for k in X: r = gain_stats(X[k], c, X.index); O[k] = dict(per_year=r["per_year"][0], worst_fall=r["worst_fall"][0], sharpe=r["sharpe"][0], volatility=100 * X[k].std() * ann, combined_minus_this_equal_risk=r["gain"], se=r["se"], p=r["p"], years_combined_better=r["years_better"])
    f = lambda x: x * (.10 / (x.std() * ann)); O["at_10pct_volatility"] = {k: [100 * (np.prod(1 + f(X[k])) ** (365 / len(X)) - 1), P1.dd(f(X[k]).values)] for k in X}; O["by_year"] = {k: {int(y): 100 * (np.prod(1 + v) - 1) for y, v in X[k].groupby(X.index.year)} for k in ("Combined system", "Existing hybrid (published costs)", "Existing rules, same cheap venue")}; save("combined", O)


if __name__ == "__main__":
    {"poker": poker, "byakugan": byakugan, "poker_gold": poker_gold, "forced": forced, "depth": depth, "haki": haki, "souls": souls, "souls_gold": souls_gold, "shika": shika, "pokemon": pokemon, "subaru_btc": lambda: subaru("btc", "U1", "2019-01-01"), "subaru_gold": lambda: subaru("gold", "U2", "2011-01-01"), "planted": planted, "souls_gold_check": souls_gold_check, "liq_check": liq_check, "pokemon_check": pokemon_check, "pokemon_early": pokemon_early, "haki_money": haki_money, "combined": combined}[sys.argv[1]]()
