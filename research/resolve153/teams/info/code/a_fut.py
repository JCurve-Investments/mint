"""Futures, metals, funds and central banks. usage: a_fut.py cot trend stocks metals fear shares liq gbtc"""
from lib import *
COTN = pd.read_parquet(f"{I}/cot.parquet"); COTO = pd.read_parquet(f"{RAW}/early/cot.parquet"); COTO["m"] = COTO.m.str.replace("F$", "", regex=True)
def cotz(m, n=156, mp=52):
    """Net speculator share of open interest against three years; used from the Monday after the report (later when the government was shut)."""
    c = pd.concat([COTN[COTN.m == m], COTO[COTO.m == m]]); c = c.set_index(pd.to_datetime(c.report_date_as_yyyy_mm_dd.str[:10])).sort_index(); f = lambda k: pd.to_numeric(c[k], errors="coerce"); x = (f("noncomm_positions_long_all") - f("noncomm_positions_short_all")) / f("open_interest_all"); x = x[~x.index.duplicated()].dropna(); z = (x - x.rolling(n, min_periods=mp).mean()) / x.rolling(n, min_periods=mp).std(); av = z.index + 6 * D
    for a, e, d in (("2013-10-01", "2013-10-22", "2013-11-04"), ("2018-12-24", "2019-02-26", "2019-03-11"), ("2023-01-31", "2023-03-14", "2023-03-27")): av = av.where(~((z.index >= a) & (z.index <= e)), pd.Timestamp(d))
    return cut(pd.Series(z.values, av).dropna())
def onto(s, ix, lim=7): return s.reindex(ix.union(s.index)).ffill(limit=lim).reindex(ix)
def three(z, k=1.): return pd.Series(np.where(z > k, -1., np.where(z < -k, 1., 0.)), z.index)
def daily(s, n=8): return s.reindex(pd.date_range(s.index[0], END - D)).ffill(limit=n)
def cot():
    f = lambda m: (lambda r: (onto(three(cotz(m)), r.index, 7), r, fcost(m)))(fut(m)); A = NEW + ["BTC", "ETH"]; have = set(COTN.m); new = {m: f(m) for m in A if m in have}; old = {m: f(m) for m in OLD21 if m != "GC"}
    lin = {m: (onto(-cotz(m), fut(m).index), fut(m), fcost(m)) for m in new}; lk = link(lin, 20, 1); standard_run("GOLD-COT", dict(gold=daily(three(cotz("GC")))), 20, {"24 futures not used before": new}, used=old, extra=dict(link_all_values=lk)); print("   link, all values", lk)
def tbook(c, K=(21, 63, 126, 252)):
    l = np.log(c); r = l.diff(); v = np.sqrt((r ** 2).ewm(halflife=20, min_periods=60).mean()); m = lambda k, h: np.tanh((l - l.shift(k - h)) / (v * k ** .5)); a = sum(m(k, 0) for k in K) / len(K) / v; z = sum(m(k, 5) for k in K) / len(K) / v; q = v.rolling(250, min_periods=120).median(); return ((z - a) * q).dropna()
def sd1(s, n=250, mp=90): return (s / s.shift(1).rolling(n, min_periods=mp).std()).clip(-3, 3)
def trend():
    f = lambda m: (lambda r: (sd1(tbook(lev(r))), r, fcost(m)))(fut(m)); P = {m: f(m) for m in OLD21 + NEW if m != "GC"}; standard_run("TRENDFUND-GOLD", dict(gold=sd1(tbook(Y("GLD").adj))), 5, {"42 futures without gold": P, "of these, with the largest markets only": {m: P[m] for m in "CL ES NQ ZN ZB 6E 6J 6B ZC ZS HG SI".split()}})
def beta_resid(r, q): cv = r.rolling(250, min_periods=120).cov(q).shift(1) / q.rolling(250, min_periods=120).var().shift(1); return r - cv * q
PROD = dict(SI="SIL PAAS CDE HL AG SSRM", HG="FCX SCCO COPX TECK HBM ERO", PL="SBSW IMP.JO NPH.JO ANGPY IMPUY", CL="XOM CVX COP OXY APA DVN EOG XOP XLE OIH", NG="EQT RRC AR EXE CNX")
def stocks():
    P = {}
    for m, S in PROD.items():
        r = fut(m); q = np.log1p(r); E = {}
        for s in S.split():
            if not os.path.exists(f"{I}/y/{s}.csv"): continue
            a = np.log(Y(s).adj.where(lambda x: x > 0)).diff().clip(-.4, .4).reindex(r.index); e = beta_resid(a, q); E[s] = e / e.rolling(250, min_periods=60).std().shift(1)
        x = pd.DataFrame(E).clip(-4, 4).mean(axis=1).rolling(5, min_periods=4).mean(); P[m] = (sd1(x, 500), r, fcost(m))
    # Bitcoin: P226's clue rebuilt; share day is known at 21:00 UTC, so the clue acts from the next Bitcoin day
    btc = b.rets().btc; O = {}
    for s in ("MARA", "RIOT", "MSTR", "COIN"):
        a = cut(pd.read_csv(f"{RAW}/b1/{s}.csv", index_col=0, parse_dates=True)); r = np.log(a.adj).diff(); r = r.where(r.index >= ("2020-09-01" if s == "MSTR" else "2017-12-01")); bl = np.log1p(btc).cumsum(); q = bl.reindex(a.index).diff(); e = beta_resid(r, q); O[s] = e / e.rolling(250, min_periods=60).std().shift(1)
    m = pd.DataFrame(O).clip(-4, 4).mean(axis=1).rolling(5, min_periods=4).mean()["2018-06-01":]; standard_run("BTC-STOCKS", dict(btc=daily(m / m.expanding(60).std(), 4)), 5, {"producers of 5 materials": P}, late=2)
def macro_parts():
    """Clues shared by metals: outside markets, known at the end of the date."""
    s, vx, dx, ry = store("y_spx_lh"), store("y_vix_lh"), Y("DX-Y.NYB").c, store("f_dfii10_lh", "value"); ry.index = ry.index + D; return s, vx, dx, ry
def metal(m, r, ry, vx, dx, oldz=None):
    """P226's gold panel, on metal m (daily returns r)."""
    l = np.log1p(r).cumsum(); v = np.log1p(r).ewm(halflife=20, min_periods=30).std(); ix = r.index; p = np.exp(l); X = pd.DataFrame(index=ix); X["ma"] = np.sign(p.rolling(50).mean() - p.rolling(200).mean()); X["calm"] = -np.log(v / v.rolling(252, min_periods=100).median()).clip(-2, 2) * 2; X["vixcalm"] = -np.tanh((20 - onto(vx, ix)) / 8); X["dollar3m"] = -np.tanh((onto(dx, ix) / onto(dx.shift(63), ix) - 1) / .08); a = onto(ry, ix); X["real3m"] = -np.tanh((a - onto(ry.shift(63), ix)) / .5); X["crowding"] = -onto(cotz(m) if m else pd.Series(0., ix[:1]), ix, 10).clip(-3, 3); X["sg"] = pd.DataFrame({k: np.sign(l - l.shift(k)) for k in (21, 63, 252)}).mean(axis=1).where(l.shift(252).notna()); return X
MAC = lambda X: ((X.dollar3m + X.real3m) / 2)
FAC = lambda X: (lambda q: (q / q.expanding(250).std()).mean(axis=1, skipna=False))(X[["calm", "vixcalm", "dollar3m", "real3m", "crowding"]])
G7_ = lambda X: pd.concat([X.sg, X.ma, np.sign(X.real3m), np.sign(X.dollar3m), np.sign(X.crowding), np.sign(X.calm)], axis=1).mean(axis=1, skipna=False)
def metals():
    s, vx, dx, ry = macro_parts(); G = metal("GC", fut("GC"), ry, vx, dx); X = {m: metal(m, fut(m), ry, vx, dx) for m in ("SI", "PL", "PA")}
    # gold shares 1984 to 2002 as a stand-in for gold: 10-year yield minus the last 12 months' inflation (known 45 days after the month begins, at the earliest)
    ci = fred("CPIAUCNS"); inf = 100 * (ci / ci.shift(12) - 1); inf.index = inf.index + 50 * D; y = fred("DGS10"); y.index = y.index + D; r0 = (y - onto(inf, y.index, 40)).dropna(); xa = Y("XAU").c.pct_change()[:"2002-12-31"].dropna(); vx0 = fred("VIXCLS"); vx0.index = vx0.index + D; XA = metal(None, xa, r0, vx0, dx); st_ = lambda q: std(q.dropna(), 500, 180)
    for code, F, P in (("GOLD-MACRO", MAC, "SI PL".split()), ("TM-GOLDFAC", FAC, "SI PL PA".split()), ("GOLD-G7", G7_, "SI PL PA".split())):
        new = {m: (st_(F(X[m])), fut(m), fcost(m)) for m in P}; W = None
        if code == "GOLD-MACRO": new["gold shares 1984-2002"] = (st_(F(XA)), xa, .0005)
        z = st_(F(G)); standard_run(code, dict(gold=z), 21, {"other metals": new, "gold future, all years (used)": {"GC": (z, fut("GC"), .0005)}}, extra=dict(parts={k: link({"GC": (G[k], fut("GC"), 0), **{m: (X[m][k], fut(m), 0) for m in X}}, 21) for k in ("real3m", "dollar3m", "calm", "vixcalm", "crowding", "sg", "ma")}))
def z2(x, n=504, mp=125): return std(x, n, mp)
def fear():
    s, vx, *_ = macro_parts(); l = np.log; s0, v0 = Y("GSPC").c, fred("VIXCLS"); f = lambda s, v: (lambda q: (-z2(q.iloc[:, 0]) + z2(q.iloc[:, 1])) / 2)(pd.concat([l(s / s.shift(5)), l(v / v.shift(5))], axis=1).dropna()); z = f(s0, v0); P = {m: (onto(z, fut(m).index, 3), fut(m), fcost(m)) for m in "SI PL 6J 6S ZF ZT".split()}; xa = Y("XAU").c.pct_change()["1990":"2003-12-31"].dropna(); P["gold shares 1990-2003"] = (onto(z, xa.index, 3), xa, .0005); W = {m: "metals" if m in ("SI", "PL") else "currencies" if m[0] == "6" else "bonds" if m[0] == "Z" else "gold shares" for m in P}
    standard_run("DIR-H8", dict(gold=z), 1, {"havens not used": P}, weights={"havens not used": W})
def shares():
    s = Y("GSPC").c; lg = np.log(s); m = -((lg - lg.shift(21)) / (lg.diff().rolling(250).std() * 21 ** .5)).clip(-3, 3).dropna(); C, Q = coins(); C, Q = C.drop(columns="BTC"), Q.drop(columns="BTC"); top = Q.rolling(30, min_periods=30).mean().rank(axis=1, ascending=False) <= 29; md = daily(m, 5); R = C.pct_change(fill_method=None).clip(-.9, 2); P = {}
    for c in C:
        if top[c].sum() > 400: r = R[c].dropna(); P[c] = (md.reindex(r.index).where(top[c].reindex(r.index)), r, .0015)
    F = {k: (onto(m, fut(k).index, 3), fut(k), fcost(k)) for k in "CL HO RB HG SI PL PA ZC ZS ZW CT SB KC LE HE 6A 6C 6N 6M 6Z".split()}; A = {**P, **F}; W = {k: "coins" if k in P else "commodities and their currencies" for k in A}
    standard_run("SHARES-BTC", dict(btc=daily(m["2014-06-01":], 5)), 21, {"coins and commodity futures": A, "coins only": P, "futures only": F}, weights={"coins and commodity futures": W}, ppy={"coins only": 365, "coins and commodity futures": 261})
def liq():
    al = lambda s: cut(pd.read_csv(f"{RAW}/early/{s}.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0].dropna()); a = al("WALCL"); r = al("RRPONTSYD").reindex(a.index, method="ffill", tolerance=7 * D).fillna(0); n = np.log(a - al("WDTGAL").reindex(a.index) - 1000 * r); x = (n - n.shift(13)).dropna(); x.index = x.index + D; z = std(daily(x, 10).dropna())
    f = lambda s, k, lag: (lambda q: std(daily((q - q.shift(k)).dropna().pipe(lambda w: w.set_axis(w.index + pd.Timedelta(days=lag))), 40).dropna()))(np.log(s)); P = {}; on = lambda z, r: (z.reindex(r.index), r, .0003); ret = lambda n: Y(n).c.pct_change().dropna().clip(-.25, .25)
    us = f(fred("BOGMBASE"), 3, 45); eu = f(fred("ECBASSETSW"), 13, 7); jp = f(fred("JPNASSETS"), 3, 45); P["US money base and S&P 500, 1960 to 2002"] = on(us, ret("GSPC")["1960":"2002-12-31"]); P["Euro area and German shares"] = on(eu, ret("GDAXI")["2000":]); P["Japan and Nikkei"] = on(jp, ret("N225")["1999":])
    standard_run("LIQUIDITY-BTC", dict(btc=z), 63, {"three central banks, own share market": P}, L=182)
def gbtc():
    """Premium of price over value: P226's sign (high premium = lower return of the holdings)."""
    C = pd.read_csv(f"{RAW}/early/y_GBTC.csv", index_col=0, parse_dates=True); c = np.log(b.rets().btc.pipe(lambda r: (1 + r.fillna(0)).cumprod())); at = (.125 * c.shift(1) + .875 * c); q = (np.log(C.c) - at.reindex(C.index) + .02 * (C.index - C.index[0]).days / 365.25)[:"2024-01-10"].rolling(5).mean(); zb = -std(daily(q.dropna(), 5))[:"2024-01-10"]
    fx = {}; g = {}; SHARE = "IFN IIF SWZ EEA TDF CEE MXE GF IAF".split(); US = "GAM USA GDV GAB BME HQH HQL BGR JFR".split()
    for f in sorted(glob.glob(f"{I}/y/X*.csv")):
        n = os.path.basename(f)[1:-5]
        if os.path.basename(f)[:-4] in ("XAU", "XLE", "XOM", "XOP") or not os.path.exists(f"{I}/y/{n}.csv"): continue
        N, P = Y(f"X{n}X"), Y(n); r = N.adj.pct_change().clip(-.2, .2).dropna(); p = np.log(P.c.reindex(N.index) / N.c); p = p.where(p.abs() < .5).rolling(5, min_periods=4).mean(); fx[n] = (-std(p.dropna(), 252, 90), r, .0005); g[n] = "country shares" if n in SHARE else "bonds and US shares"
    G, S, Pt = Y("GC_F").c, Y("SI_F").c, Y("PL_F").c; pa = Y("PA_F").c; mix = lambda w: lambda ix: sum(k * np.log(s.reindex(ix, method="ffill", tolerance=5 * D)) for s, k in w)
    for n, w, u in (("PHYS", [(G, 1)], fut("GC")), ("PSLV", [(S, 1)], fut("SI")), ("SPPP", [(Pt, .5), (pa, .5)], (fut("PL") + fut("PA").reindex(fut("PL").index).fillna(0)) / 2), ("CEF", [(G, .6), (S, .4)], .6 * fut("GC") + .4 * fut("SI").reindex(fut("GC").index).fillna(0)), ("SVRZF", [(S, 1)], fut("SI")), ("MNT.TO", [(G, 1)], fut("GC"))):
        a = Y(n).c; p = np.log(a) - mix(w)(a.index); 
        if n == "MNT.TO": p = p - np.log(Y("CAD_X").c.reindex(a.index, method="ffill")) if os.path.exists(f"{I}/y/CAD_X.csv") else p * np.nan
        p = p.rolling(5, min_periods=4).mean().dropna()
        if len(p) > 300: fx[n] = (-std(p, 252, 90), u[a.index[0]:], .0005); g[n] = "metal trusts"
    have = {k: v for k, v in fx.items()}; print("   funds", len(have), pd.Series(g).value_counts().to_dict()); standard_run("GBTC-MOOD", dict(btc=zb), 21, {"closed-end funds, 3 groups": have, **{x: {k: v for k, v in have.items() if g[k] == x} for x in sorted(set(g.values()))}}, weights={"closed-end funds, 3 groups": g})
if __name__ == "__main__":
    for w in sys.argv[1:]: globals()[w]()
