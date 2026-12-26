"""Group A: clues and learners that size, direct or replace MINT's own two halves. usage: run_a.py [codes]"""
from core import *
RES = "/tmp/work/mind/res"; os.makedirs(RES, exist_ok=True)
def out(code, r, n, **k):
    if r is not None: show(code, r)
    if n is not None: n.to_frame("r").to_parquet(f"{RES}/{code}.parquet")
    json.dump(b.clean(dict(real=r, **k)), open(f"{RES}/{code}.json", "w"), indent=1)
    for a in ("forecast", "extra"):
        if a in k: print("   ", a, json.dumps(b.clean(k[a]))[:900], flush=True)
own_ridge = lambda P, mode, freeze, pen=PEN, **k: pd.Series(ridge(P[0].values, P[1].values, P[0].index, mode, freeze, pen, w=1 / H, **k)[0], P[0].index)
FZ = dict(btc="2018-12-31", gold="2012-12-31")
def neigh(f, vals): return {str(v): f(v)["eq_pp"] for v in vals}
def sized(zb=None, zg=None, tb=None, tg=None, **k):
    """Size format with a twin clue (frozen or no-learning) on the same days."""
    zb, zg, tb, tg = [None if z is None else score(z) for z in (zb, zg, tb, tg)]; r, n = bothsize(zb, zg, **k)
    if tb is not None or tg is not None: m = bothsize(tb, tg, **k); r["over_frozen"] = vs(m[1], n); r["twin_eq_pp"] = m[0]["eq_pp"]
    return r, n
gb = lambda f: (f["BTC"], f["GLD"])
def vote(sg=(1, 1, 1, -1, 1, -1, 1, -1, -1, -1)):
    """Fixed-sign equal vote of the ten pool clues, no learning (signs: V2-SIGNALS table; hedgers, calm, dollar, fear by theory)."""
    X, Y, V, ix = pool(); return pd.DataFrame((X * np.array(sg)).mean(2), ix, ALL).where(V.notna())
def UMIND():
    f, W = pool_fc("monthly"); v = vote(); r, n = sized(*gb(f), *gb(v)); Y = pool()[1]; F = fc(rankpool(f[["BTC", "GLD"]], Y, "2013-01-01"), "link of the judge with the next 5 days, Bitcoin and gold", periods(f[["BTC", "GLD"]], Y, CUTS[1:])); a = rankpool(f, Y, "2013-01-01"); q = lambda p: sized(*gb(pool_fc("monthly", pen=p)[0]))[0]
    out("U-MIND", r, n, forecast=F, extra=dict(all_23_markets_link=a, separate_rules_link=rankpool(v, Y, "2013-01-01"), neighbours=neigh(q, (100, 1000)), weights_last=dict(zip(CL, W[0, -1].round(4))), direction_btc=b.apply_clue(score(f.BTC), "btc", "direction")["eq_pp"]))
def knn(k=100, size=False):
    X, Y, V, ix = pool(); wk = np.flatnonzero(np.r_[True, ix.to_period("W")[1:] != ix.to_period("W")[:-1]]); Z = X[wk].astype(np.float32); y = Y.values[wk] if not size else np.log(np.abs(Y.values[wk]) + .1); n = len(ALL); F = np.full((len(wk), n), np.nan)
    for t in range(260, len(wk)):
        A = Z[:t - 2].reshape(-1, len(CL)); o = y[:t - 2].reshape(-1); j = np.isfinite(o); A, o = A[j], o[j]
        d = ((Z[t][:, None] - A[None]) ** 2).sum(2); i = np.argpartition(d, k, axis=1)[:, :k]; F[t] = o[i].mean(1)
    return pd.DataFrame(F, ix[wk], ALL).where(V.iloc[wk].notna()), pd.DataFrame(y, ix[wk], ALL)
def S6H8():
    f, y = knn(); daily = f.reindex(pool()[3]).ffill(limit=5); r, n = sized(*gb(daily)); F = fc(rankpool(f[FUT], y, "2008-01-01", L=13), "link of similar past weeks with the next 5 days, 21 futures", periods(f[FUT], y, [("2008-01-01", "2016-12-31"), ("2017-01-01", "2025-06-30")])); s, ys = knn(size=True); X, Y, V, ix = pool(); vr = pd.DataFrame(X[..., CL.index("volchg")], ix, ALL).reindex(s.index)
    out("S6-H8", r, n, forecast=F, extra=dict(size_of_move_link=rankpool(s[FUT], ys, "2008-01-01", L=13), size_link_of_recent_volatility=rankpool(vr[FUT], ys, "2008-01-01", L=13), btc_gold_link=rankpool(f[["BTC", "GLD"]], y, "2013-01-01", L=13), neighbours=neigh(lambda k: sized(*gb(knn(k)[0].reindex(ix).ffill(limit=5)))[0], (50, 200))))
def goldclue(code, z, alone_=None):
    X, y, v = gold_panel(); s = score(z); r = b.apply_clue(s, "gold", "size"); n = series(s, "gold"); F = own_link(z, y, "2004-01-01"); per = [dict(name=f"{a[:4]}-{c[:4]}", value=q["link"], se=q["se"]) for a, c in CUTS for q in [own_link(z, y, a, c)]]; out(code, r, n, forecast=fc(F, "link with gold's next 5 sessions, 2004-2025", per), extra=dict(each_alone={k: [b.apply_clue(score(X[k]), "gold", "size")["eq_pp"], own_link(X[k], y, "2004-01-01")["link"]] for k in (alone_ or [])}, neighbours={q: b.apply_clue(s, "gold", q)["eq_pp"] for q in ("filter", "derisk", "boost", "direction")}))
def series(s, asset, fmt="size"):
    s = s.dropna()
    if fmt == "direction": return b.add_stream(b._direction(s, b.rets()[asset].reindex(s.index).fillna(0), b.COST[asset], b.LAG[asset], 1.)[0])[0]
    return bothsize(s if asset == "btc" else None, s if asset == "gold" else None, fmt)[1]
def GMACRO(): X = gold_panel()[0]; goldclue("GOLD-MACRO", (X.dollar3m + X.real3m) / 2, ["dollar3m", "real3m"])
def G7():
    X = gold_panel()[0]; l = fut("GC").fillna(0).cumsum(); sg = pd.DataFrame({k: np.sign(l - l.shift(k)) for k in (21, 63, 252)}).mean(axis=1); z = pd.concat([sg, X.ma, np.sign(X.real3m), np.sign(X.dollar3m), np.sign(X.crowding), np.sign(X.calm)], axis=1).mean(axis=1).where(X.trend.notna()); goldclue("GOLD-G7", z)
def TMGOLD(): X = gold_panel()[0]; c = ["calm", "vixcalm", "dollar3m", "real3m", "crowding"]; goldclue("TM-GOLDFAC", (X[c] / X[c].expanding(250).std()).mean(axis=1), c)
def TMBTC():
    X, y, v = btc_panel(); c = ["calm", "vixcalm", "shares3m"]; z = (X[c] / X[c].expanding(180).std()).mean(axis=1); s = score(z); r = b.apply_clue(s, "btc", "size"); per = [dict(name=f"{a[:4]}-{q[:4]}", value=u["link"], se=u["se"]) for a, q in (("2015-07-20", "2019-12-31"), ("2020-01-01", "2025-06-30")) for u in [own_link(z, y, a, q)]]
    P, Y, V, ix = pool(); tr = np.sign(P[..., :3].mean(2)); ca = pd.DataFrame((-P[..., CL.index("volchg")] - P[..., CL.index("vix")]) / 2, ix, ALL); on = pd.DataFrame(tr, ix, ALL); pl = rankpool(ca.where(on != 0), Y * on, "2004-01-01")
    out("TM-BTCFAC", r, series(s, "btc"), forecast=fc(own_link(z, y), "link with Bitcoin's next 5 days", per), extra=dict(each_alone={k: [b.apply_clue(score(X[k]), "btc", "size")["eq_pp"], own_link(X[k], y)["link"]] for k in c}, calm_and_low_fear_with_trend_profit_in_23_markets=pl, neighbours={q: b.apply_clue(s, "btc", q)["eq_pp"] for q in ("filter", "derisk", "boost")}))
def GLEARN():
    f, W = pool_fc("monthly", train=FUT); g, _ = pool_fc("frozen", train=FUT); r, n = sized(None, f["GLD"], None, g["GLD"]); Y = pool()[1][["GLD"]]; a, c = rankpool(f[["GLD"]], Y), rankpool(g[["GLD"]], Y); out("GOLD-LEARN", r, n, forecast=fc(a, "link of the learning gold model with the next 5 sessions, 2013 on", periods(f[["GLD"]], Y, CUTS[1:])), extra=dict(frozen_link=c, all_futures=[rankpool(q[FUT], pool()[1]) for q in (f, g)], neighbours={p: vs(bothsize(None, score(pool_fc("frozen", train=FUT, pen=p)[0].GLD))[1], bothsize(None, score(pool_fc("monthly", train=FUT, pen=p)[0].GLD))[1])["gain"] for p in (100, 1000)}))
def V2LEARN():
    B, G = btc_panel(), gold_panel(); f = lambda m, p=PEN: (own_ridge(B, m, FZ["btc"], p), own_ridge(G, m, FZ["gold"], p)); L, Z = f("monthly"), f("frozen"); s = "2019-01-01"; r, n = sized(*L, *Z, start=s); lk = {k: {m: own_link(x, P[1], a) for m, x in (("learned", l), ("frozen", z))} for k, l, z, P, a in (("btc", L[0], Z[0], B, s), ("gold", L[1], Z[1], G, "2013-01-01"))}
    out("V2-LEARN", r, n, forecast=fc(lk["gold"]["learned"], "link of the monthly model with the next 5 sessions, gold 2013 on (Bitcoin in extra)"), extra=dict(links=lk, separately={a: sized(*(x if a == "btc" else (None, None))[:1], *((None,) if a == "btc" else (L[1],)), *((Z[0], None) if a == "btc" else (None, Z[1])), start=s)[0]["over_frozen"] for a, x in (("btc", L), ("gold", L))}, neighbours={p: (lambda q: q[0]["over_frozen"]["gain"])(sized(*f("monthly", p), *f("frozen", p), start=s)) for p in (100, 1000)}))
def REGIME():
    G = gold_panel(); reg = (G[0].calm < 0).astype(int); f = own_ridge(G, "regime", None, reg=reg, every=3); z = own_ridge(G, "frozen", FZ["gold"]); m = own_ridge(G, "monthly", None); r, n = sized(None, f, None, z); q = {p: sized(None, own_ridge(G, "regime", None, p, reg=reg, every=3))[0]["eq_pp"] for p in (100, 1000)}
    out("HYB1-REGIME", r, n, forecast=fc(own_link(f, G[1], "2005-01-01"), "link of the regime model with gold's next 5 sessions, 2005 on", [dict(name=f"{a[:4]}-{c[:4]}", value=u["link"], se=u["se"]) for a, c in CUTS for u in [own_link(f, G[1], a, c)]]), extra=dict(frozen_link=own_link(z, G[1], "2013-01-01"), regime_link=own_link(f, G[1], "2013-01-01"), one_model_monthly=own_link(m, G[1], "2013-01-01"), neighbours=q))
def INTONLY():
    e = ["shares3m", "vixcalm", "dollar3m", "real3m"]; H_ = {}; sc = {}
    for a, P in (("btc", btc_panel()), ("gold", gold_panel())):
        X, y, v = P; l = np.log(btc_px()) if a == "btc" else fut("GC").fillna(0).cumsum(); lg = 0 if a == "btc" else 1; raw = ((l.shift(-5 - lg) - l.shift(-lg)) / (v * 5 ** .5)).clip(-3, 3); rel = pd.Series(0., X.index)
        for n in ("e_cpi_release", "e_nfp_release", "e_fomc_release"): d = pd.to_datetime(pd.read_csv(f"{STORE}/{n}.csv.gz").t.str[:10]); d = d[d < END]; k = np.searchsorted(np.sort(d.values), X.index.values, side="right"); s_ = np.sort(d.values); nx = np.where(k < len(s_), s_[np.minimum(k, len(s_) - 1)], np.datetime64("2100-01-01")); rel = np.maximum(rel, ((nx - X.index.values) <= np.timedelta64(7, "D")) * 1.)
        gp = z2(np.log(store("g_gpr_1d", "gprd").rolling(7).mean() / store("g_gpr_1d", "gprd").rolling(182).mean())).reindex(X.index); Q = X[e].assign(rel=rel, war=gp, one=1.); f = own_ridge((Q, raw), "monthly", None); sc[a] = (f, raw); H_[a] = band((ownsize(a).reindex(X.index, method="ffill") * (f > 0)).where(f.notna()).fillna(0)); H_[a] = H_[a][f.first_valid_index():]
    r, n = replace(H_["btc"], H_["gold"], dict(btc=rulehold("btc"), gold=rulehold("gold"))); per = [dict(name=a, value=u["link"], se=u["se"]) for a in sc for u in [own_link(*sc[a], "2015-07-20")]]; out("HYB1-INTONLY", r, n, forecast=fc(own_link(*sc["gold"], "2005-01-01"), "link of the economic model with gold's next 5 sessions, 2005 on", per), extra=dict(btc_only=replace(H_["btc"], None)[0]["eq_pp"], gold_only=replace(None, H_["gold"])[0]["eq_pp"], alone_sharpe=b.sharpe(n)))
@functools.lru_cache(None)
def dir1(asset):
    os.environ["ROOT_"] = ""; s = importlib.util.spec_from_file_location("dir1", "/tmp/work/mind/old/research/direction/dir1.py"); m = importlib.util.module_from_spec(s); sys.path.insert(0, "/home/user/wt/ll06yn/research/timemachine/data"); s.loader.exec_module(m); return (m, *m.scores(asset))
def DIR(code, asset, h):
    m, D_, S, exh = dir1(asset); c = m.calls_from(S[h], D_["day"]); ix = pd.DatetimeIndex(D_["day"]).tz_localize(None) - D; z = pd.Series(c, ix).dropna().reindex(CAL).pipe(lambda s: s if asset == "btc" else s.ffill(limit=3)).dropna(); up = np.where(np.isfinite(D_["ret_exec"]), (D_["ret_exec"] > 0) * 1., np.nan); e, k, hit = m.eh(c, up); y = pd.Series(D_["ret_exec"].values, ix); r = b.apply_clue(z, asset, "direction"); w = pd.Series(S[h], ix); st_ = "2015-07-20" if asset == "btc" else "2004-01-01"; lk = own_link(w, y, st_); cut = "2020-01-01"; per = [dict(name=a, value=u["link"], se=u["se"]) for a, x0, x1 in (("before 2020", st_, "2019-12-31"), ("2020 on", cut, None)) for u in [own_link(w, y, x0, x1)]]
    out(code, r, series(z, asset, "direction"), forecast=fc(lk, "link of the score with the next session", per), extra=dict(excess_hit_points=100 * e, calls=k, hit=hit, neighbours=dict(raw_score_direction=b.apply_clue(w.reindex(CAL).ffill(limit=3).dropna().clip(-2.5, 2.5), asset, "direction")["eq_pp"], size=b.apply_clue(w.reindex(CAL).ffill(limit=3).dropna(), asset, "size")["eq_pp"]), alone=alone(dirbook(z, asset)(0, 1.)[0])))
def SHARESB():
    s = store("y_spx_lh"); l = np.log(s); r = l.diff(); w = l[l.index.dayofweek < 5]; m = -((w - w.shift(21)) / (w.diff().rolling(250).std() * 21 ** .5)).clip(-3, 3); z = m.reindex(CAL).ffill(limit=6)["2014-10-01":]; X, y, v = btc_panel(); r = b.apply_clue(z, "btc", "direction"); mo = lambda a, c: own_link(z, y, a, c); sg = {}
    for k in (10, 42, 63): q = -((w - w.shift(k)) / (w.diff().rolling(250).std() * k ** .5)).clip(-3, 3); sg[k] = b.apply_clue(q.reindex(CAL).ffill(limit=6)["2014-10-01":], "btc", "direction")["eq_pp"]
    out("SHARES-BTC", r, series(z, "btc", "direction"), forecast=fc(own_link(z, y), "link of minus last month's shares move with Bitcoin's next 5 days", [dict(name=f"{a[:4]}-{c[:4]}", value=u["link"], se=u["se"]) for a, c in (("2015-07-20", "2019-12-31"), ("2020-01-01", "2025-06-30")) for u in [mo(a, c)]]), extra=dict(neighbours=sg, size=b.apply_clue(z, "btc", "size")["eq_pp"]))
def TRBTC():
    f, W = pool_fc("frozen", train=FUT); z = score(f.BTC); Y = pool()[1]; r = b.apply_clue(z, "btc", "direction"); out("TRANSFER-BTC", r, series(z, "btc", "direction"), forecast=fc(rankpool(f[["BTC"]], Y, "2015-07-20"), "link of the frozen futures model with Bitcoin's next 5 sessions", periods(f[["BTC"]], Y, [("2015-07-20", "2019-12-31"), ("2020-01-01", "2025-06-30")])), extra=dict(on_the_futures=rankpool(f[FUT], Y, "2013-01-01"), neighbours={f"pen{p}": b.apply_clue(score(pool_fc("frozen", train=FUT, pen=p)[0].BTC), "btc", "direction")["eq_pp"] for p in (100, 1000)} | dict(size=b.apply_clue(z, "btc", "size")["eq_pp"]), weights=dict(zip(CL, W[0, -1].round(4)))))
JOB = {"U-MIND": UMIND, "S6-H8": S6H8, "GOLD-MACRO": GMACRO, "GOLD-G7": G7, "TM-GOLDFAC": TMGOLD, "TM-BTCFAC": TMBTC, "GOLD-LEARN": GLEARN, "V2-LEARN": V2LEARN, "HYB1-REGIME": REGIME, "HYB1-INTONLY": INTONLY, "DIR-H6": lambda: DIR("DIR-H6", "btc", "H6"), "DIR-H8": lambda: DIR("DIR-H8", "gold", "H8"), "DIR-H10": lambda: DIR("DIR-H10", "gold", "H10"), "SHARES-BTC": SHARESB, "TRANSFER-BTC": TRBTC}
if __name__ == "__main__":
    for c in (sys.argv[1:] or JOB):
        try: JOB[c]()
        except Exception as e: import traceback; print("ERR", c); traceback.print_exc()
