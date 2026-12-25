"""Funding entries on Bitcoin and on many coins. usage: carry.py btc coins xfund dated one"""
from mc import *
import importlib.util
sp = importlib.util.spec_from_file_location("carry2", "/tmp/work/micro/src/research/hybrid/carry/carry2.py"); C2 = importlib.util.module_from_spec(sp); sp.loader.exec_module(C2); C2.STORE = "/home/user/wt/ll06yn/research/timemachine/data/store"
S0 = pd.Timestamp("2020-07-01"); DAYS = pd.DatetimeIndex(C2.DAYS); DATA = C2.load(); FUND = pd.Series(DATA[4], DAYS).fillna(0); BASIS = (pd.Series(C2.ffill(DATA[0]), DAYS).pct_change() - pd.Series(C2.ffill(DATA[1]), DAYS).pct_change()).fillna(0); tb = TB.reindex(DAYS).ffill(); sun = pd.Series(DAYS.dayofweek == 6, DAYS); A = M.best[S0:]
def mine(f): return (.75 * FUND * f - .01 / 365)[S0:]
def base(f): return A + .5 * (mine(f) - mine(LOW))
def park(f, cm=1., late=0, eq=False, look=7):
    """Weekly choice between funding (share f received) and T-bills on the same 75% of the money. eq: compare funding with T-bills on the 75% (like for like)."""
    fb = FUND * f; r7 = fb.rolling(look).mean() * 365; on = ((r7 if eq else .75 * r7) > tb * 365).astype(float).where(sun).ffill().fillna(0); h = on.shift(1 + late).fillna(0); return (h * (.75 * (fb + BASIS) - .01 / 365) + (1 - h) * .75 * tb - h.diff().abs().fillna(0) * .75 * .0015 * cm)[S0:], h[S0:]
def btc():
    y = lambda s: {int(k): round(36500 * float(v), 2) for k, v in s.groupby(s.index.year).mean().items()}; O = dict(funding_paid_by_year=y(FUND["2020":]), funding_paid_mean_since_july_2020=36500 * FUND[S0:].mean(), cut_gives=36500 * LOW * FUND[S0:].mean(), tbills_by_year=y(tb["2020":]), last_12_months=36500 * FUND["2024-07-01":].mean(), last_6_months=36500 * FUND["2025-01-01":].mean())
    G = {}
    for f in (LOW, .5, .6, .7, .8, .9, 1.):
        x, h = park(f); B = base(f); n = B + .5 * (x - mine(f)); z = b.gain(B, n); G[round(f, 3)] = dict(z, x2=b.gain(B, B + .5 * (park(f, 2.)[0] - mine(f)))["gain"], late=b.gain(B, B + .5 * (park(f, late=1)[0] - mine(f)))["gain"], like_for_like=b.gain(B, B + .5 * (park(f, eq=True)[0] - mine(f)))["gain"], held=float(h.mean()))
    O["park_by_share_received"] = G; f = LOW; x, h = park(f); new = A + .5 * (x - mine(f)); r = b.evaluate(new, x2=A + .5 * (park(f, 2.)[0] - mine(f)), late=A + .5 * (park(f, late=1)[0] - mine(f)), start=S0, capital=.375); r["gross_pp"] = b.gain(A, A + .5 * (park(f, 0.)[0] - mine(f)))["gain"]; O["own"] = r; acct("FUNDING-PARK", new)
    # by how good funding was: years as units
    d = 100 * (park(1.)[0] - mine(1.)); O["park_minus_hold_paid_by_year_pct_of_sleeve"] = {int(k): round(float(v), 2) for k, v in d.groupby(d.index.year).sum().items()}; save("park_btc", O)
    # K1K4, K2, K5: T-bills treated alike (left out of both, then given to both)
    def sleeve(f=1., cut_basis=True, **k):
        D_ = list(DATA); D_[4] = DATA[4] * f; s_ = C2.ffill(DATA[0]); D_[2] = {n: (lambda q: s_ * (1 + (f if cut_basis else 1.) * (q / s_ - 1)))(pd.Series(v).ffill(limit=5).values) for n, v in DATA[2].items()}; r = C2.simulate(tuple(D_), **k); ix = pd.DatetimeIndex([q["date"] for q in r]); return pd.Series([q["ret"] for q in r], ix), pd.Series([q["in_trade"] for q in r], ix).astype(float)
    P = {}
    for nm, kw in {"TM-CARRY": {}, "C1": dict(c1=True), "C4": dict(c4=True), "K1K4": dict(c1=True, c4=True), "K5": dict(c1=True, c2=True, c4=True), "K2": dict(c1=True, c2=True)}.items():
        for f in (LOW, 1.):
            for cm in (0., 1., 2.): x, on = sleeve(f, cost_mult=cm, **kw); P[nm, round(f, 2), cm] = x, x + (1 - on) * .75 * tb.reindex(x.index), on
    Q = {}
    for f in (LOW, 1.):
        k = round(f, 2); B = base(f); u = lambda nm, cm=1., j=0: P[nm, k, cm][j]; g = lambda new, old: (lambda z: {q: z[q] for q in ("gain", "se", "lo", "hi", "p")})(b.gain(B + .5 * (old - mine(f)), B + .5 * (new - mine(f))))
        for nm in ("K1K4", "C1", "C4", "K5"):
            for j, t in ((0, "no_tbills"), (1, "tbills_both")): Q[f"{nm} against original, share {k}, {t}"] = dict(g(u(nm, 1., j), u("TM-CARRY", 1., j)), x2=g(u(nm, 2., j), u("TM-CARRY", 2., j))["gain"])
            Q[f"{nm} against MINT always on, share {k}, tbills alike"] = dict(g(u(nm, 1., 1), mine(f)), x2=g(u(nm, 2., 1), mine(f))["gain"], gross=g(u(nm, 0., 1), mine(f))["gain"], in_trade=float(u(nm, 1., 2).mean()))
        Q[f"K2 part (C1+C2 against C1), share {k}"] = dict(g(u("K2"), u("C1")), x2=g(u("K2", 2.), u("C1", 2.))["gain"], gross=g(u("K2", 0.), u("C1", 0.))["gain"]); Q[f"TM-CARRY against MINT always on, share {k}, tbills alike"] = dict(g(u("TM-CARRY", 1., 1), mine(f)), x2=g(u("TM-CARRY", 2., 1), mine(f))["gain"])
    save("carry_btc_versions", Q); k = round(LOW, 2)
    for code, nm in (("CARRY-K1K4", "K1K4"), ("CARRY-K5", "K5"), ("TM-CARRY", "TM-CARRY")):
        f_ = lambda cm: A + .5 * (P[nm, k, cm][1] - mine(LOW)); r = b.evaluate(f_(1.), x2=f_(2.), start=S0, capital=.375); r["gross_pp"] = b.gain(A, f_(0.))["gain"]; acct(code, f_(1.)); save(f"own_{code}", r)
    f_ = lambda cm: A + .5 * (P["K2", k, cm][0] - P["C1", k, cm][0]); r = b.evaluate(f_(1.), x2=f_(2.), start=S0, capital=.375); r["gross_pp"] = b.gain(A, f_(0.))["gain"]; acct("CARRY-K2", f_(1.)); save("own_CARRY-K2", r)
    # carry above T-bills as it stands in MINT, by share received and by year
    C = {}
    for f in (LOW, .5, .6, .7, .8, 1.): e = (.75 * (FUND * f + BASIS) - .01 / 365 - .75 * tb)[S0:]; C[round(f, 2)] = dict(boot(e), by_year={int(q): round(100 * float(v.sum()), 2) for q, v in e.groupby(e.index.year)}, against_same_money_in_tbills=b.gain(A + .5 * (.75 * tb[S0:] - mine(LOW)), A + .5 * (mine(f) - mine(LOW))))
    save("carry_above_tbills", C)
def world():
    """Daily hedged return of each coin (spot bought, perpetual sold): funding and price gap apart. Universe: first 50 perpetuals by turnover of the past 30 days, dead ones included."""
    P = pd.read_parquet(f"{RAW}/income/perp.parquet"); P = P[~P.s.str.contains(BAD)].drop_duplicates(["s", "date"]); A_ = pd.read_parquet(f"{RAW}/income/coins.parquet"); A_ = A_[~A_.s.str.contains(BAD)].drop_duplicates(["s", "date"]); ix = pd.date_range("2020-01-01", END - D); pv = lambda X, v: X.pivot(index="date", columns="s", values=v).reindex(ix); p, q, s, sq = pv(P, "c"), pv(P, "qv"), pv(A_, "c"), pv(A_, "qv"); col = p.columns.intersection(s.columns); p, q, s, sq = p[col], q[col], s[col], sq[col]; f = pd.read_parquet(f"{RAW}/income/funding.parquet"); f["d"] = (pd.to_datetime(f.t, unit="s") - pd.Timedelta(seconds=60)).dt.normalize(); F = f.groupby(["d", "s"]).f.sum().unstack().reindex(index=ix, columns=col); gap = (p / s - 1); ok = gap.abs() < .05; bas = (s.pct_change(fill_method=None) - p.pct_change(fill_method=None)).where(ok & ok.shift(1)); top = (q.rolling(30, min_periods=20).median().shift(1).rank(axis=1, ascending=False) <= 50) & (sq.rolling(30, min_periods=20).median().shift(1) > 1e6); return F, bas, top & F.notna() & ok.shift(1).fillna(False)
def rules(F, bas, ok, cost, cm=1., look=7, late=0):
    """Per market: share of notional held (0/1) by rule, daily. All decided on data to the day before. cost: both legs, one way."""
    t = TB.reindex(F.index).ffill(); f7 = F.rolling(look, min_periods=5).mean() * 365; fh = F.ewm(halflife=7, min_periods=5).mean() * 365; su = pd.Series(F.index.dayofweek == 6, F.index)
    def hyst(I, O_):
        i, o = I.values, O_.values; s = np.zeros(i.shape); c = np.zeros(i.shape[1])
        for k in range(len(i)): c = np.where(c > 0, np.where(o[k], 0., 1.), np.where(i[k], 1., 0.)); s[k] = c
        return pd.DataFrame(s, F.index, F.columns)
    rt = 2 * cost; pk = (f7.mul(.75).gt(365 * t, axis=0)).astype(float).where(su, axis=0).ffill().fillna(0); W = dict(always=pd.DataFrame(1., F.index, F.columns), original=hyst(f7 > .05, ~(f7 > 0)), switch_less=hyst(fh * 60 / 365 > rt, fh * 30 / 365 < -rt / 2), park=pk); return {k: (w.shift(1 + late).fillna(0) * ok) for k, w in W.items()}
def book(w, F, bas, ok, cost, cm, bills=True):
    """Equal weight over the markets available that day; per unit of notional; idle notional in T-bills on both sides. Leaving the universe costs a sale too."""
    n = ok.sum(axis=1).replace(0, np.nan); t = TB.reindex(F.index).ffill(); r = (w * (F.fillna(0) + bas.fillna(0))).sum(axis=1) / n - w.diff().abs().sum(axis=1) / n * cost * cm; return (r + (t * (1 - w.sum(axis=1) / n) if bills else 0)).where(n >= 1)
def panel(F, bas, ok, cost, nm, s0="2020-07-01"):
    O = {}; W = rules(F, bas, ok, cost); X = {k: {cm: book(w, F, bas, ok, cost, cm)[s0:].dropna() for cm in (0., 1., 2.)} for k, w in W.items()}; t = TB.reindex(F.index).ffill()[s0:]; yr = lambda x: {int(k): round(100 * float(v), 2) for k, v in x.groupby(x.index.year).sum().items()}
    for k in ("always", "original", "switch_less", "park"): e = {cm: X[k][cm] - t.reindex(X[k][cm].index) for cm in X[k]}; O[k + " above T-bills"] = dict(boot(e[1.]), gross=boot(e[0.])["value"], x2=boot(e[2.])["value"], since_2022=boot(e[1.]["2022":]), risk_pct=float(100 * e[1.].std() * 365 ** .5), sr=res.sr(e[1.]), by_year=yr(e[1.]), held=float((W[k].sum(axis=1) / ok.sum(axis=1))[s0:].mean()))
    for a, c in (("park", "always"), ("switch_less", "original"), ("switch_less", "always"), ("park", "original")): d = {cm: X[a][cm] - X[c][cm] for cm in X[a]}; O[f"{a} minus {c}"] = dict(boot(d[1.]), gross=boot(d[0.])["value"], x2=boot(d[2.])["value"], since_2022=boot(d[1.]["2022":]), by_year=yr(d[1.]))
    O["markets"] = int(ok.any().sum()); O["average_a_day"] = float(ok[s0:].sum(axis=1).mean()); O["funding_by_year"] = {int(k): round(36500 * float(v), 2) for k, v in F.where(ok).mean(axis=1).groupby(F.index.year).mean().items()}; save(f"panel_{nm}", O); return X, W
def cmf():
    f = pd.read_parquet(f"{N_}/cm_funding.parquet"); f = f[f.t < END.value // 10**9]; f["d"] = (pd.to_datetime(f.t, unit="s") - pd.Timedelta(seconds=60)).dt.normalize(); return f[f.s != "BTCUSD_PERP"].groupby(["d", "s"]).f.sum().unstack().reindex(pd.date_range("2020-07-01", END - D)), f[f.s == "BTCUSD_PERP"].groupby("d").f.sum()
def deri():
    d = pd.read_parquet(f"{N_}/deribit.parquet"); d = d[d.t <= END.value // 10**9]; d["d"] = pd.to_datetime(d.t - 60, unit="s").dt.normalize(); g = d.groupby(["d", "s"]).f.agg(["sum", "size"]); return g["sum"].where(g["size"] >= 20).unstack().reindex(pd.date_range("2019-05-01", END - D))
def coins():
    F, bas, ok = world(); o = ok.copy(); o["BTCUSDT"] = False; X, W = panel(F, bas, o, .003, "coins50"); acct("x_coins_tm", X["original"][1.]); C, cb = cmf(); C = C["2020-07-01":]; panel(C, C * 0, C.notna(), .003, "cm", "2020-08-15"); E = deri(); e = E[["ETH"]]; panel(e, e * 0, e.notna(), .003, "deribit_eth", "2019-06-01"); d = E[["BTC"]]; panel(d, d * 0, d.notna(), .002, "deribit_btc", "2019-06-01"); y = lambda s: {int(k): round(36500 * float(v), 2) for k, v in s.groupby(s.index.year).mean().items()}; save("funding_by_place", dict(binance_usdt=y(FUND["2020":]), binance_coin=y(cb), deribit_btc=y(E.BTC.dropna()), deribit_eth=y(E.ETH.dropna()), binance_eth=y(F.ETHUSDT.dropna()), tbills=y(tb["2020":])))
    # when does it pay: next 30 days' funding income against the 7-day rate known now, all coins, by group of the rate
    f7 = F.rolling(7, min_periods=5).mean() * 365; nx = F[::-1].rolling(30, min_periods=20).mean()[::-1].shift(-1) * 365 + 365 * bas[::-1].rolling(30, min_periods=20).mean()[::-1].shift(-1); t = 365 * TB.reindex(F.index).ffill(); L = pd.DataFrame(dict(x=(f7.sub(t, axis=0)).where(o).stack(), y=(nx.sub(t, axis=0)).where(o).stack())).dropna(); L["g"] = pd.cut(L.x, [-9, -.1, -.05, 0, .05, .1, .2, .4, 99]); g = L.groupby("g"); w = lambda q: tstat(100 * q.y.values, q.index.get_level_values(0).to_period("Q")); save("when_it_pays", {str(k): w(q) for k, q in g if len(q) > 200})
def xfund():
    """Pairs of funding places for the same coin: long where funding is lower, short where it is higher. Price gaps between the two contracts are not included (their average is near zero)."""
    F, _, _ = world(); C, cb = cmf(); E = deri(); P = {}
    for s in C: u = s.replace("USD_PERP", "USDT"); P["cm " + s.split("USD_")[0]] = (F[u] if u in F else None, C[s], .003)
    P["cm BTC"] = (FUND, cb, .002); P["deribit ETH"] = (F.ETHUSDT, E.ETH, .003); P["deribit BTC (old)"] = (FUND, E.BTC, .002); X = {}
    def one(a, d, c, cm=1., hi=.10, lo=.02, bills=True, late=0):
        z = pd.concat([a, d], axis=1).dropna(); spr = (z.iloc[:, 0] - z.iloc[:, 1]); q = spr.rolling(7).mean().values * 365; S = np.zeros(len(q)); s = 0.
        for i, x in enumerate(q):
            if np.isnan(x): continue
            if s == 0 and abs(x) > hi: s = float(np.sign(x))
            elif s != 0 and (abs(x) < lo or np.sign(x) != s): s = 0.
            S[i] = s
        p = pd.Series(S, spr.index).shift(1 + late).fillna(0); return p * spr - c * cm * p.diff().abs().fillna(0) - (p != 0) * TB.reindex(p.index).ffill() * bills, p, spr
    P = {k: v for k, v in P.items() if v[0] is not None and pd.concat(v[:2], axis=1).dropna().shape[0] > 300}; pool = [k for k in P if "old" not in k and k != "cm BTC"] + ["cm BTC"]; f = lambda **k: pd.DataFrame({n: one(*P[n], **k)[0] for n in pool}).mean(axis=1).dropna(); x, x0, x2, late = f(), f(cm=0.), f(cm=2.), f(late=1)
    O = dict(pairs=len(pool), pooled=boot(x), gross=boot(x0), x2=boot(x2), pooled_since_2023=boot(x["2023":]), sr=res.sr(x), sr_gross=res.sr(x0), by_year={int(k): round(100 * float(v), 2) for k, v in x.groupby(x.index.year).sum().items()}, gross_by_year={int(k): round(100 * float(v), 2) for k, v in x0.groupby(x0.index.year).sum().items()}, neighbours={k: boot(f(**v))["value"] for k, v in {"in at 5%": dict(hi=.05), "in at 20%": dict(hi=.2), "in at 40%": dict(hi=.4)}.items()}, each={n: {k: round(v, 2) for k, v in boot(one(*P[n])[0]).items() if k in ("value", "se")} | dict(in_trade=round(float((one(*P[n])[1] != 0).mean()), 2), gap=round(float(one(*P[n])[2].abs().mean() * 36500), 1)) for n in P if n in ("cm BTC", "cm ETH", "deribit ETH", "deribit BTC (old)")})
    # trades: what the gap pays while open against the round trip
    T = []
    for n in pool:
        y, p, spr = one(*P[n], cm=0.); e = (p != p.shift()).cumsum(); g = y.groupby(e).agg(["sum", "size"]); k = p.groupby(e).first() != 0; t0 = pd.Series(p.index, p.index).groupby(e).first(); T.append(pd.DataFrame(dict(g=g["sum"][k], d=g["size"][k], t=t0[k], c=2 * P[n][2])))
    T = pd.concat(T); O["trades"] = dict(gross_pct=tstat(100 * T.g, T.t.dt.to_period("Q")), cost_pct=100 * float(T.c.mean()), days=float(T.d.mean())); r = J(x0, x, x2, "x_xfund_new", late); O["added_to_mint"] = r; save("xfund", O)
    y, p, _ = one(*P["deribit BTC (old)"]); y0, y2 = one(*P["deribit BTC (old)"], cm=0.)[0], one(*P["deribit BTC (old)"], cm=2.)[0]; save("own_FG-XFUND", J(y0, y, y2, "FG-XFUND"))
def dated():
    F, bas, ok = world(); d = pd.concat([pd.read_parquet(f"{N_}/cm_dated.parquet"), pd.read_parquet(f"{N_}/um_dated.parquet")]); d["date"] = pd.to_datetime(d.t.astype("int64") * 60, unit="s"); d = d[d.date < END]; sp_ = pd.read_parquet(f"{RAW}/income/coins.parquet"); sp_ = sp_[sp_.s.isin([x.split("USD")[0] + "USDT" for x in d.s.unique()])].drop_duplicates(["s", "date"]).pivot(index="date", columns="s", values="c"); R = []; allF = pd.read_parquet(f"{RAW}/income/funding.parquet"); allF["d"] = (pd.to_datetime(allF.t, unit="s") - pd.Timedelta(seconds=60)).dt.normalize(); allF = allF.groupby(["d", "s"]).f.sum().unstack()
    for s, g in d.groupby("s"):
        c = s.split("USD")[0] + "USDT"; ex = pd.Timestamp("20" + s[-6:]); q = g.drop_duplicates("date").set_index("date").c
        if c not in sp_: continue
        a, z = ex - 90 * D, ex - 7 * D; q = q.reindex(pd.date_range(a, z)).ffill(limit=3); p = sp_[c].reindex(q.index); f = (FUND if c == "BTCUSDT" else allF[c]).reindex(q.index)
        if q.isna().iloc[0] or q.isna().iloc[-1] or f.isna().mean() > .1 or p.isna().any(): continue
        b0, b1 = q.iloc[0] / p.iloc[0] - 1, q.iloc[-1] / p.iloc[-1] - 1; k = .001 if c == "BTCUSDT" else .0015; f7 = (FUND if c == "BTCUSDT" else allF[c]).reindex(pd.date_range(a - 7 * D, a - D)).mean() * 365; R.append(dict(s=s, coin=c, ex=ex, dated=100 * (b0 - b1), fund=100 * f.iloc[1:].sum(), cost=200 * k, prem=100 * b0 * 365 / 90, f7=100 * f7))
    T = pd.DataFrame(R); T["diff"] = T.dated - T.fund; T["net"] = T["diff"] - T.cost; q = T.ex.dt.to_period("Q"); new = T.coin != "BTCUSDT"; ch = T.prem - T.f7 > T.cost * 365 / 83; f = lambda k, c="net": tstat(T[c][k], q[k]); O = dict(contracts=len(T), coins=sorted(T.coin.unique()), unit="% for 83 days, dated minus funding", new_coins_gross=f(new, "diff"), new_coins_net=f(new), ethereum_net=f(T.coin == "ETHUSDT"), bitcoin_gross=f(~new, "diff"), bitcoin_net=f(~new), all_contracts_net=f(T.net < 1e9), all_since_2022=f(T.ex >= "2022-03-01"), bitcoin_since_2022=f(~new & (T.ex >= "2022-03-01")), new_since_2022=f(new & (T.ex >= "2022-03-01")), chosen_only_when_dearer=f(new & ch), chosen_gross=f(new & ch, "diff"), by_year={int(k): round(float(v), 2) for k, v in T[new].groupby(T.ex.dt.year).net.mean().items()}, mean_dated=float(T.dated[new].mean()), mean_funding=float(T.fund[new].mean())); save("dated", O)
def one():
    """One book (spot bought, trend trims the hedge) against trend bought as spot with idle money in T-bills. Money for both comes from the same account."""
    F, bas, ok = world(); O = {}
    def h_(c): r = c.pct_change(); on = (c > c.shift(30)).astype(float); v = (r ** 2).ewm(alpha=.06, min_periods=30).mean() ** .5 * 365 ** .5; return (on * (.4 / v).clip(upper=.85)).shift(1).fillna(0)
    sp_ = pd.read_parquet(f"{RAW}/income/coins.parquet").drop_duplicates(["s", "date"]); V = {}
    for c in ("ETHUSDT", "XRPUSDT", "BNBUSDT", "LTCUSDT", "ADAUSDT", "SOLUSDT", "DOGEUSDT", "LINKUSDT", "AVAXUSDT", "BCHUSDT"):
        p = sp_[sp_.s == c].set_index("date").c.asfreq("D"); h = h_(p).reindex(F.index)["2020-07-01":]; f = F[c].reindex(h.index); k = f.notna(); t = TB.reindex(h.index).ffill(); V[c] = ((.75 - h) * f - .01 / 365 - (1 - h) * t)[k]
    x = pd.DataFrame(V); O["ethereum_paid"] = dict(boot(x.ETHUSDT), since_2022=boot(x.ETHUSDT["2022":])); m = x.mean(axis=1); O["ten_coins_paid"] = dict(boot(m), since_2022=boot(m["2022":]), by_year={int(k): round(100 * float(v), 2) for k, v in m.groupby(m.index.year).sum().items()})
    h = M.h_btc[S0:]; t = tb[S0:]; nc = A - .5 * mine(LOW)
    for f in (LOW, 1.): fd = FUND[S0:] * f; alone_ = nc + .5 * h * .03 / 365 + .5 * (1 - h) * t; onebk = nc + .5 * h * (.03 / 365 - fd) + .5 * mine(f); two = nc + .5 * h * .03 / 365 + .5 * mine(f); O[f"bitcoin, share {round(f, 2)}: one book against trend in spot with T-bills"] = dict(b.gain(alone_, onebk), since_2022=b.gain(alone_["2022":], onebk["2022":])); O[f"bitcoin, share {round(f, 2)}: trades saved by netting"] = float(36500 * .5 * np.minimum(h.diff().abs(), 0).mean())
    save("onebook", O)
def alike():
    """Same simulator, same costs on both sides: always on, original rule, fewer switches; market and resting orders; costs once and twice. Share of funding received 35.4% and 100%."""
    H = C2.H_IN, C2.H_OUT; X = {}
    for f in (LOW, 1.):
        D_ = list(DATA); D_[4] = DATA[4] * f
        for nm, kw, on in (("always", dict(c1=True), True), ("original", {}, False), ("fewer", dict(c1=True), False)):
            for c4 in (False, True):
                for cm in (0., 1., 2.):
                    C2.H_IN, C2.H_OUT = (1e9, 0.) if on else H; r = C2.simulate(tuple(D_), cost_mult=cm, c4=c4, **kw); ix = pd.DatetimeIndex([q["date"] for q in r]); x = pd.Series([q["ret"] for q in r], ix); it = pd.Series([q["in_trade"] for q in r], ix); X[round(f, 2), nm, c4, cm] = x + (1 - it) * .75 * tb.reindex(ix); X["cost", nm, c4, cm] = 36500 * float(np.mean([q["cost"] for q in r]))
    C2.H_IN, C2.H_OUT = H; O = dict(yearly_cost_pct={f"{n}, {'resting' if c else 'market'}": X["cost", n, c, 1.] for n in ("always", "original", "fewer") for c in (False, True)})
    for f in (LOW, 1.):
        k = round(f, 2); B = base(f); g = lambda a, c: (lambda z: {q: z[q] for q in ("gain", "se", "lo", "hi", "p")})(b.gain(B + .5 * (c - mine(f)), B + .5 * (a - mine(f))))
        for t, a, c in (("fewer against always, market orders", ("fewer", False), ("always", False)), ("fewer against always, resting orders", ("fewer", True), ("always", True)), ("original against always, market orders", ("original", False), ("always", False)), ("resting against market, always on", ("always", True), ("always", False)), ("fewer and resting against always at market", ("fewer", True), ("always", False)), ("fewer against original, market orders", ("fewer", False), ("original", False))): O[f"share {k}: {t}"] = dict(g(X[(k,) + a + (1.,)], X[(k,) + c + (1.,)]), x2=g(X[(k,) + a + (2.,)], X[(k,) + c + (2.,)])["gain"])
    E = deri(); q = pd.concat([FUND, E.BTC, cmf()[1]], axis=1, keys=["b", "d", "c"])["2020-07-01":]; f = lambda a: float(a.d.mean() / a.b.mean()); O["deribit_pays_share_of_binance"] = dict(all=f(q[["b", "d"]].dropna()), since_2022=f(q[["b", "d"]].dropna()["2022":]), since_2024=f(q[["b", "d"]].dropna()["2024":]), coin_margined_share=float((lambda z: z.c.mean() / z.b.mean())(q[["b", "c"]].dropna()))); x, h = park(1.); dd = E.BTC.reindex(FUND.index); on = h; O["park_on_deribit_funding_in_MINT"] = {}
    fd = E.BTC.reindex(FUND.index).fillna(FUND); 
    def pk(fb, cm): r7 = fb.rolling(7).mean() * 365; o = (.75 * r7 > tb * 365).astype(float).where(sun).ffill().fillna(0).shift(1).fillna(0); return (o * (.75 * (fb + BASIS) - .01 / 365) + (1 - o) * .75 * tb - o.diff().abs().fillna(0) * .75 * .0015 * cm)[S0:]
    hold = (.75 * fd - .01 / 365)[S0:]; B = A + .5 * (hold - mine(LOW)); O["park_on_deribit_funding_in_MINT"] = dict(b.gain(B, B + .5 * (pk(fd, 1.) - hold)), x2=b.gain(B, B + .5 * (pk(fd, 2.) - hold))["gain"]); save("carry_alike", O)
def xtrades():
    F, _, _ = world(); E = deri(); T = []
    for n, a, d in (("ETH", F.ETHUSDT, E.ETH), ("BTC", FUND, E.BTC)):
        z = pd.concat([a, d], axis=1).dropna(); spr = z.iloc[:, 0] - z.iloc[:, 1]; q = spr.rolling(7).mean().values * 365; S = np.zeros(len(q)); s = 0.
        for i, x in enumerate(q):
            if np.isnan(x): continue
            if s == 0 and abs(x) > .1: s = float(np.sign(x))
            elif s != 0 and (abs(x) < .02 or np.sign(x) != s): s = 0.
            S[i] = s
        p = pd.Series(S, spr.index).shift(1).fillna(0); y = p * spr - (p != 0) * TB.reindex(p.index).ffill(); e = (p != p.shift()).cumsum(); g = y.groupby(e).agg(["sum", "size"]); k = p.groupby(e).first() != 0; t0 = pd.Series(p.index, p.index).groupby(e).first(); T.append(pd.DataFrame(dict(m=n, g=100 * g["sum"][k], d=g["size"][k], t=t0[k])))
    T = pd.concat(T); f = lambda k: tstat(T.g[k], T.t[k].dt.to_period("Q")); a = T.t > "1900"; n = T.t >= "2022"; save("xfund_trades", {"BTC before costs": f(T.m == "BTC"), "ETH before costs": f(T.m == "ETH"), "BTC since 2022": f((T.m == "BTC") & n), "ETH since 2022": f((T.m == "ETH") & n), "both since 2022": f(n), "cost_pct": dict(BTC=.4, ETH=.6)})
def tm():
    """The original rule as a separate book beside MINT, above T-bills, .10% a side on both legs; and one confirmatory number on places never used."""
    F = FUND.to_frame("b"); ok = F.notna(); O = {}
    for f in (LOW, 1.):
        W = rules(F * f, BASIS.to_frame("b") * f, ok, .002); t = tb; X = {cm: (book(W["original"], F * f, BASIS.to_frame("b") * f, ok, .002, cm) - t)[S0:] for cm in (0., 1., 2.)}; o = J(X[0.], X[1.], X[2.], "TM-CARRY" if f == LOW else "x_tm_paid"); o["alone"] = dict(boot(X[1.]), x2=boot(X[2.])["value"], since_2022=boot(X[1.]["2022":]), by_year={int(k): round(100 * float(v), 2) for k, v in X[1.].groupby(X[1.].index.year).sum().items()}); O[f"share {round(f, 2)}"] = o
    C, _ = cmf(); E = deri()[["ETH"]]; G = {}
    for r_ in ("original", "switch_less"):
        for cm in (1., 2.):
            q = []
            for A_, s0 in ((C, "2022-07-01"), (E, "2019-06-01")): k = A_.notna(); w = rules(A_, A_ * 0, k, .003); q.append((book(w[r_], A_, A_ * 0, k, .003, cm) - TB.reindex(A_.index).ffill())[s0:] if r_ == "original" else (book(w[r_], A_, A_ * 0, k, .003, cm) - book(w["always"], A_, A_ * 0, k, .003, cm))[s0:])
            G[f"{r_} {'above T-bills' if r_ == 'original' else 'against always'}, costs x{int(cm)}"] = dict(boot(pd.concat(q, axis=1).mean(axis=1).dropna()), since_2022=boot(pd.concat(q, axis=1).mean(axis=1)["2022":].dropna()))
    O["confirm_new_places"] = G; save("tm", O)
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
