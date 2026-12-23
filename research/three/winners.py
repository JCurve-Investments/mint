"""THREE-1 part 2. usage: winners.py pool | w1 | w4 | planted | w5 | who"""
from base3 import *
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier as HC, HistGradientBoostingRegressor as HR
from sklearn.metrics import roc_auc_score as auc
CL = "vol vol_ratio r7 r30 r90 r200 above200 from_high volume since_last last_result bench90 group".split()
FUT = "ESF NQF CLF HGF HOF KCF LEF NGF SBF SIF ZBF ZCF ZNF ZSF ZWF 6AF 6BF 6EF 6JF CTF AXJO FTSE GDAXI GSPC HSI N225".split()
def feats(c, v, bench, k=30):
    """Clues at each daily close, from closes c, turnover v and a benchmark close; k = days in the rule."""
    l = np.log(c); r = l.diff(); s = r.rolling(30, min_periods=25).std(); X = pd.DataFrame(index=c.index); X["vol"] = np.log(s); X["vol_ratio"] = np.log(s / r.rolling(365, min_periods=150).std())
    for n in (7, 30, 90, 200): X[f"r{n}"] = (l - l.shift(n)) / (s * n ** .5)
    X["above200"] = (l - np.log(c.rolling(200, min_periods=150).mean())) / (s * 14); X["from_high"] = (l - np.log(c.rolling(365, min_periods=150).max())) / (s * 14); X["volume"] = np.log(v.rolling(7).mean() / v.rolling(90, min_periods=60).mean()) if v is not None else np.nan
    b = np.log(bench).reindex(c.index).ffill(); X["bench90"] = (b - b.shift(90)) / (b.diff().rolling(90, min_periods=60).std() * 90 ** .5); return X.replace([np.inf, -np.inf], np.nan), s
def trades(c, v, bench, name, kind, liq=None):
    X, s = feats(c, v, bench); on = (c > c.shift(30)) & c.shift(30).notna(); e = on & ~on.shift(1, fill_value=False); x = ~on & on.shift(1, fill_value=False); l = np.log(c).values; I, J = np.flatnonzero(e.values), np.flatnonzero(x.values); R = []; lx, lr = None, np.nan
    for i in I:
        j = J[J > i]
        if i < 200 or not len(j) or i + 1 >= len(c): continue
        j = min(j[0] + 1, len(c) - 1); r = l[j] - l[i + 1]                       # signal at a close, traded at the next one
        if liq is None or liq.iloc[i]: R.append(dict(m=name, kind=kind, t0=c.index[i], t1=c.index[j], res=r, y=r / (s.iloc[i] * 30 ** .5), since_last=np.log1p((c.index[i] - lx).days) if lx is not None else np.nan, last_result=lr, **X.iloc[i].to_dict()))
        lx, lr = c.index[j], r / (s.iloc[i] * 30 ** .5)
    return R
def cal(s): s = s.dropna(); return s.reindex(pd.date_range(s.index[0], s.index[-1])).ffill()
def markets():
    A = pd.read_parquet(f"{RAW}/allcoins/coins.parquet"); b = btc_day(); b.index = b.index - D; M = []
    for s, a in A.groupby("s"):
        a = a.drop_duplicates("date").set_index("date").sort_index(); a = a[a.index < END]; g = a.index.to_series().diff().dt.days.fillna(1).gt(3).cumsum()
        for q, u in a.groupby(g):
            u = u.reindex(pd.date_range(u.index[0], u.index[-1])).ffill()
            if len(u) >= 260 and u.c.pct_change().abs().median() > .003: M.append((f"{s}.{q}", "coin", u.c, u.qv, b, u.qv.rolling(30).median() > 5e6))
    spx = cal(yh("GSPC").close); E = pd.read_csv(f"{RAW}/etf22.csv", index_col=0, parse_dates=True)
    for s in E: M.append((s, "other", cal(E[s].dropna()[:END - D]), None, spx, None))
    for s in FUT:
        q = yh(s).close; q = q[q > 0].dropna(); r = np.log(q).diff(); q = q[~((r.abs() > 8 * r.rolling(60).std().shift(1)) & (r.shift(-1) * r < 0) & (r.abs() > .05))]; M.append((s, "other", cal(q), None, spx, None))
    return M
def pool():
    M = markets(); U = {}
    for kind in ("coin", "other"): Q = pd.DataFrame({m[0]: (m[2] > m[2].shift(30)).where(m[2].shift(30).notna()).astype(float) for m in M if m[1] == kind}); U[kind] = Q.mean(axis=1).rolling(5, min_periods=1).mean()
    T = pd.DataFrame(sum((trades(m[2], m[3], m[4], m[0], m[1], m[5]) for m in M), [])); T["group"] = [U[k].get(t, np.nan) for k, t in zip(T.kind, T.t0)]; T.to_parquet(f"{T3}/pool.parquet"); pd.DataFrame(U).to_parquet(f"{T3}/group.parquet")
    print("rows without a result dropped", int((~np.isfinite(T.y)).sum())); T = T[np.isfinite(T.y)].reset_index(drop=True); T.to_parquet(f"{T3}/pool.parquet")
    save("w0_pool", {k: dict(markets=g.m.nunique(), trades=len(g), first=str(g.t0.min())[:10], lose_pct=100 * (g.res <= 0).mean(), avg=g.y.mean(), top10pct_share_of_profit=g.y.nlargest(len(g) // 10).sum() / g.y.sum(), cut=g.y.quantile(.9)) for k, g in T.groupby("kind")})
def fit(tr, cols, seed=0):
    X = tr[cols].values; y = tr.big.values; m, s = np.nanmean(X, 0), np.nanstd(X, 0) + 1e-9; f = lambda Z: np.nan_to_num(np.clip((Z - m) / s, -4, 4)); a = LogisticRegression(C=.05, max_iter=500).fit(f(X), y); b = HC(max_iter=80, learning_rate=.05, max_leaf_nodes=6, min_samples_leaf=60, l2_regularization=5, random_state=seed).fit(X, y); return lambda Z: (a.predict_proba(f(Z))[:, 1] + b.predict_proba(Z)[:, 1]) / 2, a, b
def walk(T, cols=CL, y0=None, q=False):
    """Yearly refits on trades closed before the year. Returns out-of-sample rows with the chance p (and quantiles)."""
    O = []
    for kind, g in T.groupby("kind"):
        for y in range((2020 if kind == "coin" else 2012) if y0 is None else y0, 2026):
            Y0 = pd.Timestamp(f"{y}-01-01"); tr = g[g.t1 < Y0].copy(); te = g[(g.t0 >= Y0) & (g.t0 < pd.Timestamp(f"{y + 1}-01-01"))].copy()
            if len(te) == 0 or len(tr) < 150: continue
            cut = tr.y.quantile(.9); tr["big"] = (tr.y >= cut).astype(int); te["big"] = (te.y >= cut).astype(int); f, _, _ = fit(tr, cols); te["p"] = f(te[cols].values); pt = f(tr[cols].values); te["lo"], te["hi"] = np.quantile(pt, [1 / 3, 2 / 3])
            if q:
                for a in (.1, .5, .9): te[f"q{a}"] = HR(loss="quantile", quantile=a, max_iter=80, learning_rate=.05, max_leaf_nodes=6, min_samples_leaf=60, l2_regularization=5).fit(tr[cols].values, tr.y.values).predict(te[cols].values)
            O.append(te)
    return pd.concat(O)
def cluster(te, fn, B=1000, seed=5):
    """Statistic with months resampled."""
    m = te.t0.dt.strftime("%Y%m").values; u, k = np.unique(m, return_inverse=True); I = [np.flatnonzero(k == i) for i in range(len(u))]; g = np.random.default_rng(seed); s0 = fn(te); S = np.array([fn(te.iloc[np.concatenate([I[i] for i in g.integers(0, len(u), len(u))])]) for _ in range(B)]); return dict(value=s0, se=S.std(), range90=np.quantile(S, [.05, .95]).tolist(), p=float((S - S.mean() + fn.null >= s0).mean()))
def A_(t):  # AUC inside each year and kind, averaged by size (amendment 1)
    y = t.big.values; p = t.p.values; k = pd.factorize(t.kind + t.t0.dt.year.astype(str))[0]; S = W = 0.
    for i in range(k.max() + 1):
        j = k == i; b = y[j]; n1 = b.sum(); n0 = len(b) - n1
        if n1 and n0: S += len(b) * (st.rankdata(p[j])[b == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0); W += len(b)
    return float(S / W)
A_.null = .5
def w1():
    T = pd.read_parquet(f"{T3}/pool.parquet"); te = walk(T, q=True); te.to_parquet(f"{T3}/oos.parquet"); O = dict(all=cluster(te, A_))
    for k, g in te.groupby("kind"):
        O[k] = cluster(g, A_); thirds = np.where(g.p < g.lo, 0, np.where(g.p > g.hi, 2, 1)); O[k]["by_third_low_mid_high"] = [dict(trades=int((thirds == i).sum()), big_pct=100 * g.big[thirds == i].mean(), average_result=g.y[thirds == i].mean(), lose_pct=100 * (g.y[thirds == i] <= 0).mean()) for i in range(3)]
        O[k]["by_year_auc"] = {int(y): round(auc(h.big, h.p), 3) for y, h in g.groupby(g.t0.dt.year) if h.big.nunique() > 1}
    E_ = lambda t: float(np.mean([g.y[g.p > g.hi].mean() - g.y[g.p < g.lo].mean() for _, g in t.groupby("kind")])); E_.null = 0.; O["average result, top third minus bottom third"] = {"both": cluster(te, E_), **{k: cluster(g, E_) for k, g in te.groupby("kind")}}
    R = lambda t: float(np.average([st.spearmanr(g["q0.9"], g.y)[0] for _, g in t.groupby("kind")], weights=[len(g) for _, g in t.groupby("kind")])); R.null = 0.; O["W3 predicted top end vs result"] = cluster(te, R); Q = lambda t: float(np.average([st.spearmanr(g["q0.5"], g.y)[0] for _, g in t.groupby("kind")], weights=[len(g) for _, g in t.groupby("kind")])); Q.null = 0.; O["predicted middle vs result"] = cluster(te, Q, 300); O["coverage_below_q10_q50_q90"] = [float((te.y <= te[f"q{a}"]).mean()) for a in (.1, .5, .9)]; save("w1_chance", O)
def who():
    """What winners looked like beforehand: average clue (in spread units) of the top tenth minus the rest, whole pool, and Bitcoin and gold winners listed."""
    T = pd.read_parquet(f"{T3}/pool.parquet"); O = {}
    for k, g in T.groupby("kind"):
        b = g.y >= g.y.quantile(.9); O[k] = {}
        for c in CL:
            z = (g[c] - g[c].mean()) / g[c].std(); mo = g.t0.dt.strftime("%Y%m"); d = z[b].mean() - z[~b].mean(); u = [i.values for _, i in g.groupby(mo).groups.items()]; h = np.random.default_rng(1); s = []
            zz, bb = z, b
            for _ in range(200): i = np.concatenate([u[j] for j in h.integers(0, len(u), len(u))]); s.append(zz.loc[i][bb.loc[i]].mean() - zz.loc[i][~bb.loc[i]].mean())
            O[k][c] = [d, np.std(s)]
    save("w0_who", O)
def own():
    """Bitcoin and gold as unseen markets: the 30-day rule's trades with clues."""
    b = px6(); q = b[b.index.hour == 0]; q.index = q.index - D; v = kl("spot"); qv = (v.v * v.c); qv = qv.groupby((qv.index - pd.Timedelta(hours=1)).normalize()).sum(); G = pd.read_parquet(f"{T3}/group.parquet"); g = cal(yh("GLD").adj); spx = cal(yh("GSPC").close); O = {}
    for n, c, vv, bench, k in (("btc", q, qv.reindex(q.index), q, "coin"), ("gold", g, None, spx, "other")): t = pd.DataFrame(trades(c, vv, bench, n, k)); t["group"] = [G[k].get(x, np.nan) for x in t.t0]; O[n] = t
    return O
def score_own():
    T = pd.read_parquet(f"{T3}/pool.parquet"); O = own(); R = {}
    for n, k, y0 in (("btc", "coin", 2020), ("gold", "other", 2012)):
        L = []
        for y in range(y0, 2026):
            Y0 = pd.Timestamp(f"{y}-01-01"); tr = T[(T.kind == k) & (T.t1 < Y0)].copy(); te = O[n][(O[n].t0 >= Y0) & (O[n].t0 < pd.Timestamp(f"{y + 1}-01-01"))].copy()
            if not len(te): continue
            cut = tr.y.quantile(.9); tr["big"] = (tr.y >= cut).astype(int); te["big"] = (te.y >= cut).astype(int); f, _, _ = fit(tr, CL); te["p"] = f(te[CL].values); te["lo"], te["hi"] = np.quantile(f(tr[CL].values), [1 / 3, 2 / 3]); L.append(te)
        R[n] = pd.concat(L)
    return R
def w4():
    R = score_own(); O = {}
    for n, t in R.items(): O[f"{n} trades"] = dict(n=len(t), big=int(t.big.sum()), auc=auc(t.big, t.p) if t.big.nunique() > 1 else None, rank_link=st.spearmanr(t.p, t.y)[0], rank_p_one_sided=float(st.spearmanr(t.p, t.y, alternative="greater")[1]), best_five=[[str(a)[:10], round(100 * r, 1), round(float(p), 3), "high" if p > h else "low" if p < l else "middle"] for a, r, p, l, h in t.nlargest(5, "y")[["t0", "res", "p", "lo", "hi"]].values])
    t = R["btc"]; m = pd.Series(np.where(t.p > t.hi, 1.5, np.where(t.p < t.lo, .75, 1.)), t.t0 + D)     # known at the 00:00 close that starts the trade
    def sig(h, q):
        on = on_signal(q); o = np.zeros(len(q)); lv = 0.; mm = m.reindex(pd.date_range(m.index[0], END), method="ffill", limit=3)
        for i, d in enumerate(q.index):
            if not on[i]: lv = 0.
            elif lv == 0: x = mm.get(d.normalize(), np.nan); lv = x if np.isfinite(x) else 1.
            o[i] = lv
        return o
    r, _, _ = money(px6(), sig, "2020-01-01"); O["W4 Bitcoin"] = r
    # gold: MINT's own 50/200-day rule, size changed at its buys by the chance on that day
    T = pd.read_parquet(f"{T3}/pool.parquet"); T = T[T.kind == "other"]; g = cal(yh("GLD").adj); spx = cal(yh("GSPC").close); X, s = feats(g, None, spx); G = pd.read_parquet(f"{T3}/group.parquet").other; X["group"] = G.reindex(X.index).values; X["since_last"] = np.nan; X["last_result"] = np.nan; on = (g.rolling(50).mean() > g.rolling(200).mean()).shift(1, fill_value=False); lv, L = 0., []; F_ = {}
    for d, o in on.items():
        if not o: lv = 0.
        elif lv == 0:
            lv = 1.
            if d.year >= 2012:
                if d.year not in F_: tr = T[T.t1 < pd.Timestamp(f"{d.year}-01-01")].copy(); tr["big"] = (tr.y >= tr.y.quantile(.9)).astype(int); f, _, _ = fit(tr, CL); F_[d.year] = f, *np.quantile(f(tr[CL].values), [1 / 3, 2 / 3])
                f, a, b = F_[d.year]; p = f(X.loc[[d - D], CL].values)[0]; lv = 1.5 if p > b else .75 if p < a else 1.
        L.append(lv)
    w = pd.Series(L, g.index); r = g.pct_change().fillna(0); mk = lambda w: (w.shift(1).fillna(0) * r - w.diff().abs().fillna(0) * .0012)["2012-01-01":]; O["W4 gold"] = eqgain(mk(on.astype(float)), mk(w))
    te = pd.read_parquet(f"{T3}/oos.parquet"); te = te[te.kind == "coin"]; k = np.where(te.p > te.hi, 1.5, np.where(te.p < te.lo, .75, 1.)); y = te.y.clip(-5, 50); te = te.assign(a=y, b=k * y); f = lambda t: float((t.b.mean() / t.b.std() - t.a.mean() / t.a.std()) / (t.a.mean() / t.a.std())); f.null = 0.; O["W4 other coins, change in reward per risk"] = cluster(te, f); save("w4_money", O)
def planted():
    """Give one real clue a true effect on outcomes (results re-dealt within year and kind, then ranked partly by the clue) and see what the pipeline finds."""
    T = pd.read_parquet(f"{T3}/pool.parquet"); g = np.random.default_rng(0); O = {}
    for a in (0., .05, .1, .2):
        L = []
        for rep in range(3):
            U = T.copy()
            for _, i in U.groupby([U.kind, U.t0.dt.year]).groups.items():
                z = U.loc[i, "from_high"].rank(pct=True).fillna(.5).values; z = (z - .5) * 3.46; s = a * z + (1 - a * a) ** .5 * g.normal(size=len(i)); U.loc[i, "y"] = np.sort(U.loc[i, "y"].values)[np.argsort(np.argsort(s))]
            te = walk(U); r = cluster(te, A_, 200); L.append((r["value"], r["p"]))
        O[f"true rank link {a}"] = dict(found_auc=[round(x[0], 3) for x in L], p=[x[1] for x in L])
    save("w_planted", O)
def w5():
    A_grid = [.8, .9, .95, .97, .98, .99, .995]; Q = [.0005, .001, .0025, .005, .01, .02, .05, .1]; GR = [(a, q) for a in A_grid for q in Q]; ga = np.array([x[0] for x in GR]); gq = np.array([x[1] for x in GR])
    def z_of(c): r = np.log(c).diff(); v = np.sqrt((r ** 2).ewm(halflife=20, min_periods=30).mean()).shift(1); return (r / v).clip(-4, 4), v
    def kal(z, a, sg, m, s2):
        """z: T x N; steady start; drift variance sg*s2 of total s2. Returns forecast of z and log-likelihood by day (missing = skipped)."""
        T_, N = z.shape; pd_ = sg * s2; R = (1 - sg) * s2; W = pd_ * (1 - a * a); d = np.zeros((N,)); P = np.full(N, pd_); F_ = np.zeros((T_, N)); ll = np.zeros(T_)
        for t in range(T_):
            d = a * d; P = a * a * P + W; F_[t] = m + d; k = np.isfinite(z[t]); S = P + R; e = np.where(k, z[t] - m - d, 0.); ll[t] = -.5 * (np.log(S) + e * e / S)[k].sum(); K = np.where(k, P / S, 0); d = d + K * e; P = P * (1 - K)
        return F_, ll
    M = [m for m in markets() if m[1] == "coin"]; ZC = pd.DataFrame({m[0]: z_of(m[2])[0].where(m[5]) for m in M}); keep = ZC.count().nlargest(120).index; ZC = ZC[keep]; q0 = px6(); q = q0[q0.index.hour == 0]; q.index = q.index - D; zb, vb = z_of(q); Z_ = ZC.join(zb.rename("BTC"), how="outer")[:END - D]; days = Z_.index; X = Z_.values; s2 = np.nanvar(X[:, :-1]); LL = {}
    for (a, sg) in GR: LL[a, sg] = kal(X, a, sg, np.nanmean(X[days < "2020-01-01"]), 1.)[1]
    P = {}
    for y in range(2018, 2026):
        k = days < f"{y}-01-01"; best_ = max(GR, key=lambda x: LL[x][k].sum()); P[y] = dict(a=best_[0], drift_share=best_[1], mean=float(np.nanmean(X[k])), var=float(np.nanvar(X[k])), better_than_no_drift=float(LL[best_][k].sum() - max(LL[a, .0005][k].sum() for a in A_grid)))
    g = np.random.default_rng(4); a, sg = P[2024]["a"], P[2024]["drift_share"]; dr = np.zeros((1500, 60)); x = np.zeros(60)
    for t in range(1500): x = a * x + g.normal(size=60) * np.sqrt(sg * (1 - a * a)); dr[t] = x
    zz = dr + g.normal(size=dr.shape) * np.sqrt(1 - sg); L = {p: kal(zz, *p, 0., 1.)[1].sum() for p in GR}; b = max(L, key=L.get); f1, f2 = kal(zz, *b, 0., 1.)[0], kal(zz, a, sg, 0., 1.)[0]; chk = dict(planted=[a, sg], found=list(b), match_with_best_possible=float(np.corrcoef(f1[200:].ravel(), f2[200:].ravel())[0, 1]), link_of_best_possible_with_true_drift=float(np.corrcoef(f2[200:].ravel(), dr[200:].ravel())[0, 1]))
    held = []; ICs = []
    def sig(h, qq):
        z, v = z_of(qq); o = np.zeros(len(qq)); fc = np.full(len(qq), np.nan)
        for y in range(2018, 2026):
            p = P[y]; F_ = kal(z.values[:, None], p["a"], p["drift_share"], p["mean"], p["var"])[0][:, 0]; a = p["a"]; ex = z.shift(0).values; k = np.flatnonzero(qq.index.year == y)
            d_next = p["mean"] + a * np.r_[F_[1:] - p["mean"], np.nan] / a                                    # forecast for the next day, made with today's close
            d_next[-1] = 0.; fc[k] = d_next[k]
        vv = v.shift(-1).ffill().values; on = 0.
        for i in range(len(qq)):
            if np.isfinite(fc[i]):
                a = P[qq.index[i].year]["a"]; mu = P[qq.index[i].year]["mean"]; hor = min(1 / (1 - a), 30); tot = ((fc[i] - mu) * hor + mu * hor) * vv[i]; on = 1. if tot > .002 else 0. if tot < 0 else on; o[i] = on
        k = qq.index.year >= 2018; r = np.log(qq).diff().shift(-1).values; j = k & np.isfinite(fc) & np.isfinite(r); ICs.append(st.spearmanr(fc[j], (r / vv)[j])[0]); b_ = on_signal(qq)[k]; held.append((o[k].mean(), b_.mean(), (o[k] == b_).mean(), np.abs(np.diff(o[k])).sum() / 7.5)); return o
    r, a_, b_ = money(q0, sig, "2018-01-01"); r["fitted"] = P; r["planted"] = chk; r["in_market_new_old_agree_changes_per_year"] = np.mean(held, 0).tolist(); r["link_with_next_day"] = float(np.mean(ICs)); h = q0.pct_change().fillna(0); bh = day(h)["2018-01-01":END - D]; r["buy_and_hold_sharpe"] = float(bh.mean() / bh.std() * ann); save("w5_price_only", r)
if __name__ == "__main__": globals()[sys.argv[1]]()
