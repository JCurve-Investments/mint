"""Coin panel entries. usage: panel.py mom losers liq fresh network"""
from core import *
BAD = "USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI|USD1|XAUT|USTC|SUSD|USDE"
def joined():
    """Closes, turnover and funding: Binance spot to August 2020 (dead coins included), perpetuals with funding from September 2020. Returns are joined, not prices."""
    A = pd.read_parquet(f"{MY}/coins.parquet"); P = pd.read_parquet(f"{MY}/perp.parquet"); A = A[~A.s.str.contains(BAD)]; P = P[~P.s.str.contains(BAD)].drop_duplicates(["s", "date"]); pv = lambda X, v: X.pivot(index="date", columns="s", values=v).asfreq("D"); cut = pd.Timestamp("2020-09-01"); C, V = pv(A, "c"), pv(A, "qv"); c, v = pv(P, "c"), pv(P, "qv"); f = pd.read_parquet(f"{MY}/funding.parquet"); f["date"] = (pd.to_datetime(f.t, unit="s") - pd.Timedelta(seconds=60)).dt.normalize(); F = f.groupby(["date", "s"]).f.sum().unstack(); col = C.columns.union(c.columns); ix = pd.date_range("2017-08-17", END - D); C, V, c, v, F = (x.reindex(index=ix, columns=col) for x in (C, V, c, v, F)); k = np.repeat(np.asarray(ix >= cut)[:, None], len(col), axis=1); R = C.pct_change(fill_method=None).where(~k, c.pct_change(fill_method=None)); Q = V.where(~k, v); has = C.notna().where(~k, c.notna()).astype(bool); F = F.where(k, 0).fillna(0); return R.clip(-.95, 5), Q, has, F
def legs(score, vol, Q, has, n, frac, weekly, late=0):
    u = Q.rolling(30, min_periods=20).median().rank(axis=1, ascending=False) <= n; r = score.where(u & has).rank(axis=1, pct=True); g = lambda k: (lambda w: w.div(w.sum(axis=1), axis=0).fillna(0))(k.astype(float) / vol if vol is not None else k.astype(float)); W = .5 * g(r > 1 - frac) - .5 * g(r <= frac); W = W.mul(((W > 0).any(axis=1) & (W < 0).any(axis=1)).astype(float), axis=0)
    if weekly: W = W[W.index.dayofweek == 6].reindex(W.index).ffill().fillna(0)
    return W.shift(1 + late).fillna(0)
def pnl(H, R, F, cm=1.): return (H * R.fillna(0)).sum(axis=1) - (H * F).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .0015 * cm
def mom():
    R, Q, has, F = joined(); l = np.log1p(R.fillna(0)).cumsum().where(has); v = R.rolling(60, min_periods=28).std()
    def f(k=28, n=50, vs=True, late=0, cm=1.): return pnl(legs(l - l.shift(k), v if vs else None, Q, has, n, .2, True, late), R, F, cm)["2018-01-01":]
    x = f(); stream("COIN-MOMENTUM", x, f(cm=2), f(late=1), neighbours=near({"14 days": f(14), "56 days": f(56), "30 coins": f(n=30), "100 coins": f(n=100), "equal money, as registered": f(vs=False), "before costs": f(cm=0)}), spot_2018_2020=alone(x[:"2020-08-31"]), perpetuals_2020_2025=alone(x["2020-09-01":]), registered_form_same_years=sboot(f(vs=False)["2020-09-01":]))
def losers():
    R, Q, has, F = joined(); l = np.log1p(R.fillna(0)).cumsum().where(has)
    def f(k=1, n=50, fr=.1, wk=False, late=0, cm=1.): return pnl(legs(-(l - l.shift(k)), None, Q, has, n, fr, wk, late), R, F, cm)["2018-01-01":]
    x = f(); stream("COIN-LOSERS", x, f(cm=2), f(late=1), neighbours=near({"2 days": f(2), "top and bottom fifth": f(fr=.2), "one week, traded weekly": f(7, fr=.2, wk=True), "before costs": f(cm=0)}), before_costs_alone=alone(f(cm=0)), spot_2018_2020=alone(x[:"2020-08-31"]), perpetuals_2020_2025=alone(x["2020-09-01":]))
def network():
    R, Q, has, F = joined(); d = pd.read_parquet(f"{MY}/cm.parquet"); d = d[d.d < END]; ix = R.index; g = d.groupby(["d", "coin"])[["CapMVRVCur", "AdrActCnt"]].max().unstack(); mv = np.log(g.CapMVRVCur.where(g.CapMVRVCur > 0)); a = g.AdrActCnt.where(g.AdrActCnt > 0); ad = np.log(a.rolling(30, min_periods=20).mean() / a.rolling(365, min_periods=200).mean()); ren = lambda x: (lambda y: y.loc[:, y.columns.isin(R.columns)])(x.set_axis([c.upper() + "USDT" for c in x.columns], axis=1)).reindex(ix).shift(2).reindex(columns=R.columns); mv, ad = ren(mv), ren(ad); has2 = has & mv.notna() & ad.notna(); z = lambda x: (lambda q: q.sub(q.mean(axis=1), axis=0).div(q.std(axis=1), axis=0))(x.where(has2 & (Q.rolling(30, min_periods=20).median() > 5e6))); s = -z(mv) + z(ad); v = R.rolling(60, min_periods=28).std()
    def f(score=s, fr=1 / 3, late=0, cm=1.): return pnl(legs(score, v, Q.where(has2), has2, 60, fr, True, late), R, F, cm)["2018-06-01":]
    l = np.log1p(R.fillna(0)).cumsum(); on = (l > l.shift(30)) & has2; ent = on & ~on.shift(1, fill_value=False); y = (l.shift(-31) - l.shift(-1)) / (v * 30 ** .5); L = []
    for nm, q in (("all", s), ("cheap", -z(mv)), ("addresses", z(ad))): e = pd.DataFrame(dict(x=q.where(ent & s.notna()).stack(), y=y.stack())).dropna(); L.append((nm, e))
    def link(e): t = e.index.get_level_values(0).to_period("M"); w = e - e.groupby(t).transform("mean"); r = lambda q: (q.rank() - q.rank().mean()) / q.rank().std(); return (r(w.x) * r(w.y)).values, t
    q, t = link(L[0][1]); F_ = tstat(q, t); yr = t.year; per = [dict(name=n, **(lambda a: dict(value=a["mean"], se=a["se"], n=a["n"]))(tstat(q[k], t[k]))) for n, k in (("2018-20", yr <= 2020), ("2021-22", (yr >= 2021) & (yr <= 2022)), ("2023-25", yr >= 2023))]; x = f()
    stream("BIGWIN-COINS", x, f(cm=2), f(late=1), forecast=dict(link=F_["mean"], se=F_["se"], p=F_["p"], n=F_["n"], months=F_["periods"], unit="rank link with the next 30 days, coins compared within the month, at trend entries", periods=per, each_clue={nm: tstat(*link(e))["mean"] for nm, e in L}), coins=int(s.notna().any().sum()), average_coins_a_day=float(s.notna().sum(axis=1)["2018-06":].mean()), neighbours=near({"cheap only": f(-z(mv)), "addresses only": f(z(ad)), "best and worst fifth": f(fr=.2), "before costs": f(cm=0)}))
    print(F_, per)
def book_events(E, hold, cap=.1):
    """Trades with h0 (hour of entry) and r (net result) to a daily stream: each trade gets a tenth of the money, scaled down when more than ten are open; booked on the day of exit."""
    E = E.sort_values("h0"); n = np.searchsorted(E.h0.values, E.h0.values, "right") - np.searchsorted(E.h0.values, E.h0.values - hold, "right"); w = np.minimum(cap, 1 / np.maximum(n, 1)); d = pd.to_datetime((E.h0 + hold).values * 3600, unit="s").normalize(); s = pd.Series(E.r.values * w, d).groupby(level=0).sum(); return s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0)
def grid(f, col): d = pd.read_parquet(f); d = d.drop_duplicates(["s", "h"]); h = np.arange(d.h.min(), d.h.max() + 1); return {c: d.pivot(index="h", columns="s", values=c).reindex(h) for c in col}
def liq():
    G = grid(f"{MY}/liq_px.parquet", ["o", "c"]); o, c = G["o"], G["c"]; q = pd.read_parquet(f"{MY}/liq.parquet"); S = {k: q[q.side == k].pivot_table(index="h", columns="s", values="n", aggfunc="sum") for k in ("SELL", "BUY")}; a, z = q.h.min(), q.h.max(); ix = np.arange(a, z + 1); day0 = q.groupby([q.h // 24]).n.sum(); col = [x for x in o.columns if x in S["SELL"]]; r = np.log(c).diff(); O = {}
    def ev(top=.01, hold=24, late=0, cm=1.):
        L = []
        for side, sgn in (("SELL", 1), ("BUY", -1)):                         # forced selling: buy; forced buying: sell
            x = S[side].reindex(index=ix, columns=col).fillna(0); rk = x.rolling(720, min_periods=480).quantile(1 - top).shift(1); hit = (x > rk) & (x > 0) & (np.sign(r.reindex(ix)[col]) == -sgn); last = {}
            for h, s in hit.stack()[lambda v: v].index:
                if h - last.get(s, -999) < hold: continue
                last[s] = h; e, u = h + 1 + late, h + 1 + late + hold
                if u not in o.index: continue
                p0, p1 = o.at[e, s], o.at[u, s]; L.append((e, s, sgn, sgn * (p1 / p0 - 1) - (2 * (.001 if s == "BTC" else .0015) + .0) * cm, sgn * (p1 / p0 - 1), x.at[h, s]))
        return pd.DataFrame(L, columns=["h0", "s", "side", "r", "g", "n"]).dropna()
    E = ev(); wk = lambda E: (E.h0 // 168).values; F = tstat(100 * E.g.values, wk(E)); parts = {n: tstat(100 * E.g[k].values, wk(E[k])) for n, k in (("after forced selling", E.side > 0), ("after forced buying", E.side < 0), ("Bitcoin alone", E.s == "BTC"))}; per = [dict(name=n, **(lambda a: dict(value=a["mean"], se=a["se"], n=a["n"]))(tstat(100 * E.g[k].values, wk(E[k])))) for n, k in (("June 2023 to Feb 2024", pd.to_datetime(E.h0 * 3600, unit="s") < "2024-03"), ("March to Oct 2024", pd.to_datetime(E.h0 * 3600, unit="s") >= "2024-03"))]; mk = o.mean(axis=1); b_ = book_events
    # rival reason: the bounce is the whole market's; same trades at random hours
    g = np.random.default_rng(1); rnd = [np.nanmean(E.side.values * (o.to_numpy()[np.clip(E.h0.values.astype(int) + int(k) + 24 - o.index[0], 0, len(o) - 1), np.array([o.columns.get_loc(s) for s in E.s], int)] / o.to_numpy()[np.clip(E.h0.values.astype(int) + int(k) - o.index[0], 0, len(o) - 1), np.array([o.columns.get_loc(s) for s in E.s], int)] - 1)) for k in g.integers(100, 1200, 200)]
    f = lambda hold=24, **k: book_events(ev(hold=hold, **k), hold); stream("LIQUIDATION", f(), f(cm=2), f(late=1), forecast=dict(link=F["mean"], se=F["se"], p=F["p"], n=F["n"], weeks=F["periods"], unit="% a trade before costs, against the forced side", periods=per, parts=parts, same_trades_at_random_hours_pct=[100 * float(np.mean(rnd)), 100 * float(np.std(rnd))]), neighbours=near({"4 h": f(4), "72 h": f(72), "top 0.5%": f(top=.005), "top 2%": f(top=.02), "before costs": f(cm=0)}), poker=b.expected_value(E.r), poker_4h=b.expected_value(ev(hold=4).r), poker_72h=b.expected_value(ev(hold=72).r)); print(F, parts, per, np.mean(rnd), b.expected_value(ev(hold=4).r))
def fresh():
    G = grid(f"{MY}/h1.parquet", ["o", "hi", "lo", "c", "v", "tb"]); o, c, v, tb = G["o"], G["c"], G["v"], G["tb"]; oi = pd.read_parquet(f"{MY}/oi.parquet"); oi["h"] = (pd.to_datetime(oi.t) - pd.Timestamp(0)) // pd.Timedelta(hours=1); oi = oi.drop_duplicates(["s", "h"]).pivot(index="h", columns="s", values="oi").reindex(index=o.index, columns=o.columns); oi = oi.where(oi > 0); u = pd.read_parquet(f"{MY}/uni.parquet"); u = u[u["rank"] > 40]; t = pd.to_datetime(o.index * 3600, unit="s"); IN = pd.DataFrame(False, o.index, o.columns)
    for r in u.itertuples():
        if r.s in IN: IN.loc[(t >= r.q0) & (t < r.q0 + pd.DateOffset(months=3)), r.s] = True
    ret = np.log(c).diff(); rb = ret.BTCUSDT; m = lambda x: x.rolling(720, min_periods=500); beta = (m(ret.mul(rb, axis=0)).mean() - m(ret).mean().mul(m(rb).mean(), axis=0)).div(m(rb).var(), axis=0).shift(1).clip(0, 3); x = ret - beta.mul(rb, axis=0); sg = np.sqrt((x ** 2).rolling(720, min_periods=500).mean()).shift(1); z = x / sg; relv = np.log(v / v.groupby(o.index % 24).transform(lambda q: q.rolling(30, min_periods=20).median().shift(1))); im = 2 * tb / v - 1; imz = (im - m(im).mean().shift(1)) / m(im).std().shift(1); doi = np.log(oi.shift(-1)) - np.log(oi); dq = doi.rolling(720, min_periods=400).rank(pct=True); s = np.sign(z)
    # the open interest stamped at the next full hour is the value at the end of the hour of the move: known when the trade starts, one hour bar later
    print("coin hours", int(IN.values.sum()), "with open interest", int((IN & dq.notna()).values.sum()), "coins", int(IN.any().sum()))
    def ev(kind, zt=3., hold=24, late=0, cm=1., hedge=True, maker=False, only=0, relcut=1., oicut=.05):
        k = IN & (z.abs() >= zt); k &= ((dq <= oicut) & (imz * s > 0)) if kind == "forced" else (relv < relcut) if kind == "thin" else k; k = k & (s == only) if only else k; L = []; last = {}
        for h, n in k.stack()[lambda q: q].index:
            if h - last.get(n, -999) < max(hold, 24) + 2: continue
            last[n] = h; e, y = h + 1 + late, h + 1 + late + hold
            if y not in o.index: continue
            p0, p1 = o.at[e, n], o.at[y, n]; side = -s.at[h, n]; be = beta.at[h, n] if hedge else 0.
            if not np.isfinite(p0): continue
            p1 = p1 if np.isfinite(p1) else c[n].loc[:y].dropna().iloc[-1]; cost = 2 * .0015 + 2 * be * .001
            if maker:                                                          # resting order at the close of the move; filled if the next hour trades through it
                p0 = c.at[h, n]; ok = (G["lo"].at[e, n] < p0 * .9998) if side > 0 else (G["hi"].at[e, n] > p0 * 1.0002)
                if not ok: continue
                cost = .0002 + .0005
            g = side * (p1 / p0 - 1) - side * be * (o.at[y, "BTCUSDT"] / o.at[e, "BTCUSDT"] - 1); L.append((e, n, side, g - cost * cm, g, z.at[h, n], g / (sg.at[h, n] * hold ** .5)))
        return pd.DataFrame(L, columns=["h0", "s", "side", "r", "g", "z", "u"])
    T_ = lambda E: pd.to_datetime(E.h0 * 3600, unit="s"); wk = lambda E: (E.h0 // 168).values
    def rec(code, kw, nb, extra=None):
        E = ev(**kw); hold = kw.get("hold", 24); F = tstat(100 * E.g.values, wk(E)); net = tstat(100 * E.r.values, wk(E)); U = tstat(E.u.clip(-6, 6).values, wk(E)); per = [dict(name=n, **(lambda a: dict(value=a["mean"], se=a["se"], n=a["n"]))(tstat(100 * E.g[k].values, wk(E[k])))) for n, k in (("2022", T_(E) < "2023"), ("2023", (T_(E) >= "2023") & (T_(E) < "2024")), ("2024-25", T_(E) >= "2024"))]; f = lambda **k: (lambda q: book_events(ev(**q), q.get("hold", 24)))({**kw, **k}); pk = {n: (lambda q: dict(b.expected_value(q.r), gross_pct=100 * float(q.g.mean()), week_error=tstat(100 * q.r.values, wk(q))["se"]))(ev(**{**kw, **k})) for n, k in nb.items()}
        ctl = tstat(100 * ev(**{**kw, "kind": "any"}).g.values, wk(ev(**{**kw, "kind": "any"}))); stream(code, f(), f(cm=2), f(late=1), forecast=dict(link=F["mean"], se=F["se"], p=F["p"], n=F["n"], weeks=F["periods"], unit="% a trade before costs", in_normal_moves=U, periods=per, same_size_moves_of_any_kind=ctl), net_pct_a_trade=net, neighbours=near({n: f(**k) for n, k in nb.items()}), poker=b.expected_value(E.r), poker_of_versions=pk, coins=int(E.s.nunique())); print(code, "gross", F, "net", net, "normal moves", U, "any", ctl, per, {k: (round(v["ev_pct"], 2), round(v["week_error"], 2), v["trades"]) for k, v in pk.items()}, flush=True)
    rec("MI1-CAUSE-FORCED", dict(kind="forced"), {"4 h": dict(hold=4), "72 h": dict(hold=72), "2.5 sigma": dict(zt=2.5), "4 sigma": dict(zt=4.), "not hedged": dict(hedge=False), "resting orders, not hedged": dict(hedge=False, maker=True), "after rises only": dict(only=1)})
    rec("MI1-LEAD-FALLS", dict(kind="forced", only=-1, hold=4, hedge=False), {"1 h": dict(hold=1), "8 h": dict(hold=8), "24 h": dict(hold=24), "4 sigma": dict(zt=4.), "hedged": dict(hedge=True), "resting orders": dict(maker=True)})
    rec("MI1-LEAD-5SIGMA", dict(kind="thin", zt=5.), {"4 sigma": dict(zt=4.), "6 sigma": dict(zt=6.), "4 h": dict(hold=4), "thinner volume (0.7)": dict(relcut=.7), "not hedged": dict(hedge=False), "resting orders, not hedged": dict(hedge=False, maker=True)})
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
