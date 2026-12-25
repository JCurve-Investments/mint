"""Release days, warnings and slower versions. usage: c_event.py anttrade antwidth warning slow"""
from lib import *
from a_fut import daily, onto, sd1, cotz, tbook, three, z2, fear
from sklearn.linear_model import LogisticRegression
def rel():
    O = {}
    for n in ("cpi", "nfp", "fomc"): a = pd.read_csv(f"{STORE}/e_{n}_release.csv.gz"); O[n] = pd.DatetimeIndex(sorted({pd.Timestamp(t).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None).normalize() if len(t) < 21 and "Z" not in t else pd.Timestamp(t).tz_convert("America/New_York").tz_localize(None).normalize() for t in a.t[a.t < "2025-07-01"].astype(str)}))
    return O
def gaps():
    """Project 226's release days: best estimate minus the middle of the odds, in past surprise units."""
    sys.path.insert(0, "/tmp/work/info/x/research/hybrid/anticipation"); import ant1 as A; ev, _ = A.build(); past, g = {}, []
    for e in ev:
        if e["type"] == "FOMC" or not e.get("K") or e.get("N") is None: continue
        gap, s = e["N"] - e["K"]["med"], e["A"] - e["K"]["med"]; h = past.setdefault(e["type"], []); sd = np.std(h, ddof=1) if len(h) >= 6 else np.nan; h.append(s); g.append(dict(d=pd.Timestamp(e["rdate"]), x=np.clip(-gap / sd, -2, 2), s=s, type=e["type"]))
    E = pd.DataFrame(g); assert E.d.max() < END; return E.dropna(subset=["x"]).groupby("d").x.mean()
def anttrade():
    x = gaps(); print("   days", len(x), x.index[0].date(), x.index[-1].date()); M = "ZT ZF ZN ES NQ 6E 6J SI".split(); vol = lambda r: ((r ** 2).ewm(halflife=20, min_periods=20).mean() ** .5).shift(1); Z = {}; N, N2, G = [], [], []
    for m in M + ["BTC", "GLD"]:
        r = b.rets().btc.dropna() if m == "BTC" else gret() if m == "GLD" else fut(m); v = vol(r); d = x.index.intersection(r.index); y = (r / v)[d]; c = (.001 if m == "BTC" else .0005 if m == "GLD" else fcost(m)); w = x[d]; Z[m] = dict(link=float(st.spearmanr(w, y)[0]), n=len(d), gross=float((w * y).mean()), cost=float((2 * w.abs() * c / v[d]).mean()))
        if m in M: G.append(w * y); N.append(w * y - 2 * w.abs() * c / v[d]); N2.append(w * y - 4 * w.abs() * c / v[d])
    W = {m: 1 / 3 if m in ("ZT", "ZF", "ZN") else .5 if m in ("ES", "NQ", "6E", "6J") else 1. for m in M}; w = np.array([W[m] for m in M]); f = lambda L: (pd.concat(L, axis=1) * w).sum(axis=1) / w.sum(); g, n, n2 = f(G), f(N), f(N2); yr = (x.index[-1] - x.index[0]).days / 365.25; k = len(n) / yr; s = lambda q: (lambda t: dict(sr=float(q.mean() / q.std() * k ** .5), se=float((1 / yr) ** .5), t=float(q.mean() / q.std() * len(q) ** .5), p=float(st.t.sf(q.mean() / q.std() * len(q) ** .5, len(q) - 1)), n=len(q)))(0); h = len(n) // 2
    o = dict(markets=Z, basket=dict(gross=s(g), net=s(n), net2=s(n2), halves=[float(n[:h].mean() / n.std()), float(n[h:].mean() / n.std())]), own2=dict(), days=len(x), years=yr); zero = pd.Series(0., pd.date_range("2022-01-01", END - D)); acc = {}
    for lab, km in (("gross", 0), ("net", 1), ("net2", 2)):
        T_ = 0
        for m, c, sh in (("BTC", .001, 0), ("GLD", .0005, 1)):
            r = b.rets().btc.dropna() if m == "BTC" else gret(); v = vol(r); d = x.index.intersection(r.index); q = np.clip(x[d] * .10 / 365 ** .5 / v[d], -1.5, 1.5); t = q * r[d] - 2 * q.abs() * c * km; t.index = t.index + sh * D; T_ = T_ + zero.add(t, fill_value=0) / 2
        acc[lab] = T_
    j = res.judge(acc["gross"], acc["net"], acc["net2"]); a = j.pop("account"); o["own"] = dict(real=j); a.to_frame("r").to_parquet(f"{OUT}/ANT-TRADE.parquet"); json.dump(b.clean(o), open(f"{OUT}/ANT-TRADE.json", "w"), indent=1); print("   MINT", j["eq_pp"], j["se"], "x2", j["x2cost_pp"], "gross", j["gross_pp"]); print("  ", json.dumps(b.clean(Z))); print("   basket", o["basket"])
IVS = {"S&P 500": ("VIXCLS", "GSPC"), "Nasdaq 100": ("VXNCLS", "NDX"), "Dow": ("VXDCLS", "DJI"), "gold": ("GVZCLS", "GLD"), "oil": ("OVXCLS", "USO"), "euro": ("EVZCLS", "FXE"), "emerging shares": ("VXEEMCLS", "EEM"), "silver": ("VXSLVCLS", "SLV"), "gold miners": ("VXGDXCLS", "GDX"), "energy shares": ("VXXLECLS", "XLE"), "Brazil": ("VXEWZCLS", "EWZ"), "China": ("VXFXICLS", "FXI"), "Apple": ("VXAPLCLS", "AAPL"), "Amazon": ("VXAZNCLS", "AMZN"), "Goldman": ("VXGSCLS", "GS"), "IBM": ("VXIBMCLS", "IBM"), "Google": ("VXGOGCLS", "GOOG")}
def antwidth():
    """Does the option price on the eve foretell the size of the release-day move beyond usual volatility? Forecast of the day's squared move, coefficients learned yearly on earlier release days of all markets."""
    R_ = rel(); a = R_["cpi"].union(R_["nfp"]).union(R_["fomc"]); rows = []
    for n, (iv, u) in IVS.items():
        if not os.path.exists(f"{I}/{iv}.csv"): print("   missing", n); continue
        v = fred(iv) / 100 / 252 ** .5; r = Y(u).adj.pct_change().dropna().clip(-.4, .4); q = pd.DataFrame(dict(r2=r ** 2, s5=(r ** 2).rolling(5).mean().shift(1), s22=(r ** 2).rolling(22).mean().shift(1), s66=(r ** 2).ewm(halflife=60, min_periods=60).mean().shift(1), iv=(onto(v, r.index, 3) ** 2).shift(1), iv5=(onto(v, r.index, 3) ** 2).shift(1).rolling(7).mean().shift(1))).dropna(); q["m"] = n; q["d"] = q.index; q["rel"] = q.index.isin(a); rows.append(q[(q.s5 > 0) & (q.s22 > 0)])
    A = pd.concat(rows, ignore_index=True); L = np.log; X0 = np.c_[np.ones(len(A)), L(A.s5), L(A.s22), L(A.s66)]; X1 = np.c_[X0, L(A.iv)]; X2 = np.c_[X1, L(A.iv / A.iv5)]; y = L(A.r2.clip(lower=1e-8)).values; F = {k: np.full(len(A), np.nan) for k in (0, 1, 2)}; yr = A.d.dt.year.values
    for t in range(2004, 2026):
        tr, te = (A.rel & (A.d < pd.Timestamp(t, 1, 1) - 5 * D)).values, (A.rel & (yr == t)).values
        for k, X in enumerate((X0, X1, X2)):
            if tr.sum() < 100 or not te.any(): continue
            w = np.linalg.lstsq(X[tr].T @ X[tr] + 1e-3 * np.eye(X.shape[1]), X[tr].T @ y[tr], rcond=None)[0]; f = np.exp(X @ w); c = (A.r2[tr] / f[tr]).mean(); F[k][te] = f[te] * c
    ok = np.isfinite(F[0]); q = A[ok].copy(); ql = lambda f: (q.r2 / f - np.log((q.r2 / f).clip(lower=1e-6)) - 1); q["g1"] = ql(F[0][ok]) - ql(F[1][ok]); q["g2"] = ql(F[1][ok]) - ql(F[2][ok]); q["b0"] = ql(F[0][ok]); by = lambda c, z=q: z.groupby("d")[c].mean()
    def rd(c, z=q): s = by(c, z); g = s.groupby((s.index - s.index[0]).days // 91).agg(["sum", "count"]).values; k = g[np.random.default_rng(3).integers(0, len(g), (4000, len(g)))].sum(1); e = float((k[:, 0] / k[:, 1]).std()); m = float(s.mean()); return dict(value=m, se=e, p=float(st.norm.sf(m / e)), days=len(s))
    P = [("2004-2011", "2004", "2011-12-31"), ("2012-2018", "2012", "2018-12-31"), ("2019-2025", "2019", "2025-06-30")]; o = dict(option_level=rd("g1"), extra_price_on_the_eve=rd("g2"), baseline_loss=float(q.b0.mean()), periods=[dict(name=n, **rd("g1", q[(q.d >= x) & (q.d <= z)])) for n, x, z in P], periods_eve=[dict(name=n, **rd("g2", q[(q.d >= x) & (q.d <= z)])) for n, x, z in P], by_market={m: [round(float(z.g1.mean()), 3), round(float(z.g2.mean()), 3), len(z)] for m, z in q.groupby("m")}, markets=int(q.m.nunique()), market_days=len(q))
    al = A[A.s66 > 0].copy(); al["x"], al["e"], al["y"] = np.log(al.iv / al.s22), np.log(al.iv / al.iv5), np.sqrt(al.r2 / al.s22); k = lambda z, c: float(np.mean([st.spearmanr(w[c], w.y)[0] for _, w in z.groupby("m")])); o["links"] = dict(level_release=k(al[al.rel], "x"), level_other_days=k(al[~al.rel], "x"), eve_release=k(al[al.rel], "e"), eve_other_days=k(al[~al.rel], "e")); json.dump(b.clean(o), open(f"{OUT}/ANT-WIDTH.json", "w"), indent=1); print("## ANT-WIDTH", json.dumps(b.clean(o)))
def warning():
    """The original idea: 5-day changes of many clues against the price-only baseline, learned on all other futures together."""
    s, vx, dx, ry, y10, tip = Y("GSPC").c, store("y_vix_lh"), Y("DX-Y.NYB").c, store("f_dfii10_lh", "value"), fred("DGS10"), None; ry.index = ry.index + D; y10.index = y10.index + D; lg = np.log; cl = Y("CL_F").c.where(lambda x: x > 0); ho = Y("HG_F").c; gx = Y("GC_F").c; TYPES = dict(SI="metal", GC="metal"); M = [m for m in OLD21 + NEW if m not in ("DC",)]; L_ = {}
    glob_ = {"dollar": lg(dx), "10-year yield": y10, "real yield": ry, "US shares": lg(s), "fear index": lg(vx), "oil": lg(cl), "copper": lg(ho)}
    for m in M:
        r = fut(m); l = np.log1p(r).cumsum(); ix = r.index; v = (r ** 2).ewm(halflife=20, min_periods=40).mean() ** .5; X = pd.DataFrame(index=ix); X["v"], X["m"], X["d"] = lg(v), (l - l.shift(5)) / (v * 5 ** .5), (l - l.rolling(60).max()) / (v * 60 ** .5); X["v"] = X.v - X.v.rolling(500, min_periods=200).mean(); C = {k: (lambda q: q - q.shift(5))(onto(g, ix, 5)) for k, g in glob_.items()}; C["speculators"] = (lambda q: q - q.shift(5))(onto(cotz(m), ix, 10)); C["trend funds"] = sd1(tbook(lev(r))).reindex(ix); a = Y(m + "_F"); vo = lg(a.v.where(a.v > 0)).reindex(ix); C["volume"] = vo.rolling(5, min_periods=3).mean() - vo.rolling(60, min_periods=30).mean(); C["volatility jump"] = lg(r.rolling(5).std() / v)
        for k, q in C.items(): q = q.replace([np.inf, -np.inf], np.nan); X[k] = ((q - q.shift(5).rolling(250, min_periods=60).mean()) / q.shift(5).rolling(250, min_periods=60).std()).clip(-4, 4).fillna(0)
        X["y"] = ((l.shift(-11) - l.shift(-1)) < -v * 10 ** .5).astype(float).where(l.shift(-11).notna()); X = X[X[["v", "m", "d", "y"]].notna().all(axis=1)]; X["mk"] = m; L_[m] = X
    c0 = ["v", "m", "d"]; c1 = [c for c in L_["GC"] if c not in ("y", "mk")]; A = pd.concat(L_.values()); A = A[A.index >= "2002-06-01"]; t = A.index; cls = lambda m: "gold" if m in ("GC", "SI", "PL", "PA") else "other"
    def run(train, test):
        O = []; tr0, te0 = A.mk.isin(train).values, A.mk.isin(test).values
        for y in range(2008, 2026):
            tr, te = tr0 & (t < pd.Timestamp(y, 1, 1) - 20 * D), te0 & (t.year == y); p = {}
            for n, c in (("base", c0), ("full", c1)): mu, sg = A[c][tr].mean(), A[c][tr].std() + 1e-9; p[n] = LogisticRegression(C=.05, max_iter=500).fit(((A[c][tr] - mu) / sg).values, A.y[tr]).predict_proba(((A[c][te] - mu) / sg).values)[:, 1]
            O.append(pd.DataFrame(dict(p0=p["base"], p1=p["full"], y=A.y[te].values, mk=A.mk[te].values), t[te]))
        q = pd.concat(O).sort_index(); ll = lambda p: -(q.y * np.log(p) + (1 - q.y) * np.log(1 - p)); q["g"] = ll(q.p0) - ll(q.p1); q["b"] = ll(q.p0); return q
    def rd(q): s = q.groupby(q.index).g.mean(); g = s.groupby((s.index - s.index[0]).days // 91).agg(["sum", "count"]).values; k = g[np.random.default_rng(3).integers(0, len(g), (4000, len(g)))].sum(1); e = float((k[:, 0] / k[:, 1]).std()); m = float(s.mean()); return dict(value=m, se=e, p=float(st.norm.sf(m / e)), days=len(s), baseline_loss=float(q.b.mean()), share_of_loss=float(m / q.b.mean()))
    from sklearn.metrics import roc_auc_score as auc
    un = [m for m in NEW if m != "DC"]; qn = run([m for m in OLD21 if m != "GC"], un); qg = run([m for m in M if m not in ("GC",)], ["GC"]); per = lambda q: [dict(name=n, **rd(q[x:z])) for n, x, z in (("2008-2013", "2008", "2013-12-31"), ("2014-2019", "2014", "2019-12-31"), ("2020-2025", "2020", "2025-06-30"))]; o = dict(gold=rd(qg) | dict(auc=[float(auc(qg.y, qg.p0)), float(auc(qg.y, qg.p1))], periods=per(qg)), never_used=rd(qn) | dict(auc=[float(auc(qn.y, qn.p0)), float(auc(qn.y, qn.p1))], periods=per(qn), markets_right=int((qn.groupby("mk").g.mean() > 0).sum()), markets=int(qn.mk.nunique()), by_market=qn.groupby("mk").g.mean().round(5).to_dict()), clues=c1[3:])
    alarms = []
    for q0 in (qg, qn):
        for m, q in q0.groupby("mk"):
            e_ = np.log(q.p1 / (1 - q.p1)) - np.log(q.p0 / (1 - q.p0)); u_ = e_ > e_.shift(1).rolling(750, min_periods=250).quantile(.9); r_ = fut(m); l_ = np.log1p(r_).cumsum(); v_ = (r_ ** 2).ewm(halflife=20, min_periods=40).mean() ** .5; y_ = ((l_.shift(-11) - l_.shift(-1)) / (v_ * 10 ** .5)).reindex(q.index); alarms.append(pd.DataFrame(dict(y=y_, u=u_, m=m)).iloc[250:].dropna())
    al_ = pd.concat(alarms); f_ = lambda z: (lambda g: (lambda d: (float(d(g.sum(0))), float(d(g[np.random.default_rng(1).integers(0, len(g), (4000, len(g)))].sum(1)).std())))(lambda s: s[..., 1] / s[..., 3] - s[..., 0] / s[..., 2]))(z.assign(k=(z.index - pd.Timestamp("2000-01-01")).days // 91).groupby(["k", "u"]).y.agg(["sum", "count"]).unstack(fill_value=0).values); gh = b.mint(); on = gh.h_gold > 0; g10 = float(gh.gold[on].mean() * 14); v10 = float(gh.gold[on].std() * 14 ** .5); o["after_alarm_minus_other_days"] = dict(gold=f_(al_[al_.m == "GC"]), all_22=f_(al_), needed=-(g10 + .0005 * 2 * .5 / .5) / v10, unit="usual 10-day moves; negative = alarms are right"); print("   after alarm", o["after_alarm_minus_other_days"])
    ex = np.log(qg.p1 / (1 - qg.p1)) - np.log(qg.p0 / (1 - qg.p0)); up = ex > ex.shift(1).rolling(750, min_periods=250).quantile(.9); m = pd.Series(np.where(up, .5, 1.), up.index); m = daily(m, 5).shift(3); MM = b.mint(); mm = m.reindex(MM.index).fillna(1.); acc = b.multiply(mg=mm)[0]; tw = b.multiply(mg=pd.Series(float(mm[MM.h_gold > 0].mean()), MM.index))[0]; j = b.evaluate(acc, twin=tw, x2=b.multiply(mg=mm, cm=2.)[0], late=b.multiply(mg=mm.shift(1).fillna(1.))[0]); o["own"] = dict(real=j); o["alarm_share"] = float((mm < 1).mean()); o["loss_after_alarm"] = [float(qg.y[up].mean()), float(qg.y[~up].mean())]; tail = lambda a: float((1 + a).groupby(a.index.to_period("M")).prod().sub(1).nsmallest(6).mean()); o["risk"] = dict(worst_fall=100 * b.drawdown(acc), twin_worst_fall=100 * b.drawdown(tw), tail=100 * tail(acc), twin_tail=100 * tail(tw)); acc.to_frame("r").to_parquet(f"{OUT}/WARNING-GOLD.parquet"); json.dump(b.clean(o), open(f"{OUT}/WARNING-GOLD.json", "w"), indent=1); print("## WARNING-GOLD", json.dumps(b.clean({k: v for k, v in o.items() if k != "own"}))); print("   MINT", {k: j[k] for k in ("eq_pp", "se", "lo", "hi", "x2cost_pp", "over_twin")})
def slow():
    """After looking: does trading the three fast clues less often rescue them? hold 5 or 15 days instead of 1 or 5. Cheapest use, so the hardest check on 'cannot pay'."""
    from a_fut import macro_parts; import b_coin as B; O = {}; l = np.log; s0, v0 = Y("GSPC").c, fred("VIXCLS"); z = (lambda q: (-z2(q.iloc[:, 0]) + z2(q.iloc[:, 1])) / 2)(pd.concat([l(s0 / s0.shift(5)), l(v0 / v0.shift(5))], axis=1).dropna()); xa = Y("XAU").c.pct_change()["1990":"2003-12-31"].dropna(); P = {m: (onto(z, fut(m).index, 3), fut(m), fcost(m)) for m in "SI PL 6J 6S ZF ZT".split()}; P["gold shares"] = (onto(z, xa.index, 3), xa, .0005); T_ = {m: (sd1(tbook(lev(fut(m)))), fut(m), fcost(m)) for m in OLD21 + NEW if m != "GC"}
    for c, zz, Q, hs in (("DIR-H8", z, P, (5, 15)), ("TRENDFUND-GOLD", sd1(tbook(Y("GLD").adj)), T_, (15, 30))):
        for h in hs: o, _ = own(dict(gold=zz), h); p, _ = panel(Q, h); q = pooled(o, [p]); O[f"{c} held {h} days"] = dict(gain=o["real"]["eq_pp"], se=o["real"]["se"], hi=o["real"]["hi"], pooled_gross=q["gross"]["sr"], gross_hi=q["gross"]["hi"], cost=o["real"]["cost_in_sr"], net=q["net"]["sr"], net_hi=q["net"]["hi"], below=q["equivalence"]["below"]); print(c, h, {k: round(v, 2) for k, v in O[f"{c} held {h} days"].items()})
    json.dump(b.clean(O), open(f"{OUT}/slow.json", "w"), indent=1)
def oddswidth():
    """The original clue itself: spread of the odds on the eve, against its own past for that kind of release, and the size of the release-day move, 10 markets."""
    sys.path.insert(0, "/tmp/work/info/x/research/hybrid/anticipation"); import ant1 as A; ev, _ = A.build(); E = pd.DataFrame([dict(d=pd.Timestamp(e["rdate"]), t=e["type"], w=e["K"]["sd"]) for e in ev if e["type"] != "FOMC" and e.get("K")]); assert E.d.max() < END; E = E.sort_values("d"); E["x"] = E.groupby("t").w.transform(lambda s: s / s.shift(1).expanding(4).mean() - 1); x = E.dropna().groupby("d").x.mean(); O, L = {}, []
    for m in "BTC GLD ZT ZF ZN ES NQ 6E 6J SI".split(): r = b.rets().btc.dropna() if m == "BTC" else gret() if m == "GLD" else fut(m); v = ((r ** 2).ewm(halflife=20, min_periods=20).mean() ** .5).shift(1); d = x.index.intersection(r.index); y = (r.abs() / v)[d]; O[m] = float(st.spearmanr(x[d], y)[0]); q = pd.concat([x[d], y], axis=1).rank(); q = (q - q.mean()) / q.std(); L.append(q.iloc[:, 0] * q.iloc[:, 1])
    s = pd.concat(L, axis=1).mean(axis=1); o = dict(link=float(s.mean()), se=float(s.std() / len(s) ** .5), days=len(s), by_market=O); o["p"] = float(st.norm.sf(o["link"] / o["se"])); json.dump(b.clean(o), open(f"{OUT}/oddswidth.json", "w"), indent=1); print("## odds width", o)
if __name__ == "__main__":
    for w in sys.argv[1:]: globals()[w]()
