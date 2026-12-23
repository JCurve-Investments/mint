"""THREE-1 part 3: eight income streams. usage: streams.py o1|...|o8|engine. Every stream = daily return above T-bills, after costs, saved to raw t3/st_<name>.parquet"""
from base3 import *
def rep(name, main, nb, start, info=None):
    """main: daily excess return by calendar day; nb: {neighbour: series}."""
    x = main[start:END - D].fillna(0); B = pd.read_parquet(f"{T3}/best.parquet").best; j = x.index.intersection(B.index); b = B[j]; h = len(x) // 2; f = lambda s: float(s.mean() / s.std() * ann) if s.std() > 0 else 0.
    r = dict(first=str(x.index[0])[:10], per_year_pct=100 * 365 * x.mean(), volatility_pct=100 * x.std() * ann, **meanboot(x), halves_sharpe=[f(x[:h]), f(x[h:])], neighbours_sharpe={k: f(v[start:END - D].fillna(0)) for k, v in nb.items()}, worst_fall_pct=100 * float(F.maxdd(x.values[None])[0]), link_with_best_system=float(x[j].corr(b)), by_year={int(y): round(100 * v.sum(), 1) for y, v in x.groupby(x.index.year)}, **(info or {}))
    x.to_frame("r").to_parquet(f"{T3}/st_{name}.parquet"); save(name, r)
def daily(s): return s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0)
TB = tbill()
# ---------------------------------------------------- dips
def dip(o, c, cost, ma=200, k=5, hold=5, z=1., lag=1):
    """o, c: open and close by session. Buy at the next open after a close with trend up and a k-day fall beyond z normal k-day moves; sell at the open `hold` sessions later (extended if the sign shows again)."""
    l = np.log(c); r = l.diff(); s = r.rolling(60, min_periods=40).std(); sg = (c > c.rolling(ma).mean()) & (l - l.shift(k) < -z * s * k ** .5); w = np.zeros(len(c)); left = 0
    for i, g in enumerate(sg.values):
        if g: left = hold
        w[i] = 1. if left > 0 else 0.; left -= 1                       # w[i]: held from open i+1 to open i+2
    w = pd.Series(w, c.index); ro = o.shift(-1) / o - 1; p = w.shift(1).fillna(0) * ro - w.shift(1).diff().abs().fillna(0) * cost; p.index = c.index; d = p.shift(lag).fillna(0); tb = TB.reindex(pd.date_range(c.index[0], c.index[-1])).fillna(0); ww = w.shift(1 + lag).reindex(tb.index).ffill().fillna(0); return daily(d) - ww * tb, sg, w
def gold(): a = yh("GLD"); return a.open * a.adj / a.close, a.adj
def o1():
    o, c = gold(); m, sg, w = dip(o, c, .0005); nb = {"fall over 3 days": dip(o, c, .0005, k=3)[0], "fall over 10 days": dip(o, c, .0005, k=10)[0], "100-day trend": dip(o, c, .0005, ma=100)[0]}; rep("o1", m, nb, "2006-01-01", dict(trades_per_year=float((w.diff() > 0).sum() / 19.5), share_of_days_invested=float(w.mean())))
def btcdays(): p = px6(); q = p[p.index.hour == 0]; q.index = q.index - D; return q
def o2():
    c = btcdays(); o = c.shift(1); m, sg, w = dip(o, c, .0005, lag=0); nb = {"fall over 3 days": dip(o, c, .0005, lag=0, k=3)[0], "fall over 10 days": dip(o, c, .0005, lag=0, k=10)[0], "100-day trend": dip(o, c, .0005, lag=0, ma=100)[0]}; rep("o2", m, nb, "2016-01-01", dict(trades_per_year=float((w.diff() > 0).sum() / 10), share_of_days_invested=float(w.mean())))
def o4():
    def allm(**k):
        L = []
        for s in ("ESF", "NQF", "FTSE", "GDAXI", "N225", "HSI", "AXJO", "GSPC"):
            a = yh(s); a = a[(a.close > 0)].dropna(subset=["open", "close"]); o = a.open.where(a.open > 0, a.close); L.append(dip(o, a.close, .0003, **k)[0])
        return pd.concat(L, axis=1).mean(axis=1)
    rep("o4", allm(), {"fall over 3 days": allm(k=3), "fall over 10 days": allm(k=10)}, "2002-01-01")
def o3():
    g, s = yh("GLD").adj, yh("SLV").adj; X = pd.concat([g, s], axis=1).dropna(); X.columns = ["g", "s"]; R = X.pct_change().fillna(0); ex = X.index.to_series().diff().dt.days.fillna(1)
    def f(n):
        l = np.log(X.g / X.s); z = (l - l.rolling(n).mean()) / l.rolling(n).std(); w = (-z / 2).clip(-1, 1).fillna(0); wk = w.where(w.index.to_series().dt.isocalendar().week.diff().fillna(1) != 0).ffill(); p = wk.shift(2).fillna(0) * (R.g - R.s) - 2 * wk.shift(1).diff().abs().fillna(0) * .0005 - wk.shift(2).abs().fillna(0) * .005 / 365 * ex; return daily(p)
    rep("o3", f(250), {"125 days": f(125), "500 days": f(500)}, "2008-01-01")
# ---------------------------------------------------- coins
def panel():
    P = pd.read_parquet(f"{T3}/perp.parquet"); C = P.pivot_table(index="date", columns="s", values="c", aggfunc="last"); Q = P.pivot_table(index="date", columns="s", values="qv", aggfunc="last"); f = pd.read_parquet(f"{T3}/funding.parquet"); f["date"] = (pd.to_datetime(f.t, unit="s") - pd.Timedelta(seconds=60)).dt.normalize(); Fu = f.groupby(["date", "s"]).f.sum().unstack().reindex(index=C.index, columns=C.columns)
    A = pd.read_parquet(f"{RAW}/allcoins/coins.parquet"); S = A.pivot_table(index="date", columns="s", values="c", aggfunc="last").reindex(C.index); SQ = A.pivot_table(index="date", columns="s", values="qv", aggfunc="last").reindex(C.index); b = btcdays().reindex(C.index); S["BTCUSDT"] = b; SQ["BTCUSDT"] = 1e9
    return C[:END - D], Q[:END - D], Fu[:END - D], S.reindex(columns=C.columns)[:END - D], SQ.reindex(columns=C.columns)[:END - D]
def pnl(W, R, Fu, cost):
    """W: weights set at a close (held from the next close's... next day on). Funding is paid by longs. Coins that stop trading leave at their last price."""
    H = W.shift(1).fillna(0); r = R.fillna(0); return (H * r).sum(axis=1) - (H * Fu.fillna(0)).sum(axis=1) - (W - H * 1).abs().sum(axis=1).shift(1).fillna(0) * cost
def weekly(W): m = W.index.dayofweek == 6; return W.where(pd.Series(m, W.index), np.nan).ffill().fillna(0)
def o5():
    C, Q, Fu, S, SQ = panel(); Rp, Rs = C.pct_change(fill_method=None), S.pct_change(fill_method=None); liq = SQ.rolling(30, min_periods=20).median() > 2e7; two = C.notna() & S.notna(); basis = (C / S - 1).abs() < .05; cor = Rp.rolling(30, min_periods=20).corr(Rs) > .9
    def f(n=10, thr=.10, look=7, extra=0):
        a = Fu.rolling(look, min_periods=look).sum() * 365 / look; a = a.where(liq & two & basis & cor); rk = a.rank(axis=1, ascending=False, method="first"); W = ((rk <= n) & (a > thr)).astype(float); W = pd.DataFrame(np.where(pd.Series(W.index.dayofweek == 6).values[:, None], W, np.nan), W.index, W.columns); W.iloc[0] = 0; W = W.ffill() * .75 / n; W = W.where(two, 0); H = W.shift(1 + extra).fillna(0); p = (H * (Rs - Rp).fillna(0)).sum(axis=1) + (H * Fu.fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .0015 - H.sum(axis=1) / .75 * TB.reindex(H.index).fillna(0); return p, H
    m, H = f(); top = (H > 0).sum().nlargest(8); g = (H * Fu.fillna(0)).sum(axis=1)["2020-06-01":]; rep("o5", m, {"5 coins": f(5)[0], "20 coins": f(20)[0], "above 20% a year": f(10, .2)[0], "last 14 days": f(10, .1, 14)[0]}, "2020-06-01", dict(funding_received_per_year=100 * 365 * g.mean(), turnover_cost_per_year=100 * 365 * (H.diff().abs().sum(axis=1) * .0015)["2020-06-01":].mean(), share_of_money_used=float(H.sum(axis=1)["2020-06-01":].mean() / .75), most_held={k: int(v) for k, v in top.items()}, bitcoin_only=dict(zip(["per_year", "sharpe"], (lambda x: [100 * 365 * x.mean(), x.mean() / x.std() * ann])((.75 * (Fu.BTCUSDT + Rs.BTCUSDT - Rp.BTCUSDT) - TB.reindex(Fu.index))["2020-06-01":])))))
def rel(score, n_univ, frac, cost, C, Q, Fu, wk=True):
    liq = Q.rolling(30, min_periods=20).median(); u = liq.rank(axis=1, ascending=False) <= n_univ; s = score.where(u & C.notna()); r = s.rank(axis=1, pct=True); W = (r > 1 - frac).astype(float); L = (r <= frac).astype(float); W = .5 * W.div(W.sum(axis=1), axis=0).fillna(0) - .5 * L.div(L.sum(axis=1), axis=0).fillna(0)
    if wk: W = pd.DataFrame(np.where((W.index.dayofweek == 6)[:, None], W, np.nan), W.index, W.columns); W.iloc[0] = 0; W = W.ffill()
    H = W.shift(1).fillna(0); R = C.pct_change(fill_method=None).fillna(0); return (H * R).sum(axis=1) - (H * Fu.fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * cost, (H * R).sum(axis=1)
def o6():
    C, Q, Fu, _, _ = panel(); l = np.log(C); f = lambda n, k: rel(l - l.shift(n), k, .2, .001, C, Q, Fu); m, gr = f(28, 50); rep("o6", m, {"14 days": f(14, 50)[0], "56 days": f(56, 50)[0], "30 coins": f(28, 30)[0], "100 coins": f(28, 100)[0]}, "2020-09-01", dict(before_costs_per_year=100 * 365 * gr["2020-09-01":].mean()))
def o8():
    C, Q, Fu, _, _ = panel(); l = np.log(C); f = lambda n, k, fr: rel(-(l - l.shift(n)), k, fr, .001, C, Q, Fu, False); m, gr = f(1, 50, .1); rep("o8", m, {"2 days": f(2, 50, .1)[0], "top and bottom fifth": f(1, 50, .2)[0]}, "2020-09-01", dict(before_costs_per_year=100 * 365 * gr["2020-09-01":].mean()))
def o7():
    E = pd.read_csv(f"{RAW}/etf22.csv", index_col=0, parse_dates=True)[:END - D].ffill(); R = E.pct_change(fill_method=None); v = R.rolling(60, min_periods=40).std(); ex = E.index.to_series().diff().dt.days.fillna(1)
    def f(n, fr=1 / 3):
        s = (np.log(E.shift(21)) - np.log(E.shift(n))) / v; r = s.rank(axis=1, pct=True); w = (r > 1 - fr) / v; q = (r <= fr) / v; W = .5 * w.div(w.sum(axis=1), axis=0).fillna(0) - .5 * q.div(q.sum(axis=1), axis=0).fillna(0); e = pd.Series(W.index.month, W.index).diff().fillna(1) != 0; W = W.where(e, np.nan); W = W.ffill().fillna(0); H = W.shift(2).fillna(0); return daily((H * R.fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .0005 - H.abs().sum(axis=1) / 2 * .005 / 365 * ex)
    rep("o7", f(252), {"6 months": f(126), "9 months": f(189), "top and bottom fifth": f(252, .2)}, "2008-01-01")
def d1():
    g = np.random.default_rng(6); O = {}
    def one(o, c, w):
        up = (c > c.rolling(200).mean()).values; ro = (o.shift(-2) / o.shift(-1) - 1).values; v = w.values > 0; k = np.isfinite(ro); st_ = np.flatnonzero(up & k)[:-10]; n = int((np.diff(np.r_[0, v]) > 0).sum()); a = ro[v & k].mean(); R = [ro[np.unique(np.concatenate([g.choice(st_, n)[:, None] + np.arange(5)], 0).ravel().clip(max=len(ro) - 3))].mean() for _ in range(2000)]; return dict(per_day_invested_pct=100 * a, all_uptrend_days_pct=100 * ro[up & k].mean(), random_holds_beaten=float((a > np.array(R)).mean()), entries=n)
    o, c = gold(); k = c.index >= "2005-06-01"; O["O1 gold"] = one(o[k], c[k], dip(o, c, 0)[2][k]); c = btcdays(); o = c.shift(1); O["O2 Bitcoin"] = one(o, c, dip(o, c, 0)[2])
    for s in ("ESF", "NQF", "FTSE", "GDAXI", "N225", "HSI", "AXJO", "GSPC"): a = yh(s); a = a[a.close > 0].dropna(subset=["open", "close"]); o = a.open.where(a.open > 0, a.close); k = a.index >= "2001-06-01"; O["O4 " + s] = one(o[k], a.close[k], dip(o, a.close, 0)[2][k])
    save("d1_dips", O)
def o5raw():
    """O5 exactly as pre-registered, without the two same-asset filters (perpetual within 5% of spot, 30-day correlation above 0.9)."""
    C, Q, Fu, S, SQ = panel(); a = (Fu.rolling(7, min_periods=7).sum() * 365 / 7).where((SQ.rolling(30, min_periods=20).median() > 2e7) & C.notna() & S.notna()); W = ((a.rank(axis=1, ascending=False, method="first") <= 10) & (a > .1)).astype(float).where(pd.Series(C.index.dayofweek == 6, C.index), np.nan); W.iloc[0] = 0; H = (W.ffill() * .075).where(C.notna() & S.notna(), 0).shift(1).fillna(0); x = ((H * (S.pct_change(fill_method=None) - C.pct_change(fill_method=None) + Fu).fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .0015 - H.sum(axis=1) / .75 * TB.reindex(H.index).fillna(0))["2020-06-01":]; save("o5_as_written", dict(per_year=100 * 365 * x.mean(), **meanboot(x), by_year={int(y): round(100 * v.sum(), 1) for y, v in x.groupby(x.index.year)}))
def d2():
    C, Q, Fu, S, SQ = panel(); a = pd.read_parquet(f"{T3}/st_o5.parquet").r; b = (.75 * (Fu.BTCUSDT + S.BTCUSDT.pct_change() - C.BTCUSDT.pct_change()) - TB.reindex(Fu.index) - .01 / 365)[a.index[0]:].fillna(0); y = lambda x: {int(k): round(100 * v.sum(), 1) for k, v in x.groupby(x.index.year)}; f = lambda s: dict(many=[100 * 365 * a[s:].mean(), a[s:].mean() / a[s:].std() * ann], bitcoin=[100 * 365 * b[s:].mean(), b[s:].mean() / b[s:].std() * ann], many_minus_bitcoin_per_year=100 * 365 * (a - b)[s:].mean(), **meanboot((a - b)[s:])); save("d2_funding", dict(many_by_year=y(a), bitcoin_only_by_year=y(b), all=f("2020-06-01"), since_2022=f("2022-01-01")))
def c12():
    C, Q, Fu, S, SQ = panel(); B = pd.read_parquet(f"{T3}/best.parquet").fillna(0)["2020-06-01":]; tb = TB.reindex(C.index).fillna(0); low = float(os.environ.get("FUND", Z.LOW)); core = .5 * B.btc + .5 * B.gold; basis = (S.BTCUSDT.pct_change() - C.BTCUSDT.pct_change()).fillna(0); fb = Fu.BTCUSDT.fillna(0) * low; sun = pd.Series(C.index.dayofweek == 6, C.index)
    def btc(edge=0., look=7, always=False):
        on = (.75 * fb.rolling(look).mean() * 365 > tb * 365 + edge).astype(float).where(sun).ffill().fillna(0) if not always else pd.Series(1., C.index); h = on.shift(1).fillna(0); return h * (.75 * (fb + basis) - .01 / 365) + (1 - h) * tb - h.diff().abs().fillna(0) * .75 * .0015, h
    def many(n=10, thr=.10, look=7):
        G = Fu * low; two = C.notna() & S.notna(); ok = (SQ.rolling(30, min_periods=20).median() > 2e7) & two & ((C / S - 1).abs() < .05) & (C.pct_change(fill_method=None).rolling(30, min_periods=20).corr(S.pct_change(fill_method=None)) > .9); a = (G.rolling(look, min_periods=look).sum() * 365 / look).where(ok); W = ((a.rank(axis=1, ascending=False, method="first") <= n) & (a > thr)).astype(float).where(sun, np.nan); W.iloc[0] = 0; W = (W.ffill() * .75 / n).where(two, 0); H = W.shift(1).fillna(0); return (H * (S.pct_change(fill_method=None) - C.pct_change(fill_method=None)).fillna(0)).sum(axis=1) + (H * G.fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .0015 + (1 - H.sum(axis=1) / .75) * tb - H.sum(axis=1) / .75 * .01 / 365
    x0, _ = btc(always=True); x1, h1 = btc(); f = lambda x: (core + .5 * x.reindex(core.index).fillna(0)); y = lambda x: {int(k): round(100 * v.sum(), 1) for k, v in (x - tb)["2020-06-01":].groupby(x["2020-06-01":].index.year)}; m = many(); O = dict(safety_factor=float(low), book_used_in_best_system=[100 * 365 * B.carry.mean(), 100 * 365 * x0["2020-06-01":].mean()], share_of_time_in_funding=float(h1["2020-06-01":].mean()), switches=float(h1.diff().abs().sum()), above_tbills_by_year=dict(always=y(x0), parked=y(x1), many=y(m)))
    O["C1 parked against always"] = eqgain(f(x0), f(x1)); O["C1 neighbours"] = {"beat T-bills by 2 points": eqgain(f(x0), f(btc(.02)[0])), "last 14 days": eqgain(f(x0), f(btc(0., 14)[0]))}; O["C2 many against parked Bitcoin"] = eqgain(f(x1), f(m)); O["C2 neighbours"] = {k: eqgain(f(x1), f(many(*v))) for k, v in {"5 coins": (5,), "20 coins": (20,), "above 20%": (10, .2), "above 5%": (10, .05)}.items()}
    a = "2022-01-01"; O["since 2022"] = dict(C1=eqgain(f(x0)[a:], f(x1)[a:]), C2=eqgain(f(x1)[a:], f(m)[a:])); save("c12_no_safety_factor" if low == 1 else "c12_funding", O)
def engine():
    N = [f"o{i}" for i in range(1, 9)]; X = pd.DataFrame({n: pd.read_parquet(f"{T3}/st_{n}.parquet").r for n in N}); X = X["2006-01-01":]; B = pd.read_parquet(f"{T3}/best.parquet").best.fillna(0); vol = X.rolling(180, min_periods=90).std().shift(2).clip(lower=1e-5) * ann; Y = (X * (.1 / vol).clip(upper=5)).where(vol.notna()); O = {}; W = pd.DataFrame(0., Y.index, N); O["chosen_by_year"] = {}
    for y in range(2010, 2026):
        k = Y[:f"{y - 1}-12-31"]; n = k.count(); sh = (k.mean() / k.std() * ann).where(n > 300) * (n / 365) / (n / 365 + 5); w = sh.clip(lower=0).fillna(0); w = w / w.sum() if w.sum() > 0 else w; W.loc[f"{y}-01-01":f"{y}-12-31"] = w.values; O["chosen_by_year"][y] = {a: round(b, 2) for a, b in w.items() if b > 0}
    Y = Y.fillna(0); live = (Y != 0).rolling(200, min_periods=1).max(); eq = (Y * live).sum(axis=1) / live.sum(axis=1).clip(lower=1); en = (Y * W).sum(axis=1); sc = lambda x: x * (.1 / (x.rolling(365, min_periods=180).std().shift(2) * ann)).clip(upper=3).fillna(1.)
    s = "2020-06-01"; f = lambda x: dict(per_year_at_own_risk=100 * 365 * x.mean(), **meanboot(x), worst_fall=100 * float(F.maxdd(x.values[None])[0]))
    O["links between streams"] = {a: {b: round(Y[a][s:].corr(Y[b][s:]), 2) for b in N} for a in N}; O["equal"], O["engine"] = f(sc(eq)[s:END - D]), f(sc(en)[s:END - D]); O["equal_since_2010"], O["engine_since_2010"] = f(sc(eq)["2010-01-01":END - D]), f(sc(en)["2010-01-01":END - D])
    b = B[s:END - D]; bv = b.std() * ann; O["adding to the best system at 20% of risk"] = {}
    for n, x in {**{n: Y[n] for n in N}, "engine": sc(en), "all equal": sc(eq)}.items(): z = x.reindex(b.index).fillna(0); z = z / (z.std() * ann + 1e-12) * bv; O["adding to the best system at 20% of risk"][n] = eqgain(b, .8 * b + .2 * z)
    save("engine", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
