"""P226 early: coins, shares and minutes. usage: f_coins.py crash|vol|causes|busy|speed|funds"""
from lib import *
from sklearn.linear_model import Ridge
def crash():
    a = pd.read_csv(f"{OLD}/hyb/h1_crash_btc.csv", parse_dates=["date"]); a = a[(a.date < END)]; p = a[a.model == "H1_crowd"].set_index("date").p_crash_10d.dropna(); m = ((1 - p) / (1 - p.expanding(60).mean())).clip(upper=1).dropna(); s = m.index[0]; n, r = mult(m, "btc", s); n.to_frame("r").to_parquet("/tmp/work/early/res/HYBD-CRASH.parquet")
    f = pd.read_parquet(f"{RAW}/income/funding.parquet"); f["d"] = pd.to_datetime(f.t, unit="s").dt.normalize(); f = f[f.d < END]; F = f.groupby(["d", "s"]).f.sum().unstack(); A = pd.read_parquet(f"{RAW}/income/perp.parquet"); A = A[A.date < END].drop_duplicates(["s", "date"]); g = lambda c: A.pivot(index="date", columns="s", values=c).reindex(pd.date_range(A.date.min(), END - D)); C, Lo, Q = g("c"), g("l"), g("qv"); top = Q.rolling(30, min_periods=20).mean().shift(1).rank(axis=1, ascending=False) <= 50; F = F.reindex(index=C.index, columns=C.columns)
    f7 = F.rolling(7, min_periods=6).sum(); z = (f7 - f7.rolling(90, min_periods=60).mean()) / f7.rolling(90, min_periods=60).std(); low = Lo.shift(-1)[::-1].rolling(10, min_periods=5).min()[::-1]; y = (low / C - 1 < -.2).astype(float).where(low.notna()); v = np.log(C).diff().rolling(30, min_periods=20).std(); T_ = top & z.notna() & y.notna()
    pn = panel({c: (z[c].where(T_[c]), y[c]) for c in C if T_[c].sum() > 100}, names=False); e = lambda k: float(y.where(T_ & k).stack().mean()); day = lambda k: y.where(T_ & k).mean(axis=1); d = (day(z > 1) - day(z < 1)).dropna(); db = d.groupby(np.arange(len(d)) // 91).mean()
    # the same question inside each volatility third of a coin: each coin and third is its own market, so storminess itself cannot help
    cl = {}
    for c in C:
        if T_[c].sum() > 100:
            k = T_[c] & v[c].notna(); q = pd.qcut(v[c].where(k).rank(method="first"), 3, labels=False)
            for j in range(3): cl[f"{c}{j}"] = (z[c].where(k & (q == j)), y[c])
    b_ = btc(); x = z["BTCUSDT"]
    res("HYBD-CRASH", dict(real=r, first=str(s.date()), panel=pn, panel_same_volatility=panel(cl, names=False), odds=dict(crowded=e(z > 1), others=e(z <= 1), unloved=e(z < -1), same_day_difference=float(d.mean()), se=float(db.std() / len(db) ** .5)), avg_multiple=float(m.mean()), share_cut=float((m < .97).mean())))
def vol_(long=True):
    a = pd.read_csv(f"{OLD}/vv/btc_rv_daily.csv", index_col=0, parse_dates=True); a = a[a.index < END]; ix = pd.date_range(a.index[0], END - D); a = a.reindex(ix); q = store("b_btc_funding_8h", "v") if 0 else None; import glob
    hd = pd.read_csv(f"{STORE}/b_btc_funding_8h.csv.gz", nrows=2).columns; c = [k for k in hd if k not in ("t", "available_at")]; fu = store("b_btc_funding_8h", c[0]); fu = fu.resample("D").sum(min_count=1).reindex(ix); ho = pd.read_csv(f"{STORE}/b_btc_oi_1d.csv.gz", nrows=2).columns; print(list(hd), list(ho)); f_ = [k for k in ho if k not in ("t", "available_at")]; oi = (pd.read_csv(f"{RAW}/um_metrics.csv", index_col=0, parse_dates=True).oi if long else store("b_btc_oi_1d", "open_interest", False)).resample("D").last().reindex(ix); oi = oi.where(oi > 0)
    rv = a.rv.clip(lower=1e-6); l = np.log(rv); X0 = pd.concat([l, l.rolling(5).mean(), l.rolling(22).mean()], axis=1); X1 = pd.concat([X0, fu.rolling(3).mean().abs() * 1e3, fu.rolling(3).mean().diff(7) * 1e3, np.log(oi).diff(7).clip(-1, 1), np.log(a.quote_vol / a.quote_vol.rolling(22).mean()), (a.taker_buy_quote / a.quote_vol - .5).abs() * 10], axis=1); k0 = X1.notna().all(axis=1); h = 5; y = rv.shift(-1)[::-1].rolling(h).mean()[::-1]; ly = np.log(y); O = {}
    for n, X in (("plain", X0), ("flow", X1)):
        o = pd.Series(np.nan, ix)
        for yr in range(2020, 2026):
            for mo in (1, 4, 7, 10):
                s0 = pd.Timestamp(yr, mo, 1)
                if s0 >= END: continue
                tr = k0 & ly.notna() & (ix < s0 - (h + 1) * D); te = k0 & (ix >= s0) & (ix < s0 + pd.DateOffset(months=3))
                if tr.sum() < 250: continue
                m, s = X[tr].mean(), X[tr].std(); B = np.c_[np.ones(tr.sum()), ((X[tr] - m) / s).values]; w = np.linalg.solve(B.T @ B + np.diag([0] + [1.] * X.shape[1]), B.T @ ly[tr].values); e = (ly[tr].values - B @ w).var(); o[te] = np.exp(np.c_[np.ones(te.sum()), ((X[te] - m) / s).values] @ w + e / 2)
        O[n] = o
    L = {n: y / o - np.log(y / o) - 1 for n, o in O.items()}; d = (L["plain"] - L["flow"]).dropna(); bl = lambda q: (float(q.mean()), float(q.groupby(np.arange(len(q)) // 60).mean().std() / (len(q) / 60) ** .5)); r = np.sqrt(O["plain"] / O["flow"]); p = btc().reindex(ix); fall = -((p.shift(-1)[::-1].rolling(10, min_periods=10).min()[::-1] / p - 1) / (vol(np.log(p).diff()) * 10 ** .5))
    m = r.clip(.5, 1.5).shift(1).dropna(); n, R = mult(m, "btc", m.index[0]); n.to_frame("r").to_parquet(f"/tmp/work/early/res/VV-FLOW{'' if long else '_short'}.parquet"); v, e = bl(d); H = [bl(d[:len(d) // 2]), bl(d[len(d) // 2:])]; z = std(np.log(1 / r).dropna(), 365, 90)
    res("VV-FLOW" + ("" if long else "_short"), dict(real=R, forecast=dict(loss_improvement=v, unit="QLIKE loss, plain minus flow", se=e, p=float(st.norm.sf(v / e)), n=len(d), periods=[dict(name=f"{q.index[0].date()} to {q.index[-1].date()}", value=x_[0], se=x_[1]) for q, x_ in zip((d[:len(d) // 2], d[len(d) // 2:]), H)]), loss_plain=float(L["plain"].mean()), crash_link=lk(np.log(1 / r), fall), uses=uses(-z, "btc", "size"), multiple=dict(mean=float(m.mean()), sd=float(m.std()))))
def coins():
    import glob; Me = {os.path.basename(f)[:-4]: pd.read_csv(f, parse_dates=["d"]).drop_duplicates("d").set_index("d") for f in glob.glob(f"{E_}/metrics/*.csv")}; A = pd.read_parquet(f"{RAW}/income/perp.parquet"); A = A[A.date < END].drop_duplicates(["s", "date"]); C = A.pivot(index="date", columns="s", values="c")
    C = C[[s + "USDT" for s in Me if s + "USDT" in C]]; C.columns = [c[:-4] for c in C]; C = C.reindex(pd.date_range("2020-06-01", END - D)); R = C.pct_change(fill_method=None); H = 5; zz = lambda s, n=250: ((s - s.rolling(n, min_periods=60).mean()) / s.rolling(n, min_periods=60).std()).clip(-4, 4); L0, L1, Y_, SD = [], [], [], {}
    for s in C:
        m = Me[s][Me[s].index < END]; m = m[m.oi > 0]; r = R[s]; r = r[r.first_valid_index():C[s].last_valid_index()]; ix = r.index
        if len(r) < 700: print("skip", s); continue
        c = C[s].reindex(ix); sd = (r.fillna(0) ** 2).ewm(alpha=.06, min_periods=30).mean().pow(.5).shift(1).replace(0, np.nan); SD[s] = sd; mk = R[[x for x in ("BTC", "ETH") if x != s]].mean(axis=1).reindex(ix); doi = np.log(m.oi).diff().reindex(ix); X = pd.DataFrame(dict(market=mk, leverage=zz(doi), buying=zz(np.log(m.taker.where(m.taker > 0)).reindex(ix)))); P = pd.DataFrame(0., ix, X.columns); Z = X.fillna(0).values; y = r.fillna(0).values
        for i in range(250, len(r)):
            if i % 20 == 0 or i == 250: sc = Z[i - 250:i].std(0) + 1e-12; Q = Z[i - 250:i] / sc; be = np.linalg.solve(Q.T @ Q + 5 * np.eye(3), Q.T @ y[i - 250:i]) / sc
            P.iloc[i] = Z[i] * be
        P["own"] = r - P.sum(axis=1); lc = np.log(c); y5 = (lc.shift(-H) - lc) / (sd.shift(-1) * H ** .5); z1 = r / sd; forced = (doi < doi.rolling(250, min_periods=60).quantile(.2)) * 1.; f0 = pd.DataFrame(dict(day=z1, week=lc.diff(5) / (sd * 5 ** .5), month=lc.diff(30) / (sd * 30 ** .5))); f1 = pd.concat([P.div(sd, axis=0), P.rolling(5).sum().div(sd * 5 ** .5, axis=0).add_suffix("_week"), f0.month, (z1 * forced).rename("forced"), zz(np.log(m.crowd.where(m.crowd > 0)).reindex(ix)).rename("crowd"), zz(np.log(m.top.where(m.top > 0)).reindex(ix)).rename("top")], axis=1); k = ix >= "2022-02-01"; mi = pd.MultiIndex.from_product([ix[k], [s]])
        for a, f in ((L0, f0), (L1, f1)): f = f[k].copy(); f.index = mi; a.append(f)
        y5 = y5[k]; y5.index = mi; Y_.append(y5)
    F0, F1, y = pd.concat(L0), pd.concat(L1).fillna(0), pd.concat(Y_); d, nm = y.index.get_level_values(0), y.index.get_level_values(1); tm = np.isin(nm, ["BTC", "ETH"]); O = {}
    for n, X in (("unsplit", F0), ("by cause", F1)):
        o = pd.Series(np.nan, y.index); ok = X.notna().all(axis=1).values
        for yr in (2023, 2024, 2025):
            tr = (d < pd.Timestamp(yr, 1, 1) - (H + 3) * D) & y.notna().values & ok & tm; te = (d.year == yr) & ok; m, s = X[tr].mean(), X[tr].std() + 1e-9; q = np.clip((X[tr] - m) / s, -4, 4); t = np.clip(y[tr], -3, 3); f = Ridge(30 * tr.sum() / 500).fit(q, t - t.mean()); o[te] = f.predict(np.clip((X[te] - m) / s, -4, 4)) / (f.predict(q).std() + 1e-9)
        O[n] = o.unstack()
    N = [c for c in O["by cause"] if c not in ("BTC", "ETH")]; YY = y.unstack(); pan = {n: panel({c: (O[n][c], YY[c]) for c in N}) for n in O}; df = {c: ((O["by cause"][c].rank(pct=True) - O["unsplit"][c].rank(pct=True)), YY[c]) for c in N}; S = pd.DataFrame(SD).reindex(YY.index)
    out = {}
    for n in O:
        w = (O[n][N].clip(-2, 2) / (S[N] * 19)).fillna(0) / len(N); w = w.rolling(5, min_periods=1).mean(); Rr = R[N].reindex(w.index).fillna(0); f = lambda k, lag: cal((w.shift(1 + lag) * Rr).sum(axis=1) - .0015 * k * w.diff().abs().sum(axis=1).shift(1 + lag).fillna(0))["2023":]; nn, rr = stream(f(1, 0), f(2, 0), f(1, 1)); out[n] = rr; out[n]["alone_before_costs_pct"] = float(36500 * f(0, 0).mean()); (nn.to_frame("r").to_parquet("/tmp/work/early/res/CAUSES-COINS.parquet") if n == "by cause" else 0)
    w = (O["by cause"][N].clip(-2, 2) / (S[N] * 19)).fillna(0) / len(N); w = w.rolling(5, min_periods=1).mean(); net_ = float(w.sum(axis=1).mean()); w = w.sub(w.mean(axis=1), axis=0); Rr = R[N].reindex(w.index).fillna(0); out["neutral"] = stream(cal((w.shift(1) * Rr).sum(axis=1) - .0015 * w.diff().abs().sum(axis=1).shift(1).fillna(0))["2023":])[1]; mk_ = R[N].reindex(w.index).mean(axis=1)
    res("CAUSES-COINS", dict(real=out["by cause"], unsplit_real={k: out["unsplit"][k] for k in ("eq_pp", "se", "alone_before_costs_pct")}, neutral_real={k: out["neutral"][k] for k in ("eq_pp", "se", "alone")}, average_net_position=net_, panel=pan["by cause"], panel_unsplit=pan["unsplit"], panel_difference=panel(df, names=False), coins=N))
def busy():
    A = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet"); print(list(A)); vc = "v" if "v" in A else "volume"; A = A[A.kind == "share"]; A["date"] = pd.to_datetime(A.date); A = A[(A.date < END) & (A.date >= "2000-01-01")]; g = lambda c: A.pivot(index="date", columns="m", values=c); C, V = g("adj"), g(vc); k = C.notna().sum(axis=1) > 100; C, V = C[k], V[k]; R = C.pct_change(fill_method=None).clip(-.5, .5); mk = R.mean(axis=1); be = R.rolling(120, min_periods=80).cov(mk).div(mk.rolling(120, min_periods=80).var(), axis=0).shift(1); own = R - be.mul(mk, axis=0); s = own.rolling(60, min_periods=40).std(); o5 = own.rolling(5).sum() / (s * 5 ** .5); lv = np.log(V.where(V > 0)); hv = lv.rolling(5).mean() - lv.rolling(60, min_periods=40).mean(); hv = hv.sub(hv.median(axis=1), axis=0); wk = np.arange(len(C)) % 5 == 4
    def book(sc, weeks=4):
        z = sc[wk]; W = z.rank(axis=1, pct=True) - .5; W = W.sub(W.mean(axis=1), axis=0); W = W.div(W.abs().sum(axis=1), axis=0).fillna(0); W = W.rolling(weeks, min_periods=1).mean(); return W.reindex(C.index).ffill().fillna(0)
    def net(W, k=1., lag=1):
        bh = (W * be.fillna(1)).sum(axis=1); a = (W.shift(lag + 0) * R).sum(axis=1) - bh.shift(lag) * mk; return cal((a - .0005 * k * (W.diff().abs().sum(axis=1) + bh.diff().abs()).shift(lag).fillna(0))["2000-06":])
    thin, bus = -o5.where(hv < 0), o5.where(hv > 0); W = (book(thin) + book(bus)) / 2; f = (np.log(C).shift(-21) - np.log(C).shift(-1)); f = f.sub(be.mul(f.mean(axis=1), axis=0)); T_ = {}
    n, r = stream(net(W), net(W, 2), net(W, 1, 2)); n.to_frame("r").to_parquet("/tmp/work/early/res/BUSY-MOVES.parquet"); out = {}
    for nm, sc in (("thin reversed", thin), ("busy followed", bus)):
        for w in (1, 4): q = net(book(sc, w)); q0 = net(book(sc, w), 0); hs = q.index[len(q) // 2]; out[f"{nm}, {w} week"] = dict(net_pct_year=36500 * float(q.mean()), se=36500 * float(q.groupby(np.arange(len(q)) // 91).mean().std() / (len(q) / 91) ** .5), before_costs=36500 * float(q0.mean()), halves=[36500 * float(q[:hs].mean()), 36500 * float(q[hs:].mean())], sharpe=b.sharpe(q))
        a = pd.concat([sc[wk].stack(), f[wk].stack()], axis=1).dropna(); a.columns = list("xy"); d = a.groupby(level=0).apply(lambda q: q.x.rank().corr(q.y.rank()) if len(q) > 20 else np.nan).dropna(); e = d.groupby(np.arange(len(d)) // 13).mean(); h_ = len(d) // 2; v, se = float(d.mean()), float(e.std() / len(e) ** .5); T_[nm] = dict(link=v, se=se, p=float(st.norm.sf(v / se)), n=len(a), weeks=len(d), periods=[dict(name=f"{x.index[0].date()} to {x.index[-1].date()}", value=float(x.mean()), se=float(x.groupby(np.arange(len(x)) // 13).mean().std() / (len(x) / 13) ** .5)) for x in (d[:h_], d[h_:])])
    res("BUSY-MOVES", dict(real=r, books=out, link_next_4_weeks=T_, shares=C.shape[1]))
def minutes(): a = pd.read_parquet(f"{RAW}/t3/btc1m.parquet"); a = a[a.t < int(END.timestamp()) // 60].drop_duplicates("t").set_index("t").c; return a.reindex(np.arange(a.index[0], a.index[-1] + 1)).ffill(limit=5)
def speed():
    M = minutes(); p = "/mnt/project-files/news_test/news_cd.parquet"; a = pd.read_parquet(p, columns=["t", "title"]); a["t"] = pd.to_datetime(a.t).dt.tz_localize(None); a = a[(a.t >= "2019-11-01") & (a.t < "2024-01-01")]; a = a[a.title.str.contains(r"bitcoin|\bbtc\b", case=False, regex=True)].sort_values("t"); U = r"\b(?:surg|soar|rall(?:y|ies)|jump|gain|approv|adopt|bullish|record high|buys|launch|partner)"; W = r"\b(?:crash|plung|drop|fall|hack|ban(?:s|ned)?\b|lawsuit|sue[sd]?\b|bearish|sell-off|slump|fraud|reject|liquidat)"; u, w = a.title.str.contains(U, case=False), a.title.str.contains(W, case=False); a["s"] = u.astype(int) - w.astype(int); a = a[a.s != 0]; a = a.groupby(a.t.dt.floor("2h")).head(1); m = (a.t.astype("datetime64[s]").astype("int64") // 60).values + 1; O = {}; P = M.index[0]; v = M.values; g = lambda k: v[np.clip(k - P, 0, len(v) - 1)]; S = {}
    for dl in (0, 5, 15, 60):
        r = a.s.values * (g(m + dl + 60) / g(m + dl) - 1); ok = np.isfinite(r); d = pd.Series(r[ok], a.t.values[ok]); f = lambda q: float(1e4 * q.groupby(q.index.normalize()).mean().pipe(lambda x: q.std() / len(q) ** .5)); h = len(d) // 2; O[f"{dl} minutes late"] = dict(n=len(d), before_costs_bp=1e4 * float(d.mean()), se_bp=f(d), net_bp=1e4 * float(d.mean()) - 20, halves=[1e4 * float(d[:h].mean()), 1e4 * float(d[h:].mean())], right=float((d > 0).mean())); S[dl] = d
    pre = a.s.values * (g(m) / g(m - 60) - 1); pf = 1e4 * float(np.nanmean(np.abs(g(m + 60) / g(m) - 1)))
    day = lambda d, c: cal(((d - c) / 12).groupby(d.index.normalize()).sum()); n, r = stream(day(S[0], .002), day(S[0], .004), day(S[60], .002), trades=S[0] - .002); n.to_frame("r").to_parquet("/tmp/work/early/res/S3-SPEED.parquet")
    a.t.name; x = pd.Series(a.s.values.astype(float), a.t.values); yv = pd.Series(g(m + 60) / g(m) - 1, a.t.values); L_ = lk(x, yv, L=60)
    res("S3-SPEED", dict(real=r, delays=O, hour_before_in_called_direction_bp=1e4 * float(np.nanmean(pre)), perfect_caller_bp=pf, link=L_, up=int((a.s > 0).sum()), down=int((a.s < 0).sum()), first=str(a.t.iloc[0]), last=str(a.t.iloc[-1])))
def funds():
    M = minutes(); ny = pd.date_range("2019-11-01", "2025-06-30", freq="B", tz="America/New_York"); f = lambda h: M.reindex(((ny + pd.Timedelta(hours=h)).tz_convert("UTC").tz_localize(None).astype("datetime64[s]").astype("int64") // 60)).values; c3, c4 = f(15), f(16); d = ny.tz_localize(None); a = pd.DataFrame(dict(c3=c3, c4=c4), d); a["mv"] = a.c3 / a.c4.shift(1) - 1; a["h"] = a.c4 / a.c3 - 1; hol = [pd.Timestamp(x) for x in store("y_spy", "close", False).index.normalize()] if os.path.exists(f"{STORE}/y_spy.csv.gz") else list(Y("SPY").index); a = a[a.index.isin(hol)].dropna(); k = a.index >= "2023-07-01"; g = np.sign(a.mv) * a.h; O = {}
    for n, q in (("before the funds, 2019-11 to 2023-06", a[~k]), ("with the funds, 2023-07 on", a[k])): e = lk(q.mv, q.h, L=20); s = np.sign(q.mv) * q.h; big = q.mv.abs() > .03; O[n] = dict(link=e["link"], se=e["se"], p=e["p"], n=len(q), gross_bp=1e4 * float(s.mean()), gross_se=1e4 * float(s.std() / len(s) ** .5), after_big_moves_bp=1e4 * float(s[big].mean()), big_days=int(big.sum()), periods=e["periods"])
    pl = {}
    for h in range(9, 16):
        x3, x4 = f(h), f(h + 1); q = pd.DataFrame(dict(a=x3, b=x4, c=c4), d); mv = q.a / q.c.shift(1) - 1; z = pd.concat([mv, q.b / q.a - 1], axis=1).dropna(); z = z[z.index >= "2023-07-01"]; pl[f"{h}:00"] = b.link(z.iloc[:, 0], z.iloc[:, 1], 20)["link"]
    s = g[k]; n, r = stream(cal(s - .002), cal(s - .004), trades=s - .002); n.to_frame("r").to_parquet("/tmp/work/early/res/LEVERAGED-FUNDS.parquet"); res("LEVERAGED-FUNDS", dict(real=r, link=O, difference=dict(link=O["with the funds, 2023-07 on"]["link"] - O["before the funds, 2019-11 to 2023-06"]["link"], se=float(np.hypot(O["with the funds, 2023-07 on"]["se"], O["before the funds, 2019-11 to 2023-06"]["se"]))), other_hours_since_2023=pl))
F_ = dict(volshort=lambda: vol_(False), crash=crash, vol=vol_, causes=coins, busy=busy, speed=speed, funds=funds)
for w in sys.argv[1:]: F_[w]()
