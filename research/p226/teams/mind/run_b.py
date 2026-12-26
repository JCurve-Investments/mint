"""Group B: engines, planners, filters and the volatility entries for MINT's two halves. usage: run_b.py [codes]"""
from run_a import *
from sklearn.linear_model import LogisticRegression
# ---------------------------------------------------------------- pooled trend trades
@functools.lru_cache(None)
def trendpool():
    """Trend state of every market (MINT's 50/200 rule, 21 sessions for Bitcoin), age of the trend, distance from the high, result of the next 21 sessions in units of risk (from the next close)."""
    R = pool_raw(); X, Y, V, ix = pool(); S = R.fillna(0).cumsum(); P = np.exp(S); on = P.rolling(50).mean() > P.rolling(200).mean(); on["BTC"] = S.BTC > S.BTC.shift(21); on = on & V.notna(); age = on.apply(lambda s: s.groupby((~s).cumsum()).cumsum()); hi = (S - S.rolling(252, min_periods=120).max()) / (V * 252 ** .5); y = (S.shift(-22) - S.shift(-1)) / (V * 21 ** .5); F = np.concatenate([X, np.log1p(age.values)[..., None] / 2, hi.clip(-3, 0).fillna(0).values[..., None]], 2); return F, on, y, V, ix
def success(freeze=None, every=12, kind="p", first=2005, C=None, years=None):
    """Chance that holding the trend 21 sessions more pays (after .1% costs), one pooled logistic model, refitted every `every` months on finished outcomes; frozen: fitted once. Also past average win and loss."""
    F, on, y, V, ix = trendpool(); wk = np.r_[True, ix.to_period("W")[1:] != ix.to_period("W")[:-1]]; n = len(ALL); p = np.full(on.shape, np.nan); WL = np.full((len(ix), 2), np.nan); cost = .001 / (V.values * 21 ** .5); yy = y.values - cost; mod = None; c = C or 1 / 75.
    marks = [pd.Timestamp(freeze)] if freeze else list(pd.date_range(f"{first}-01-01", "2025-06-30", freq=f"{every}MS"))
    for q, t in enumerate(marks):
        tr = wk[:, None] & on.values & np.isfinite(yy) & (ix < t - 33 * D)[:, None]
        if tr.sum() < 800: continue
        w = np.full(tr.sum(), 1 / 4.6 / 4.2); mod = LogisticRegression(C=c, max_iter=200).fit(F[tr], (yy[tr] > 0) * 1, sample_weight=w); u = yy[tr]; te = (ix >= t) & (ix < (marks[q + 1] if q + 1 < len(marks) else END)); p[te] = mod.predict_proba(F[te].reshape(-1, F.shape[2]))[:, 1].reshape(-1, n); WL[te] = [u[u > 0].mean(), -u[u <= 0].mean()]
    return pd.DataFrame(p, ix, ALL).where(on), pd.DataFrame(WL, ix, ["W", "L"])
def hold(s): return s.reindex(CAL).ffill(limit=6)
def on_score(p, a, on):
    """Success chance against its own past on trend days only; neutral elsewhere."""
    s = p[a].dropna(); z = ((s - s.expanding(120).mean().shift(1)) / s.expanding(120).std().shift(1)).clip(-3, 3); return hold(z.reindex(p.index).where(on[a]).fillna(0))[z.first_valid_index():]
def U3(code, every, freeze):
    p, _ = success(every=every); q, _ = success(freeze=freeze) if freeze else (None, None); F, on, y, V, ix = trendpool(); r, n = bothsize(on_score(p, "BTC", on), on_score(p, "GLD", on)); lk = rankpool(p, y.where(on), "2005-01-01", L=63)
    if q is not None: m = bothsize(on_score(q, "BTC", on), on_score(q, "GLD", on)); r["over_frozen"] = vs(m[1], n); r["twin_eq_pp"] = m[0]["eq_pp"]
    k = lambda f: float(((f - (y > 0) * 1.) ** 2).where(on & y.notna() & f.notna())["2013":].stack().mean()); base = ((y > 0) * 1.).where(on & y.notna()).expanding().mean(); tl = {e: float(b.expected_value(np.array([1.]))["trades"]) for e in ()}
    out(code, r, n, forecast=fc(lk, "link of the success chance with the next 21 sessions on trend days, 23 markets", periods(p, y.where(on), CUTS)), extra=dict(btc=rankpool(p[["BTC"]], y.where(on)), gold=rankpool(p[["GLD"]], y.where(on)), brier=k(p), brier_frozen=k(q) if q is not None else None, frozen_link=rankpool(q, y.where(on)) if q is not None else None, learned_link_2013=rankpool(p, y.where(on)), only_btc=bothsize(on_score(p, "BTC", on), None)[0]["eq_pp"], only_gold=bothsize(None, on_score(p, "GLD", on))[0]["eq_pp"], keep_if_above_half={a: b.evaluate(b.multiply(**{m_: hold((p[A] >= .5).astype(float).where(on[A] & p[A].notna()).fillna(1.)).shift(1 + 2 * b.LAG[a])})[0])["eq_pp"] for a, A, m_ in (("btc", "BTC", "mb"), ("gold", "GLD", "mg"))}))
def MIAGOLD():
    p, WL = success(every=12); F, on, y, V, ix = trendpool(); c = .001 / (V.GLD * 21 ** .5); ev = p.GLD * WL.W - (1 - p.GLD) * WL.L - c; keep = hold((ev > 0).astype(float).where(on.GLD & ev.notna()).fillna(1.)); f = lambda k, l, cm: b.multiply(mg=k.shift(3 + l), cm=cm); n, t = f(keep, 0, 1.); M = b.mint(); av = float(keep.shift(3).reindex(M.index)[M.h_gold > 0].mean()); tw = b.multiply(mg=pd.Series(av, M.index))[0]; res = (y.GLD).where(on.GLD & (ev > 0)).dropna()[::21]; bad = (y.GLD).where(on.GLD & (ev <= 0)).dropna()[::21]; vv = float(V.GLD.mean() * 21 ** .5)
    r = b.evaluate(n, twin=tw, x2=f(keep, 0, 2.)[0], late=f(keep, 1, 1.)[0], turnover=t, capital=0., extra=dict(share_of_trend_days_kept=av, poker=b.expected_value(res.values * vv), poker_dropped=b.expected_value(bad.values * vv))); half_ = hold((p.GLD >= .5).astype(float).where(on.GLD & p.GLD.notna()).fillna(1.))
    out("MI1-A-GOLD", r, n, forecast=fc(rankpool(p[["GLD"]], y.where(on), "2005-01-01"), "link of the success chance with gold's next 21 sessions in trend", periods(p[["GLD"]], y.where(on), CUTS)), extra=dict(chance_above_half_rule=b.evaluate(f(half_, 0, 1.)[0])["eq_pp"], all_markets_kept_minus_dropped=float((y.where(on & (p.mul(WL.W, axis=0) - (1 - p).mul(WL.L, axis=0) > 0)).stack().mean() - y.where(on & (p.mul(WL.W, axis=0) - (1 - p).mul(WL.L, axis=0) <= 0)).stack().mean()))))
def FULL(code, a, A):
    """CONF-1's score trained on the trend days of the pool to end 2012, frozen. Steps .25 between .5 and 1.5; 0 when two forecasts in a row do not pay the cost."""
    F, on, y21, V, ix = trendpool(); X, Y, _, _ = pool(); R = pool_raw(); S = R.fillna(0).cumsum(); y = ((S.shift(-6) - S.shift(-1)) / (V * 5 ** .5)).clip(-4, 4); Q = np.concatenate([F[..., :11], np.log(V.values / V.expanding(250).mean().values)[..., None]], 2); Q = np.nan_to_num(Q).clip(-3, 3)
    def f(fr, st_=.25, pen=300.):
        tr = on.values & np.isfinite(y.values) & (ix < pd.Timestamp(fr) - 9 * D)[:, None]; Z, t = Q[tr], y.values[tr]; mu, sd = Z.mean(0), Z.std(0) + 1e-9; Z = (Z - mu) / sd; w = 1 / 23.; be = np.linalg.solve(w * Z.T @ Z + pen * np.eye(Z.shape[1]), w * Z.T @ (t - t.mean())); pt = t.mean() + Z @ be; p = pd.Series(t.mean() + ((Q[:, ALL.index(A)] - mu) / sd) @ be, ix); bad = p * V[A] * 5 ** .5 < b.COST[a]; bad = bad & bad.shift(1, fill_value=False); m = np.clip(np.round((1 + (p - pt.mean()) / pt.std() * st_) * 4) / 4, .5, 1.5).where(~bad, 0.).where(on[A] & V[A].notna(), 1.); return p, hold(m)
    p, m = f("2013-01-01"); g = lambda m, l, c: b.multiply(**{"mb" if a == "btc" else "mg": m.shift(1 + l + 2 * b.LAG[a])}, cm=c); M = b.mint(); n, t = g(m, 0, 1.); h = M["h_" + a] > 0; s = str(max(V[A].first_valid_index(), pd.Timestamp("2015-07-20")))[:10]; av = float(m.shift(1 + 2 * b.LAG[a]).reindex(M.index)[s:][h[s:]].mean()); r = b.evaluate(n, twin=b.multiply(**{"mb" if a == "btc" else "mg": pd.Series(av, M.index)})[0], x2=g(m, 0, 2.)[0], late=g(m, 1, 1.)[0], start=s, turnover=t, capital=0., extra=dict(average_multiple=av))
    yo = y.where(on)[[A]]; lk = rankpool(p.to_frame(A), yo, "2013-01-01"); out(code, r, n[s:], forecast=fc(lk, "link of the frozen score with the next 5 sessions on trend days", periods(p.to_frame(A), yo, CUTS[1:])), extra=dict(neighbours={k: b.evaluate(g(f(*v)[1], 0, 1.)[0], start=s)["eq_pp"] for k, v in {"strength .1": ("2013-01-01", .1), "strength .5": ("2013-01-01", .5), "penalty 100": ("2013-01-01", .25, 100.), "penalty 1000": ("2013-01-01", .25, 1000.)}.items()}))
# ---------------------------------------------------------------- engines on own panels
def holdbook(w, asset):
    """Own long/short holding decided at the end of day d, as a stream."""
    z = w.dropna().reindex(CAL).ffill(limit=6).dropna(); r = b.rets()[asset].reindex(z.index).fillna(0)
    if asset == "gold": g = fut("GC").reindex(z.index).fillna(0); r = np.expm1(g)                       # long history: futures without contract jumps
    return lambda l, c: ((lambda h: (h * r - h.diff().abs().fillna(0) * b.COST[asset] * c, float(h.diff().abs().mean() * 365)))(z.shift(1 + l + b.LAG[asset]).fillna(0)))
def TMLEARN():
    os.chdir("/home/user/wt/ll06yn/research/gold"); sys.path[:0] = ["/home/user/wt/ll06yn/research/timemachine", "/home/user/wt/ll06yn/research/gold"]; import engine, sim, study_gold as SG, datetime as dt
    bd = lambda w, D_: pd.Series(w, pd.DatetimeIndex(pd.to_datetime(D_.days)) - D); D1 = sim.Data("btc"); E1 = engine.simulate("btc", D=D1, start_date=dt.date(2017, 1, 1)); D2 = SG.GoldLH(); E2 = engine.simulate("gold", D=D2, start_date=dt.date(2005, 1, 3)); L, Z = {}, {}
    for a, E, D_, s in (("btc", E1, D1, "2017-01-01"), ("gold", E2, D2, "2005-01-03")): L[a] = band(bd(E["w_l"], D_)[s:]); Z[a] = band(bd(E["w_f"], D_)[s:])
    k = lambda W: joined(holdbook(W["btc"], "btc"), holdbook(W["gold"], "gold")); r, n = stream(k(L), k(Z)); sep = {a: (lambda x, y: dict(learner=alone(x), frozen=alone(y), learner_minus_frozen=b.gain(*(q[max(x.index[0], y.index[0]):] for q in (y, x)))))(holdbook(L[a], a)(0, 1.)[0], holdbook(Z[a], a)(0, 1.)[0]) for a in L}; ad = {a: [sum(c["adopted"] for c in E["cps"][1:]), len(E["cps"]) - 1] for a, E in (("btc", E1), ("gold", E2))}
    P, G = btc_panel(), gold_panel(); lk = {}
    for a, E, D_, Q, s in (("btc", E1, D1, P, "2017-01-01"), ("gold", E2, D2, G, "2005-01-03")): lk[a] = [own_link(bd(q, D_), Q[1], s) for q in (E["s_l"], np.nan_to_num(E["Fm"]) @ E["prior"])]
    out("TM-LEARN", r, n, forecast=fc(lk["gold"][0], "link of the learning engine's score with gold's next 5 sessions, 2005 on", [dict(name=a, value=v[0]["link"], se=v[0]["se"]) for a, v in lk.items()]), extra=dict(adopted_of_checkpoints=ad, separately=sep, links_learner_frozen=lk))
def RLS():
    B, G = btc_panel(), gold_panel(); S, Z = {}, {}; lk = {}
    for a, P in (("btc", B), ("gold", G)): f = pd.Series(rls(P[0].values, P[1].values, H_=6 if a == "btc" else 8), P[0].index); z = own_ridge(P, "frozen", FZ[a]); S[a], Z[a] = score(f), score(z); lk[a] = [own_link(f, P[1], "2015-07-20" if a == "btc" else "2005-01-01"), own_link(z, P[1], "2019-01-01" if a == "btc" else "2013-01-01")]
    s = "2019-06-01"; k = lambda W: joined(*(dirbook(W[a][s:], a) for a in W)); r, n = stream(k(S), k(Z)); q = {}
    for lam in (.995, .999): T = {a: score(pd.Series(rls(P[0].values, P[1].values, lam, H_=6 if a == "btc" else 8), P[0].index)) for a, P in (("btc", B), ("gold", G))}; q[lam] = stream(k(T))[0]["eq_pp"]
    full = joined(*(dirbook(S[a], a) for a in S))(0, 1.)[0]; out("TM-RLS", r, n, forecast=fc(lk["gold"][0], "link of the daily learner with gold's next 5 sessions, 2005 on", [dict(name=a, value=v[0]["link"], se=v[0]["se"]) for a, v in lk.items()]), extra=dict(links_learner_frozen=lk, neighbours=q, learner_full_history=alone(full)))
def hedgew(R, eta=10., look=90, lag=2): S = R.rolling(look, min_periods=20).sum().shift(lag); w = np.exp(eta * S.sub(S.max(axis=1), axis=0)); return w.div(w.sum(axis=1), axis=0).fillna(1 / R.shape[1])
def BANDIT():
    M = b.mint(); A = M[["btc", "gold"]]
    def f(l, c, eta=10., look=90): w = hedgew(A, eta, look, 2 + l); ch = w.diff().abs().fillna(0); return w.btc * M.btc + w.gold * M.gold + .5 * M.carry - c * (ch.btc * M.h_btc * b.COST["btc"] + ch.gold * M.h_gold * b.COST["gold"]), w, float((ch.btc * M.h_btc + ch.gold * M.h_gold).mean() * 365)
    n, w, t = f(0, 1.); m = w.mean(); tw = m.btc * M.btc + m.gold * M.gold + .5 * M.carry; r = b.evaluate(n, twin=tw, x2=f(0, 2.)[0], late=f(1, 1.)[0], turnover=t, capital=0., extra=dict(average_weights=m.to_dict())); d = (A.btc - A.gold); past = d.rolling(90).sum().shift(2); fut_ = d.rolling(30).sum().shift(-29)
    out("TM-BANDIT", r, n, forecast=fc(b.link(past, fut_), "does the better half of the last 90 days do better in the next 30", [dict(name=a, value=u["link"], se=u["se"]) for a, i in (("2015-2019", slice("2015", "2019")), ("2020-2025", slice("2020", "2025"))) for u in [b.link(past[i], fut_[i])]]), extra=dict(neighbours={f"eta{e} look{k}": b.evaluate(f(0, 1., e, k)[0])["eq_pp"] for e, k in ((5, 90), (20, 90), (10, 30), (10, 250))}))
# ---------------------------------------------------------------- volatility
@functools.lru_cache(None)
def tech1(): return pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", filters=[("m", "in", [m + "=F" for m in FUT] + ["GLD", "^GSPC"])])
def ohlc(m):
    """High, low, close, volume. Shares future: index range (its own range is not in the free files); NQ has none and stays empty."""
    if m == "BTC": a = pd.DataFrame({k: store("y_btc", k) for k in ("high", "low", "close", "volume")}); a = a[(a.index >= "2014-09-17") & (a.index.dayofweek < 5)]
    else: t = tech1(); a = t[t.m == {"GLD": "GLD", "ES": "^GSPC"}.get(m, m + "=F")].set_index("date").sort_index().rename(columns=dict(h="high", l="low", c="close", v="volume")); a = a[~a.index.duplicated(keep="last")]; a = a[a.index.dayofweek < 5]
    return a[(a.close > 0)]
@functools.lru_cache(None)
def volpanel():
    R = pool_raw(); ix = R.index; PK = {}; VO = {}
    for m in ALL: a = ohlc(m); h, l = a.high, a.low; pk = (np.log(h / l) ** 2 / (4 * np.log(2))).where((h > l) & (l > 0)); PK[m] = pk.reindex(ix); v = a.volume.where(a.volume > 0) if "volume" in a else pd.Series(np.nan, a.index); VO[m] = np.log(v / v.rolling(60, min_periods=20).median()).clip(-3, 3).reindex(ix)
    PK = pd.DataFrame(PK); r2 = R ** 2; rv = ((PK + r2) / 2).where(PK.notna() & R.notna()); rv = rv.clip(lower=rv.rolling(250, min_periods=60).median() * .02); return rv.where(rv > 0), pd.DataFrame(VO), R
def VVFULL():
    rv, VO, R = volpanel(); ix = rv.index; L = np.log(rv); mu = L.expanding(250).mean().shift(1); h = lambda k: np.log(rv.rolling(k, min_periods=max(1, k // 2)).mean()) - mu; H1 = [h(1), h(5), h(22)]; y = (L.shift(-1) - mu); act = rv.shift(-1); vx = np.log(store("y_vix_lh").reindex(ix)); same = lambda s: pd.DataFrame(np.repeat(np.asarray(s)[:, None], len(ALL), 1), ix, ALL); ev = pd.Series(0., ix)
    for n in ("e_cpi_release", "e_nfp_release", "e_fomc_release"): d = pd.to_datetime(pd.read_csv(f"{STORE}/{n}.csv.gz").t.str[:10]); nx = ix.to_series().shift(-1); ev += nx.isin(d).astype(float).values
    zz_ = lambda s: ((s - s.rolling(504, min_periods=120).mean()) / s.rolling(504, min_periods=120).std()).clip(-3, 3); xs = [same(zz_(vx)), same((vx - vx.shift(5)).clip(-1, 1)), VO, same(zz_(np.log(rv.ES.rolling(10).mean()))), same(zz_(np.log(rv["6E"].rolling(10).mean()))), cz("n", 0, ix).abs(), same(ev.clip(upper=1))]
    def f(cols):
        Z = np.stack([np.ones(L.shape)] + [c.reindex(columns=ALL).values for c in cols], 2); Z[..., 4:] = np.nan_to_num(Z[..., 4:]); ok = np.isfinite(Z).all(2); P = np.full(L.shape, np.nan)
        for yr in range(2005, 2026):
            tr = ok & np.isfinite(y.values) & (ix < pd.Timestamp(f"{yr}-01-01") - 3 * D)[:, None]; te = ix.year == yr; A = Z[tr]; be = np.linalg.solve(A.T @ A + 20 * np.eye(A.shape[1]), A.T @ y.values[tr]); s = np.mean(np.exp(y.values[tr] - A @ be)); P[te] = np.where(ok[te], np.exp(Z[te] @ be) * s * np.exp(mu.values[te]), np.nan)
        return pd.DataFrame(P, ix, ALL)
    a, c = f(H1), f(H1 + xs); ql = lambda p: (act / p - np.log(act / p) - 1).clip(upper=50); d = (ql(a) - ql(c)); res = lossgain(d); ratio = (a / c) ** .5; ratio = ratio.rolling(5, min_periods=1).mean()
    r, n = scaled_halves(ratio); per = [dict(name=f"{x[:4]}-{z[:4]}", value=q["gain"], se=q["se"]) for x, z in CUTS for q in [lossgain(d[x:z])]]; out("VV-FULL", r, n, forecast=dict(kind="lower forecast loss (QLIKE) of the full model, 23 markets", improvement=res["gain"], se=res["se"], p=res["p"], n=res["n"], base_loss=float(ql(a).stack().mean()), periods=per), extra=dict(btc=lossgain(d[["BTC"]]), gold=lossgain(d[["GLD"]]), markets_better=float((d.mean() > 0).mean()), loss_of_price_only=float(ql(a).stack().mean())))
def lossgain(d, L=63): s, n = d.sum(axis=1).values, d.notna().sum(axis=1).values.astype(float); T = len(s); g = np.random.default_rng(4); i = g.integers(0, T - L, (3000, T // L)); C, N = np.r_[0, np.cumsum(np.nan_to_num(s))], np.r_[0, np.cumsum(n)]; B = (C[i + L] - C[i]).sum(1) / np.maximum((N[i + L] - N[i]).sum(1), 1); v = np.nansum(s) / n.sum(); return dict(gain=float(v), se=float(B.std()), p=float(st.norm.sf(v / B.std())), n=int(n.sum()))
def scaled_halves(ratio, **k):
    """Both halves times (base volatility / new volatility): a lower forecast gives a larger holding."""
    M = b.mint(); f = lambda l, c: b.multiply(hold(ratio.BTC).shift(1 + l), hold(ratio.GLD).shift(3 + l), cm=c); n, t = f(0, 1.); av = {a: float(hold(ratio[A]).shift(q).reindex(M.index)[M["h_" + a] > 0].mean()) for a, A, q in (("btc", "BTC", 1), ("gold", "GLD", 3))}; tw = b.multiply(pd.Series(av["btc"], M.index), pd.Series(av["gold"], M.index))[0]; return b.evaluate(n, twin=tw, x2=f(0, 2.)[0], late=f(1, 1.)[0], turnover=t, capital=0., extra=dict(average_multiple=av)), n
def ELEARN():
    R = pool_raw(); ix = R.index; HL = (10, 20, 40, 80); r2 = (R ** 2); V = {h: r2.ewm(halflife=h, min_periods=60).mean() for h in HL}; act = r2.shift(-1); sc = {h: .5 * (np.log(V[h]) + act / V[h]) for h in HL}
    def comb(learn, mem=126):
        S = {h: sc[h].shift(1).fillna(0).ewm(alpha=1 - .5 ** (1 / mem), adjust=False).mean() / (1 - .5 ** (1 / mem)) for h in HL}; m = pd.concat(S).groupby(level=1).min(); W = {h: np.exp(-(S[h] - m)) for h in HL}; t = sum(W.values()); W = {h: W[h] / t for h in HL}
        if not learn: W = {h: W[h].mask(np.repeat((W[h].index > "2012-12-31")[:, None], W[h].shape[1], 1)).ffill() for h in HL}; W = {h: W[h].assign(BTC=W[h].drop(columns=["BTC"]).mean(axis=1)) for h in HL}     # Bitcoin starts later: average of the frozen weights of the others
        return sum(W[h] * V[h] for h in HL)
    a, c = comb(False), comb(True); ql = lambda p: (np.log(p) + act / p).where(act.notna()); d = (ql(a) - ql(c))["2013-01-01":].clip(-50, 50); res = lossgain(d); r, n = scaled_halves(((a / c) ** .5)); per = [dict(name=f"{x[:4]}-{z[:4]}", value=q["gain"], se=q["se"]) for x, z in CUTS[1:] for q in [lossgain(d[x:z])]]; r["over_frozen"] = {k: r["over_twin"][k] for k in ("gain", "se", "p", "lo", "hi")}
    out("MI1-E-LEARN", r, n, forecast=dict(kind="lower forecast loss with learned volatility weights, 23 markets, 2013 on", improvement=res["gain"], se=res["se"], p=res["p"], n=res["n"], periods=per), extra=dict(btc=lossgain(d[["BTC"]]), gold=lossgain(d[["GLD"]]), equal_weights_minus_learned=lossgain((ql(sum(V.values()) / 4) - ql(c))["2013-01-01":].clip(-50, 50)), neighbours={m_: lossgain((ql(a) - ql(comb(True, m_)))["2013-01-01":].clip(-50, 50))["gain"] for m_ in (63, 252)}))
# ---------------------------------------------------------------- whole-distribution decision, experts, planner
def px(a): return (btc_px() if a == "btc" else np.exp(fut("GC").fillna(0).cumsum()))
def edist(p, a, cost, tgt, ppy, lag, band_=.1, sr0=.3, tau=.3, fund=.03, start=400):
    """Growth-best holding: premium per trend state (posterior), forgetting volatility, past outcome shape, cost over the expected stay, 5% shortfall cap."""
    l = np.log(np.asarray(p, float)); r = np.r_[0, np.diff(l)]; n = len(r); s = pd.Series(r); v = np.sqrt((s ** 2).ewm(halflife=30, min_periods=30).mean()).values; on = np.zeros(n, int)
    if a == "btc": on[30:] = l[30:] > l[:-30]
    else: q = pd.Series(np.exp(l)); on = np.nan_to_num((q.rolling(50).mean() > q.rolling(200).mean()).values).astype(int)
    w = np.full(n, np.nan); cur = 0.; G = np.round(np.arange(0, .8501, .05), 2); z1 = np.r_[r[1:] / np.maximum(v[:-1], 1e-6), np.nan]; l5 = np.r_[l[5:] - l[:-5], np.full(5, np.nan)]; z5 = l5 / (np.maximum(v, 1e-6) * 5 ** .5); qs = (np.arange(60) + .5) / 60; x5, w5 = np.polynomial.hermite_e.hermegauss(5); w5 = w5 / w5.sum(); k = 1 / tau ** 2; R = None
    for t in range(start, n):
        if (t - start) % 21 == 0:
            i = np.arange(260 if a == "gold" else 60, t - 6 - lag); post = {}
            for st_ in (0, 1): j = i[on[i] == st_]; m = np.clip(z1[j + lag], -6, 6); y = max(len(j) / ppy, .01); post[st_] = ((sr0 * k + m.mean() * ppy ** .5 * y) / (k + y) if len(j) else sr0, (k + y) ** -.5)
            sh = {}; ch = np.flatnonzero(np.diff(on[:t + 1])); stay = max(len(i) / max(len(ch), 1), 5)
            for st_ in (0, 1): j = i[on[i] == st_]; j = j if len(j) >= 250 else i; q = np.quantile(z5[j], qs); sh[st_] = q - q.mean()
        s_ = on[t]; mu, sd = post[s_]; X = np.maximum(((mu + sd * x5) * v[t] * 5 / ppy ** .5)[:, None] + v[t] * 5 ** .5 * sh[s_][None], -.95); pw = np.repeat(w5[:, None] / 60, 60, 1); f = fund * 5 / ppy; U = (np.log1p(G[:, None, None] * (X - f)) * pw).sum((1, 2)) * min(stay, 63) / 5 - cost * np.abs(G - cur); x = X.ravel(); o = np.argsort(x); cw = np.cumsum(pw.ravel()[o]); es = -x[o][cw <= .05].mean() if (cw <= .05).any() else .01; cap = min(.85, 2.0627 * tgt * (5 / ppy) ** .5 / max(es, 1e-4)); ok = (G <= cap + 1e-9) & ((np.abs(G - cur) >= band_ - 1e-9) | (G == 0) | (np.abs(G - cur) < 1e-9)); ok = ok if ok.any() else (G == 0); cur = G[np.argmax(np.where(ok, U, -9e9))]; w[t] = cur
    return w
def EDIST():
    g = {}; W = lambda **k: {a: pd.Series(edist(px(a).values, a, b.COST[a], *OWN[a], b.LAG[a], fund=.03 if a == "btc" else 0., start=280 if a == "btc" else 1250, **k), px(a).index).dropna() for a in ("btc", "gold")}; w = W(); T = dict(btc=rulehold("btc"), gold=rulehold("gold")); r, n = replace(w["btc"], w["gold"], T); out("MI1-E-DIST", r, n, extra=dict(btc_only=replace(w["btc"], None, dict(btc=T["btc"]))[0], gold_only=replace(None, w["gold"], dict(gold=T["gold"]))[0]["eq_pp"], neighbours={str(s): (lambda q: replace(q["btc"], q["gold"])[0]["eq_pp"])(W(sr0=s)) for s in (.15, .6)}))
def experts_hold(p, eta=None, share=1 / 250, cost=.001, lag=1, equal=False):
    """Fixed-share weights over five simple Bitcoin rules on [paths, days] prices; result per rule in volatility units after costs, known a day later."""
    p = np.atleast_2d(p); n, T = p.shape; ma = lambda k: pd.DataFrame(p.T).rolling(k).mean().values.T; mom = lambda k: np.c_[np.zeros((n, k)), (p[:, k:] > p[:, :-k])]; E = np.stack([mom(30), mom(91), np.nan_to_num(ma(50) > ma(200)), np.ones((n, T)), np.zeros((n, T))]).astype(float); r = np.c_[np.zeros(n), p[:, 1:] / p[:, :-1] - 1]; v = pd.DataFrame(r.T).ewm(halflife=20, min_periods=20).std().bfill().values.T; w = np.full((5, n), .2); eta = eta if eta is not None else (8 * np.log(5) / 1000) ** .5; out_ = np.zeros((n, T))
    for t in range(T):
        out_[:, t] = (w * E[:, :, t]).sum(0)
        if t >= 1 and not equal: g = (E[:, :, t - 1] * r[:, t] - cost * np.abs(E[:, :, t - 1] - E[:, :, max(t - 2, 0)])) / np.maximum(v[:, t - 1], 1e-6); w = w * np.exp(eta * np.clip(g, -3, 3) / 6 * 6); w = w / w.sum(0); w = (1 - share) * w + share / 5
    return out_
def EOTHERS():
    p = btc_px(); s = ownsize("btc").reindex(p.index, method="ffill"); f = lambda **k: band((pd.Series(experts_hold(p.values, **k)[0], p.index) * s).fillna(0)); T = dict(btc=rulehold("btc")); r, n = replace(f(), None, T); pr, _ = success(every=12); F, on, y, V, ix = trendpool(); th = band((hold((pr.BTC >= .5).astype(float).where(on.BTC, 0.)).reindex(p.index).fillna(0) * s).fillna(0)); X = btc_panel()[0]; vt = X.mean(axis=1); av = band((s * np.clip(.5 + vt, 0, 1)).fillna(0)); P = replace(f(equal=True), None, T)[0]; out("MI1-E-OTHERS", r, n, extra=dict(chance_threshold=replace(th, None, T)[0]["eq_pp"], many_clue_average=replace(av, None, T)[0]["eq_pp"], equal_mix_of_the_five_rules=P["eq_pp"], neighbours={str(e): replace(f(eta=e), None)[0]["eq_pp"] for e in (.05, .3)}))
def plan(l, x, yr, lag, prior=None, cost=.001, gam=4., cash=0., first=None, w0=120, live=None, iters=400):
    """EIGHT-1's planner. prior(year) -> 12 state averages used in place of the market's own grand average."""
    r = np.r_[0, np.diff(l)]; s = pd.Series(r); v = np.sqrt((s ** 2).ewm(halflife=20, adjust=False).mean()).values; z = np.zeros(len(r)); z[1:] = np.clip(r[1:] / np.maximum(v[:-1], 1e-6), -5, 5); s60 = s.rolling(60).std().values; mom = np.r_[np.full(30, np.nan), (l[30:] - l[:-30])] / (v * 30 ** .5); q_ = np.digitize(np.nan_to_num(mom), [-1, -.3, 0, .3, 1]) * 2 + (v > np.nan_to_num(s60, nan=9)).astype(int)
    if live == "states": return q_, z
    A = np.array([0, 1 / 3, 2 / 3, 1.]); o = np.full(len(l), np.nan); cur = None; a = 0
    for i in range(first, len(l)):
        if yr[i] != cur:
            cur = yr[i]; k = np.arange(w0, i - 1 - lag); mu0 = np.full(12, z[k + 1 + lag].mean()) if prior is None else prior(cur); fr = np.bincount(q_[k], minlength=12) / len(k); nn = np.bincount(q_[k], minlength=12); mu = (np.bincount(q_[k], z[k + 1 + lag], 12) + 250 * mu0) / (nn + 250); T = np.zeros((12, 12)); np.add.at(T, (q_[k], q_[k + 1]), 1); T = (T + 5 * fr) / (T.sum(1, keepdims=True) + 5); rew = A[None] * x * mu[:, None] - gam / 2 * (A[None] * x) ** 2 - cash * A[None]; W = np.zeros((12, 4)); C = cost * np.abs(A[None, :, None] - A[None, None, :])
            for _ in range(iters): U = rew + .98 * (T @ W); W = (U[:, None, :] - C.transpose(0, 2, 1)).max(2)
            U = rew + .98 * (T @ W)
        a = int(np.argmax(U[q_[i]] - cost * np.abs(A - A[a]))); o[i] = A[a]
    return o
@functools.lru_cache(None)
def statemeans():
    """Average next-day result (volatility units) by planner state, every market, cumulative by year."""
    R = pool_raw(); T = {}
    for m in ALL:
        r = R[m].dropna(); q, z = plan(r.cumsum().values, 0, None, 0, live="states"); d = pd.DataFrame(dict(q=q[120:-2], z=z[122:], y=r.index.year[122:])); T[m] = d.groupby(["y", "q"]).z.agg(["sum", "size"])
    return T
def PLAN(code, a, A):
    p = px(a); l = np.log(p.values); yr = p.index.year; lag = b.LAG[a]; X = dict(btc=.0209, gold=.00756)[a]; T = statemeans()
    def prior(y): t = pd.concat([T[m][T[m].index.get_level_values(0) < y] for m in ALL if m not in ((A,) if a == "btc" else ("GLD", "GC"))]).groupby(level=1).sum().reindex(range(12)).fillna(0); g = t["sum"].sum() / t["size"].sum(); return ((t["sum"] + 2000 * g) / (t["size"] + 2000)).values
    fi = int(np.searchsorted(p.index, pd.Timestamp("2016-01-01" if a == "btc" else "2005-01-01"))); s = ownsize(a).reindex(p.index, method="ffill"); h = lambda **k: band((pd.Series(plan(l, X, yr, lag, first=fi, **k), p.index) * s).dropna()); w = h(prior=prior); T_ = {a: rulehold(a)}; rp = lambda w: replace(w if a == "btc" else None, w if a == "gold" else None, T_); r, n = rp(w); o = rp(h())[0]; al = rp(band(s.iloc[fi:]))[0]; out(code, r, n, extra=dict(always_in_the_market=dict(eq_pp=al["eq_pp"], over_rule=al["over_frozen"]), share_of_full_size=float((w / s).mean()), original_planner=dict(eq_pp=o["eq_pp"], se=o["se"], over_rule=o["over_frozen"]), neighbours={f"risk aversion {g}": rp(h(prior=prior, gam=g))[0]["eq_pp"] for g in (2., 8.)}))
def S2V1():
    os.chdir("/home/user/wt/e8/research/ideal/v1"); sys.path[:0] = ["/home/user/wt/e8/research/ideal/v1", "/home/user/wt/e8/research/ideal/sim"]; import final as Z
    P = {k: v.reshape(1, -1) for k, v in Z.WK["full"].items()}; k = next(i for i, d in enumerate(Z.Db.days) if i > 5 and d.weekday() == 0); days = pd.DatetimeIndex(pd.to_datetime(Z.Db.days[k:k + P["rb"].shape[1]])); A = {(m, c): pd.Series(Z.run(P, m, Z.LOW, c)["acc"][0], days)["2015-07-20":] for m in Z.MODELS for c in (1., 2.)}; old = b.mint
    def ev(o, n, n2=None):
        M = old(); fake = M.copy(); fake["best"] = A[o, 1.].reindex(M.index).fillna(0); b.mint = lambda *a, **k: fake
        try: return b.evaluate(A[n, 1.], x2=None if n2 is None else A[n, 2.] - (A[o, 2.] - A[o, 1.]), turnover=None, capital=0.)
        finally: b.mint = old
    r = ev("today", "v1", 1); r["compared_with"] = "the rule version 1 replaced, NOT best MINT (which already contains version 1)"; e = {f"{o} -> {n}": {k: v for k, v in ev(o, n).items() if k in ("eq_pp", "se", "p", "lo", "hi", "raw_pp", "worst_fall_mint", "worst_fall_new")} for o, n in (("today", "v1"), ("today", "v1_low"), ("today_low", "v1_low"))}; M = old().best; e["best MINT over version 1 alone"] = b.gain(A["v1_low", 1.].reindex(M.index).fillna(0), M); out("S2-V1", r, None, extra=e)
JOB = {"U3-ML": lambda: U3("U3-ML", 12, None), "U3-LEARN": lambda: U3("U3-LEARN", 3, "2013-01-01"), "MI1-A-GOLD": MIAGOLD, "FULLMODEL-BTC": lambda: FULL("FULLMODEL-BTC", "btc", "BTC"), "FULLMODEL-GOLD": lambda: FULL("FULLMODEL-GOLD", "gold", "GLD"), "TM-LEARN": TMLEARN, "TM-RLS": RLS, "TM-BANDIT": BANDIT, "VV-FULL": VVFULL, "MI1-E-LEARN": ELEARN, "MI1-E-DIST": EDIST, "MI1-E-OTHERS": EOTHERS, "PLANNER-BTC": lambda: PLAN("PLANNER-BTC", "btc", "BTC"), "PLANNER-GOLD": lambda: PLAN("PLANNER-GOLD", "gold", "GLD"), "S2-V1": S2V1}
if __name__ == "__main__":
    for c in (sys.argv[1:] or JOB):
        try: JOB[c]()
        except Exception as e: import traceback; print("ERR", c); print(traceback.format_exc()[-900:])
        os.chdir("/tmp/work/mind")
