"""Big-winner entries. The trade pool and clues follow THREE-1 (three/winners.py) and inv2 (edge1/inv2), rebuilt here. usage: winners.py pool home rev1size coinmodel"""
from core import *
from rel import repair as _r, FEE
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.ensemble import HistGradientBoostingClassifier as HC
from sklearn.metrics import roc_auc_score as auc
CL = "vol vol_ratio r7 r30 r90 r200 above200 from_high volume bench90 group".split(); PRICE = [c for c in CL if c != "volume"]; P0 = f"{MY}/pool.parquet"
def feats(c, v, bench):
    l = np.log(c); r = l.diff(); s = r.rolling(30, min_periods=25).std(); X = pd.DataFrame(index=c.index); X["vol"] = np.log(s); X["vol_ratio"] = np.log(s / r.rolling(365, min_periods=150).std())
    for n in (7, 30, 90, 200): X[f"r{n}"] = (l - l.shift(n)) / (s * n ** .5)
    X["above200"] = (l - np.log(c.rolling(200, min_periods=150).mean())) / (s * 14); X["from_high"] = (l - np.log(c.rolling(365, min_periods=150).max())) / (s * 14); X["volume"] = np.log(v.rolling(7).mean() / v.rolling(90, min_periods=60).mean()) if v is not None else np.nan
    q = np.log(bench).reindex(c.index).ffill(); X["bench90"] = (q - q.shift(90)) / (q.diff().rolling(90, min_periods=60).std() * 90 ** .5); return X.replace([np.inf, -np.inf], np.nan), s
def trades(c, v, bench, name, kind, cost, liq=None):
    X, s = feats(c, v, bench); on = (c > c.shift(30)) & c.shift(30).notna(); I = np.flatnonzero((on & ~on.shift(1, fill_value=False)).values); J = np.flatnonzero((~on & on.shift(1, fill_value=False)).values); l = np.log(c).values; R = []
    for i in I:
        j = J[J > i]
        if i < 200 or not len(j) or i + 1 >= len(c) or (liq is not None and not liq.iloc[i]): continue
        j = min(j[0] + 1, len(c) - 1); r = l[j] - l[i + 1] - 2 * cost; R.append(dict(m=name, kind=kind, t0=c.index[i], t1=c.index[j], net=r, y=r / (s.iloc[i] * 30 ** .5), **X.iloc[i].to_dict()))
    return R
def full(s): s = s.dropna(); return s.reindex(pd.date_range(s.index[0], s.index[-1])).ffill()
def btc(): return (1 + b.rets().btc.dropna()).cumprod()
def pool():
    A = pd.read_parquet(f"{MY}/coins.parquet"); bb = btc(); M_ = []; Yh = yahoo(("other", "bench"), ("p", "e", "t", "b")); spx = full(Yh["SPY"].c) if "SPY" in Yh else full(yahoo()["GLD"].c)
    for s, a in A.groupby("s"):
        a = a.drop_duplicates("date").set_index("date").sort_index(); a = a[a.index < END]; g = a.index.to_series().diff().dt.days.fillna(1).gt(3).cumsum()
        for q, u in a.groupby(g):
            u = u.reindex(pd.date_range(u.index[0], u.index[-1])).ffill()
            if len(u) >= 260 and u.c.pct_change().abs().median() > .003 and s != "BTCUSDT": M_.append((f"{s}.{q}", "coin", u.c, u.qv, bb, .0015, u.qv.rolling(30).median() > 5e6))
    for m, a in Yh.items(): M_.append((m, "other", full(repair(a.c[a.c > 0])), None, spx, FEE(m), None))
    U = {k: pd.DataFrame({m[0]: (m[2] > m[2].shift(30)).where(m[2].shift(30).notna()).astype(float) for m in M_ if m[1] == k}).mean(axis=1).rolling(5, min_periods=1).mean() for k in ("coin", "other")}; T = pd.DataFrame(sum((trades(*m[:2], *m[2:3], m[3], m[4]) if 0 else trades(m[2], m[3], m[4], m[0], m[1], m[5], m[6]) for m in M_), [])); T["group"] = [U[k].get(t, np.nan) for k, t in zip(T.kind, T.t0)]; T = T[np.isfinite(T.y)].reset_index(drop=True); T.to_parquet(P0); pd.DataFrame(U).to_parquet(f"{MY}/group.parquet"); print(T.groupby("kind").agg(n=("y", "size"), markets=("m", "nunique"), first=("t0", "min"), y=("y", "mean")))
def entries_own():
    """MINT's own entries: Bitcoin = starts of the 30-day trend; gold = days its holding rises from zero. Clues at that evening."""
    G = pd.read_parquet(f"{MY}/group.parquet"); bb = btc(); g = full(yahoo()["GLD"].c); Yh = yahoo(("other", "bench")); spx = full(Yh["SPY"].c) if "SPY" in Yh else g; O = {}; X, _ = feats(bb, None, bb); X["group"] = G.coin.reindex(X.index).values; on = bb > bb.shift(30); e = on & ~on.shift(1, fill_value=False); O["btc"] = X[e.reindex(X.index)].dropna(subset=["r200"]); X, _ = feats(g, None, spx); X["group"] = G.other.reindex(X.index).ffill().values; h = M.h_gold; e = h.index[(h > 0) & (h.shift(1).fillna(0) == 0)] - 3 * D; O["gold"] = X.reindex(e).dropna(subset=["r200"]); return O
def clf(tr, cols):
    big = (tr.y >= tr.y.quantile(.9)).astype(int).values; X = tr[cols].values.astype(float); m, s = np.nanmean(X, 0), np.nanstd(X, 0) + 1e-9; f = lambda Z: np.nan_to_num(np.clip((Z - m) / s, -4, 4)); a = LogisticRegression(C=.05, max_iter=500).fit(f(X), big); h = HC(max_iter=80, learning_rate=.05, max_leaf_nodes=6, min_samples_leaf=60, l2_regularization=5, random_state=0).fit(X, big); return lambda q: (lambda Z: (a.predict_proba(f(Z))[:, 1] + h.predict_proba(Z)[:, 1]) / 2)(q[cols].values.astype(float))
def rid(tr, cols, pen=300., tail=False):
    y = tr.y.values; y = (y >= np.quantile(y, .9)) * 1. - (y <= np.quantile(y, .1)) if tail else np.clip(y, -4, 4); X = tr[cols].astype(float); m, s = X.mean().fillna(0), X.std().fillna(1) + 1e-9; Z = lambda q: ((q[cols].astype(float) - m) / s).clip(-3, 3).fillna(0).values; r = Ridge(pen).fit(Z(tr), y); return lambda q: r.predict(Z(q))
def run(code, T, own, make, size, y0, years0=dict(coin=2020, other=2005), **more):
    """Yearly refits on trades closed before the year, other markets only. size(score, scores in training) -> multiple."""
    L = []; W = {"btc": [], "gold": []}
    for k, a in (("coin", "btc"), ("other", "gold")):
        g = T[T.kind == k]
        for y in range(2005 if k == "other" else 2019, 2026):
            Y0, Y1 = pd.Timestamp(f"{y}-01-01"), pd.Timestamp(f"{y + 1}-01-01"); tr = g[g.t1 < Y0]; te = g[(g.t0 >= Y0) & (g.t0 < Y1)].copy()
            if len(tr) < 150: continue
            f = make(tr); s0 = f(tr)
            if len(te): te["p"] = f(te); te["rk"] = np.searchsorted(np.sort(s0), te.p) / len(s0); te["m_"] = size(te.p.values, s0); te["big"] = te.y >= tr.y.quantile(.9); L.append(te)
            q = own.get(a); q = None if q is None else q[(q.index >= Y0) & (q.index < Y1)]
            if q is not None and len(q) and y >= y0[a]: p = f(q); W[a].append(pd.DataFrame(dict(p=p, m=size(p, s0)), q.index))
    te = pd.concat(L); r = lambda s: (s.rank() - s.rank().mean()) / s.rank().std(); g_ = [te.kind, te.t0.dt.year]; u = te.groupby(g_).rk.transform(lambda s: r(s)) * te.groupby(g_).y.transform(lambda s: r(s)); by = te.t0.dt.to_period("Q").astype(str); t = tstat(u.values, by.values); per = []
    for n, a_, z in (("2005-2012", 2005, 2012), ("2013-2018", 2013, 2018), ("2019-2025", 2019, 2025)):
        for k in ("other", "coin"):
            j = ((te.kind == k) & te.t0.dt.year.between(a_, z)).values
            if j.sum() > 200: q = tstat(u.values[j], by.values[j]); per.append(dict(name=f"{'coins' if k == 'coin' else 'funds, futures and others'} {n}", value=q["mean"], se=q["se"], n=q["n"]))
    A = {k: float(np.average([auc(h.big, h.p) for _, h in q.groupby(q.t0.dt.year) if h.big.nunique() > 1])) for k, q in te.groupby("kind")}; third = {k: [float(h.y.mean()) for _, h in q.groupby(pd.cut(q.rk, [-1, 1 / 3, 2 / 3, 2]))] for k, q in te.groupby("kind")}; top = te.y >= te.groupby("kind").y.transform(lambda s: s.quantile(.9)); kept = float((te.y * te.m_)[top].sum() / te.m_.mean() / te.y[top].sum()); pm = lambda x: x.groupby(te.t0.dt.to_period("M")).sum(); s1, s2 = pm(te.y), pm(te.y * te.m_); pooled = [float(s.mean() / s.std() * 12 ** .5) for s in (s1, s2)]
    mm = {}; info = {}
    for a, lag in (("btc", 1), ("gold", 3)):
        if not W[a]: continue
        w = pd.concat(W[a]).sort_index(); ser = w.m.reindex(pd.date_range(w.index[0], END - D)).ffill()
        if a == "btc": bb = btc(); on = (bb > bb.shift(30)).reindex(ser.index).fillna(False); ser = ser.where(on | on.shift(1, fill_value=False), 1.)
        mm[a] = ser; info[a] = dict(entries=len(w), average_size=float(w.m.mean()))
    pay = payoff(te)
    F = lambda cm=1., late=0, tw=False, only=None: b.multiply(**{f"m{a[0]}": (lambda s: pd.Series(float(s.reindex(M.index)[M["h_" + a] > 0].mean()), M.index).where(M.index >= s.index[0], 1.) if tw else s)(s.shift(lag + late)) for (a, s), lag in ((x, 1 if x[0] == "btc" else 3) for x in mm.items()) if only in (None, a)}, cm=cm); n, turn = F(); s0 = min(s.index[0] for s in mm.values()); s0 = str(max(s0, M.index[0]))[:10]; one = {a: b.gain(M.best[s0:], F(only=a)[0][s0:]) for a in mm}
    o = swap(code, n[s0:], F(cm=2)[0][s0:], F(late=1)[0][s0:], twin=F(tw=True)[0][s0:], turnover=turn, capital=0., forecast=dict(link=t["mean"], se=t["se"], p=t["p"], n=t["n"], quarters=t["periods"], periods=per, big_winner_auc=A, third_low_mid_high=third, big_winner_profit_kept=kept, pooled_reward_for_risk_before_after=pooled, payoff=pay), by_market=one, own=info, poker=b.expected_value(te.net), poker_top_third=b.expected_value(te.net[te.rk > 2 / 3]), **more); print(t, per, A, third, "kept", kept, "pooled", pooled, one, info, "twin", o["real"].get("over_twin")); [print(k, v) for k, v in pay.items()]; return te
def payoff(te):
    """Average result (in usual moves) of the best third minus the worst third of scores, with quarters as units; and the pooled book sized against equal, months drawn in blocks of three."""
    O = {}; te = te.assign(q=te.t0.dt.to_period("Q").astype(str), M=te.t0.dt.to_period("M"), th=pd.cut(te.rk, [-1, 1 / 3, 2 / 3, 2], labels=False))
    for n, k in {"funds and futures": te.kind == "other", "coins": te.kind == "coin", "funds and futures to 2012": (te.kind == "other") & (te.t0 < "2013"), "funds and futures 2013-18": (te.kind == "other") & (te.t0 >= "2013") & (te.t0 < "2019"), "funds and futures 2019-25": (te.kind == "other") & (te.t0 >= "2019")}.items():
        x = te[k]
        if len(x) < 200 or x.th.nunique() < 3: continue
        for c, yy in (("plain", x.y), ("largest results cut at 6", x.y.clip(-6, 6))):
            hi, lo = x.th == 2, x.th == 0; v = yy[hi].mean() - yy[lo].mean(); inf = (yy - yy[hi].mean()) * hi / hi.sum() - (yy - yy[lo].mean()) * lo / lo.sum(); O[f"{n}, {c}, best minus worst third"] = dict(value=float(v), se=float(np.sqrt((inf.groupby(x.q).sum() ** 2).sum())))
        a, z = x.y.groupby(x.M).sum(), (x.y * x.m_).groupby(x.M).sum(); f = lambda a, z: (z.mean(-1) / z.std(-1) - a.mean(-1) / a.std(-1)) * 12 ** .5; g = np.random.default_rng(2); i = (g.integers(0, len(a) - 2, (4000, len(a) // 3))[:, :, None] + np.arange(3)).reshape(4000, -1); S = f(a.values[i], z.values[i]); O[f"{n}, reward for risk gained by sizing"] = dict(value=float(f(a.values, z.values)), se=float(S.std()), before=float(a.mean() / a.std() * 12 ** .5), big_profit_kept=float((x.y * x.m_)[x.y >= x.y.quantile(.9)].sum() / x.m_.mean() / x.y[x.y >= x.y.quantile(.9)].sum()))
    return O
def P(): T = pd.read_parquet(P0); return T
def home(): run("BIGWIN-HOME", P(), entries_own(), lambda tr: clf(tr, PRICE), lambda p, s: np.where(p > np.quantile(s, 2 / 3), 1.5, np.where(p < np.quantile(s, 1 / 3), .75, 1.)), dict(btc=2019, gold=2012))
def rev1size(): run("REV1-SIZE", P(), entries_own(), lambda tr: rid(tr, PRICE), lambda p, s: .5 + np.searchsorted(np.sort(s), p) / len(s), dict(btc=2019, gold=2012))
def coinmodel():
    ix = pd.date_range("2002-01-01", END - D); on = lambda s, lag, lim=None: (lambda q: q[~q.index.duplicated(keep="last")].reindex(ix).ffill(limit=lim))(s.set_axis(s.index + lag * D)); fred = lambda i: pd.to_numeric(pd.read_csv(f"{MY}/fred_{i}.csv", index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna(); liq = np.log(on(fred("WALCL"), 2) / 1000 - on(fred("WTREGEN"), 2) / 1000 - on(fred("RRPONTSYD"), 1).fillna(0)).diff(91); y2 = on(fred("DGS2"), 1); d = pd.read_parquet(f"{MY}/cm.parquet"); d = d[d.d < END]; g = lambda s: np.log(s.where(s > 0).rolling(30, min_periods=20).mean() / s.where(s > 0).rolling(365, min_periods=200).mean()); N = {}
    for c, q in d.groupby("coin"): q = q.groupby("d")[["CapMVRVCur", "AdrActCnt", "HashRate"]].max(); q = q.reindex(pd.date_range(q.index.min(), q.index.max())); N[c] = pd.DataFrame(dict(mv=on(np.log(q.CapMVRVCur.where(q.CapMVRVCur > 0)), 2, 7), ad=on(g(q.AdrActCnt), 2, 7), ha=on(g(q.HashRate), 2, 7)))
    B = N["btc"]; T = P(); T = T[T.kind == "coin"].copy(); base = pd.DataFrame(dict(btc_mvrv=B.mv, hashrate=B.ha, easing=-(y2 - y2.shift(182)), liquidity=liq)); T = T.join(base, on="t0"); T["own_mvrv"], T["addresses"] = np.nan, np.nan
    for m, i in T.groupby("m").groups.items():
        c = m.split("USDT")[0].lower()
        if c in N: q = N[c].reindex(T.t0[i]); T.loc[i, "own_mvrv"] = q.mv.values; T.loc[i, "addresses"] = q.ad.values
    e = entries_own()["btc"].index; own = base.reindex(e); own["own_mvrv"] = np.nan; own["addresses"] = B.ad.reindex(e).values; C = "btc_mvrv own_mvrv addresses hashrate easing liquidity".split(); print(T[C].notna().mean().round(2).to_dict())
    def mk(tr): f = rid(tr, C, tail=True); q = f(tr); a, s = q.mean(), q.std() + 1e-12; return lambda z: (f(z) - a) / s
    run("BIGWIN-BTC", T, dict(btc=own), mk, lambda p, s: np.clip(1 + .5 * p, 0, 2), dict(btc=2019))
def check():
    """Is the payoff link on funds and futures real? Without the lira and the price indexes (which nobody can buy at the close), inside a market, inside a month, and trained on other markets only."""
    T = P(); T = T[T.kind == "other"]; idx = T.m.str.startswith("^") | T.m.isin(["USDTRY=X", "DX-Y.NYB"]); O = {}
    def walk(T, make, folds=False):
        L = []; names = sorted(T.m.unique()); fo = T.m.map({m: i % 2 for i, m in enumerate(names)})
        for y in range(2005, 2026):
            Y0 = pd.Timestamp(f"{y}-01-01")
            for h in ((0, 1) if folds else (None,)):
                tr = T[(T.t1 < Y0) & ((fo != h) if folds else True)]; te = T[(T.t0 >= Y0) & (T.t0 < Y0 + pd.DateOffset(years=1)) & ((fo == h) if folds else True)].copy()
                if not len(te): continue
                f = make(tr); te["rk"] = np.searchsorted(np.sort(f(tr)), f(te)) / len(tr); L.append(te)
        return pd.concat(L)
    def score(te, tr_=None):
        q = te.t0.dt.to_period("Q").astype(str); R = {}; y = te.y.clip(-6, 6)
        for n, dy in (("plain", y), ("inside a market", y - y.groupby(te.m).transform("mean")), ("inside a month", y - y.groupby(te.t0.dt.to_period("M")).transform("mean"))):
            hi, lo = te.rk > 2 / 3, te.rk <= 1 / 3; v = dy[hi].mean() - dy[lo].mean(); inf = (dy - dy[hi].mean()) * hi / hi.sum() - (dy - dy[lo].mean()) * lo / lo.sum(); s = float(np.sqrt((inf.groupby(q).sum() ** 2).sum())); R[n] = [round(float(v), 4), round(s, 4)]
        return dict(trades=len(te), **R)
    for nm, mk in (("chance of a big winner", lambda tr: clf(tr, PRICE)), ("expected result", lambda tr: rid(tr, PRICE))):
        O[nm] = {"all": score(walk(T, mk)), "tradable only": score(walk(T[~idx], mk)), "tradable only, trained on the other half of the markets": score(walk(T[~idx], mk, True)), "price indexes only": score(walk(T[idx], mk))}
        for k, v in O[nm].items(): print(nm, "|", k, v, flush=True)
    dump("winners_check", O)
def ownrank():
    """Does the score rank Bitcoin's and gold's own 30-day-trend trades, as the old study asked?"""
    T = P(); G = pd.read_parquet(f"{MY}/group.parquet"); bb = btc(); g = full(yahoo()["GLD"].c); spx = full(yahoo(("other", "bench", "gold", "gold_like"))["SPY"].c); O = {}
    for a, k, c, bn, cost, y0 in (("btc", "coin", bb, bb, .001, 2019), ("gold", "other", g, spx, .0005, 2006)):
        X = pd.DataFrame(trades(c, None, bn, a, k, cost)); X["group"] = G[k].reindex(X.t0).values
        for nm, mk in (("chance of a big winner", lambda tr: clf(tr, PRICE)), ("expected result", lambda tr: rid(tr, PRICE))):
            L = []
            for y in range(y0, 2026):
                q = X[X.t0.dt.year == y].copy(); tr = T[(T.kind == k) & (T.t1 < f"{y}-01-01")]
                if len(q): q["p"] = mk(tr)(q); L.append(q)
            q = pd.concat(L); n = len(q); r = st.spearmanr(q.p, q.y)[0]; big = q.y >= q.y.quantile(.9); O[f"{a}, {nm}"] = dict(trades=n, rank_link=float(r), se=(1 / (n - 1)) ** .5, big_winner_auc=float(auc(big, q.p)))
    print(O); dump("winners_own", O)
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
