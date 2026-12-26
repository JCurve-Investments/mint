"""Clue, event and capital rules. usage: events.py state|derisk|release|shock|regime|revstate|capital"""
from tl import *
from tl import _sim, ewvol
from rules import replay, B_, G_
STORE = "/home/user/wt/ll06yn/research/timemachine/data/store"
def st_(n, f="close"): x = pd.read_csv(f"{STORE}/{n}.csv.gz"); s = pd.Series(pd.to_numeric(x[f], errors="coerce").values, pd.to_datetime(x.t.str[:10])).dropna(); return s[s.index < END]
def releases():
    """Exact release times (UTC) of US inflation, payrolls and Fed decisions."""
    t = pd.concat([pd.to_datetime(pd.read_csv(f"{STORE}/e_{k}_release.csv.gz").t).dt.tz_localize(None) for k in ("cpi", "nfp", "fomc")]); t = pd.DatetimeIndex(sorted(set(t))); return t[t < END]
def gsess(): g = b.rets().gold; return data()[1]
def direction(z, late=0, cm=1.):
    """Average of a Bitcoin and a gold long/short stream (each 10% risk). Gold is handled on trading days, so a Friday clue is filled on Monday's close."""
    L = []; r = b.rets()
    for a, s in z.items():
        if a == "btc": x = b._direction(s.reindex(r.index).fillna(0), r.btc.fillna(0), b.COST["btc"], late, cm)[0]
        else: g = data()[1]; q = g.pct_change().fillna(0)[r.index[0]:]; x = b._direction(s.reindex(q.index).fillna(0), q, b.COST["gold"], late + 1, cm)[0].reindex(r.index).fillna(0)
        L.append(x)
    return sum(L) / len(L)
def money(z, start=None):
    n, w = b.add_stream(direction(z)[start or b.START:]); r = b.evaluate(n, x2=b.add_stream(direction(z, 0, 2.)[start or b.START:])[0], late=b.add_stream(direction(z, 1)[start or b.START:])[0], capital=w)
    r["by_half"] = {k: eq(b.add_stream(direction({k: v})[start or b.START:])[0]) for k, v in z.items()}; r["stream_alone"] = {k: dict(sharpe=b.sharpe(direction({k: v})[start or b.START:])) for k, v in z.items()}; return r, n
def uses(z):
    """The same clue as a change of MINT's holding (secondary, chosen after looking). Gold goes through the engine with the next-close fill."""
    O = {}; nm = dict(size="position sizing", filter="opportunity identification", derisk="loss reduction", boost="winner retention")
    for f, u in nm.items():
        fb = (lambda q, h: on_btc(q) * b.policy(z["btc"].reindex(q.index.normalize() - D).fillna(0).values, f)) if "btc" in z else None; fg = (lambda c, h: gold_on(c) * b.policy(z["gold"].reindex(c.index).fillna(0).values, f)) if "gold" in z else None; O[u] = round(b.evaluate(account(fb, fg)[0])["eq_pp"], 2)
    return O
def show(code, r): print(code, {k: round(r[k], 2) for k in ("eq_pp", "se", "lo", "hi", "p", "x2cost_pp", "late_pp", "without_best_year_pp", "raw_pp", "twin_pp") if r.get(k) is not None}, r.get("neighbours"), r.get("by_half"), flush=True)
def keep(code, r, n, fc, lb, u=None): n.to_frame("r").to_parquet(f"{TR}/s_{code}.parquet"); json.dump(b.clean(dict(real=r, forecast=fc, lab=lb, uses=u)), open(f"{HERE}/../out/{code}.json", "w"), indent=1); show(code, r); print("  forecast", {k: v for k, v in (fc or {}).items() if k != "measure"}, "\n  uses", u, "\n  lab", {k: (v["gain"], v["se"]) for k, v in lb["results"].items()}, flush=True)
# ------------------------------------------------------------------ S1-STATE
def ohlc():
    f = f"{TR}/btc_ohlc.parquet"
    if not os.path.exists(f):
        import glob, zipfile; z0 = pd.Timestamp("2017-08-17"); a = pd.DataFrame(json.load(open(f"{b.RAW}/cb.json")), columns=["t", "l", "h", "o", "c", "v"]); a.index = pd.to_datetime(a.t, unit="s"); L = [a[a.index < z0][["o", "h", "l", "c"]].astype(float)]
        for z in sorted(glob.glob(f"{b.RAW}/spot/BTCUSDT-1h-*.zip")): q = zipfile.ZipFile(z); x = pd.read_csv(q.open(q.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4], dtype=str); x = x[x[0].str.isdigit()].astype(float); x.index = pd.to_datetime(np.where(x[0] > 1e14, x[0] / 1e6, x[0] / 1e3), unit="s"); L.append(x[[1, 2, 3, 4]].set_axis(["o", "h", "l", "c"], axis=1)[z0:])
        a = pd.concat(L).sort_index(); a = a[~a.index.duplicated()]; a.index = a.index + pd.Timedelta(hours=1); a = a[a.index <= END].reindex(pd.date_range(a.index[0], END, freq="h"), method="ffill"); a.to_parquet(f)
    return pd.read_parquet(f)
def feat_h(a):
    c = a.c; l = np.log(c); r = l.diff(); x = pd.DataFrame({f"r{k}": l.diff(k) for k in (1, 6, 24, 72)}); x["vol24"] = r.rolling(24).std() * 24 ** .5; x["volratio"] = x.vol24 / (r.rolling(168).std() * 24 ** .5); g = (a.h - a.l) / c; x["range24"] = g.rolling(24).mean(); x["rangez"] = (g - g.rolling(168).mean()) / g.rolling(168).std(); x["trend168"] = c / c.rolling(168).mean() - 1; return x
def wf(X, y, h, mt=500, C=.1):
    """Refit each quarter on rows whose outcome was known (h rows back). Returns the forecast in units of its own training spread."""
    from sklearn.linear_model import LogisticRegression; from sklearn.preprocessing import StandardScaler
    P = pd.Series(np.nan, X.index); ok = np.isfinite(X).all(axis=1) & y.notna(); fx = np.isfinite(X).all(axis=1); Qs = X.index.to_period("Q")
    for q in Qs.unique():
        te = np.flatnonzero(Qs == q); tr = np.flatnonzero(ok.values); tr = tr[tr + h < te[0]]
        if len(tr) < mt: continue
        s = StandardScaler().fit(X.values[tr]); m = LogisticRegression(C=C, max_iter=500).fit(s.transform(X.values[tr]), (y.values[tr] > 0).astype(int)); u = m.predict_proba(s.transform(X.values[tr]))[:, 1]; k = te[fx.values[te]]; P.iloc[k] = (m.predict_proba(s.transform(X.values[k]))[:, 1] - u.mean()) / max(u.std(), 1e-6)
    return P
def pooled(P): w = np.array([1 / q["se"] ** 2 for q in P if q["se"] > 0]); v = np.array([q["value"] for q in P if q["se"] > 0]); s = w.sum() ** -.5; m = float((w * v).sum() / w.sum()); return m, float(s), float(b.st.norm.sf(m / s))
def state():
    X = feat_h(ohlc()); X = X[X.index.hour == 0]; c = ohlc().c; Z = {}
    def zb(H): f = np.log(c.shift(-H) / c).reindex(X.index); return wf(X, f, max(1, H // 24)).set_axis(X.index - D)
    y = pd.read_parquet(f"{b.RAW}/tech1/yahoo.parquet"); y = y[(y.m == "GLD") & (y.date < END)].set_index("date").sort_index(); k = y.adj / y.c; o, h_, l_, a = y.o * k, y.h * k, y.l * k, y.adj; l = np.log(a); r = l.diff(); G = pd.DataFrame({f"r{n}": l.diff(n) for n in (1, 5, 20, 60)}); G["vol20"] = r.rolling(20).std() * 20 ** .5; G["volratio"] = G.vol20 / (r.rolling(120).std() * 20 ** .5); G["trend100"] = a / a.rolling(100).mean() - 1; G["range"] = ((h_ - l_) / a).rolling(5).mean()
    fg = l.shift(-2) - l.shift(-1); zg = wf(G, fg, 2)                       # decided at a close, filled at the next close
    Z = dict(btc=zb(24), gold=zg); s = Z["btc"].first_valid_index(); r_, n = money({k: v.fillna(0) for k, v in Z.items()}, s); r_["neighbours"] = {f"{H} h (Bitcoin; held a day)": eq(b.add_stream(direction(dict(btc=zb(H).fillna(0), gold=zg.fillna(0)))[s:])[0]) for H in (6, 48)}; P = []; br = np.log(c.shift(-24) / c).reindex(X.index).set_axis(X.index - D)
    for nm, z, f, lo, hi in (("Bitcoin 2017-2020", Z["btc"], br, "2016", "2020-12-31"), ("Bitcoin 2021-2025", Z["btc"], br, "2021", "2025-06-30"), ("gold 2007-2014", zg, fg, "2007", "2014-12-31"), ("gold 2015-2025", zg, fg, "2015", "2025-06-30")): k = b.link(z[lo:hi], f.reindex(z.index)[lo:hi]); P.append(dict(name=nm, value=k["link"], se=k["se"], n=k["n"]))
    from hours import coins_hourly
    for nm, x in list(coins_hourly().items()):
        A = pd.DataFrame(dict(c=x, h=np.maximum(x, x.shift(1)), l=np.minimum(x, x.shift(1)))); F_ = feat_h(A); F_ = F_[F_.index.hour == 0]; f = np.log(x.shift(-24) / x).reindex(F_.index); k = b.link(wf(F_, f, 1), f); P.append(dict(name=f"{nm} (range from closes)", value=k["link"], se=k["se"], n=k["n"]))
    m, se, p = pooled(P[:4]); kb = pooled(P[:2]); fc = dict(measure="rank link of the forecast with the next 24 h or session; headline = Bitcoin and gold pooled; coins shown", link=m, se=se, p=p, n=sum(q["n"] for q in P[:4]), periods=P); keep("S1-STATE", r_, n, fc, b.lab_clue("direction", "btc", 1, 1, link_measured=kb[0]), uses({k: v.fillna(0) for k, v in Z.items()}))
# ------------------------------------------------------------------ S4-DERISK
@njit(cache=True)
def _sim_nobuy(r, f, s, v, c0, c1, nb):
    n = len(r); H = np.zeros(n); C = np.zeros(n); held = 0.; eq_ = pk = 1.
    for i in range(n):
        if i: eq_ *= 1 + held * r[i]; pk = max(pk, eq_)
        w = min(f[i] * s[i] * (.5 if eq_ < .85 * pk else 1.), .85); go = abs(w - held) > .2 or (w == 0 and held > 0); new = w if go else held
        if nb[i] and new > held: new = held
        C[i] = abs(new - held) * (c0 + c1 * v[i]); held = new; H[i] = held
    return H, C
def btc_nobuy(T, hrs=24, cost=1., late=0):
    p, _ = data(); O = {}; blocked = 0
    for h in HOURS:
        q = p[p.index.hour == h]; x = q.values; v = ewvol(x); s = np.where(np.isfinite(v), np.minimum(.4 / (np.nan_to_num(v, nan=1.) * ann), 1.), 0.); f = on_btc(q).astype(float); i = np.searchsorted(T.values, (q.index + late * D).values, "right"); nx = np.where(i < len(T), T.values[np.minimum(i, len(T) - 1)], np.datetime64("2099-01-01")); nb = (nx - (q.index + late * D).values) <= np.timedelta64(hrs, "h"); H, C = _sim_nobuy(np.r_[0., x[1:] / x[:-1] - 1], f, s, np.nan_to_num(v, nan=.04), .0008 * cost, .02 * cost, nb); hh = pd.Series(H, q.index).reindex(p.index).ffill().shift(1).fillna(0); c = pd.Series(C, q.index).reindex(p.index).fillna(0); O[h] = day((hh * p.diff() / q.reindex(p.index).ffill().shift(1)).fillna(0) - c - hh * .03 / 1460)
    return pd.DataFrame(O).mean(axis=1)
def gold_nobuy(T, cost=1., late=0):
    P, days, pg, c, ct = gold_world(); S = Q.BASE("A0", "gold", pg); H = Q.V.leg("gold", pg, P["dg"], P["fg"], P["ir"], "A0", cost, **Q.Z.NEW)[0]; ses = ct.index; rel = pd.Series(ses.isin(T.normalize()), ses).shift(-2 + late).fillna(False).astype(bool); fr = rel.reindex(days, fill_value=False).values.astype(bool)[None] & (np.diff(H, axis=1, prepend=0) > 0); N = Q.V.leg("gold", pg, P["dg"], P["fg"], P["ir"], "A0", cost, freeze=fr, **Q.Z.NEW)[1]; return pd.Series(F.realised("gold", N, P["dg"])[0], days), int(fr[0][days >= T0].sum())
def derisk():
    T = releases(); M = b.mint(); ac = lambda x, g, c=1.: M.best + .5 * (x - ref("btc", c)[0]).reindex(M.index).fillna(0) + .5 * (g - ref("gold", c)[0]).reindex(M.index).fillna(0); g1, nf = gold_nobuy(T); n = ac(btc_nobuy(T), g1); r = b.evaluate(n, x2=ac(btc_nobuy(T, cost=2.), gold_nobuy(T, 2.)[0], 2.), late=ac(btc_nobuy(T, late=1), gold_nobuy(T, late=1)[0]), capital=0.); r["by_half"] = dict(bitcoin=eq(ac(btc_nobuy(T), ref("gold")[0])), gold=eq(ac(ref("btc")[0], g1))); r["gold_buys_postponed"] = nf
    def pre(q, k=24): i = np.searchsorted(T.values, q.index.values, "right"); nx = np.where(i < len(T), T.values[np.minimum(i, len(T) - 1)], np.datetime64("2099-01-01")); return (nx - q.index.values) <= np.timedelta64(k, "h")
    hb = lambda q, h: on_btc(q) * np.where(pre(q), .5, 1.); hg = lambda c, h: gold_on(c) * np.where(pd.Series(c.index.isin(T.normalize())).shift(-2).fillna(False).astype(bool), .5, 1.); o1 = account(hb, hg); r["neighbours"] = {"original form on true release days (half size 24 h before, restored after)": eq(o1[0]), "original form at no cost": eq(account(hb, hg, 0.)[0]), "original form, Bitcoin only": eq(account(hb, None)[0]), "wait 48 h before a release": eq(ac(btc_nobuy(T, 48), g1))}; r["poker"] = replay(hb, hg); r["poker"]["note"] = "trade table of the original form (half size before releases)"
    # does the day of a release pay less, per unit of risk, while the trend is on?
    P = []; days = T.normalize().unique()
    for nm, c, co, lo in [("Bitcoin 2015-2025", ohlc().c[ohlc().index.hour == 0].pipe(lambda s: s.set_axis(s.index - D)), True, "2015-08")] + [(f"gold {a}", mk("gold_old")["GC"] if a < "2015" else data()[1], False, a) for a in ("2001-06", "2015-07")] + [(k, x, True, "2018-06") for k, x in mk("coin").items()]: x = np.log(c).diff(); on = pd.Series(msig(c, co), c.index).shift(1 if co else 2).fillna(False).astype(bool); z = (x / x.rolling(60).std().shift(1))[lo:].clip(-6, 6); k = on[lo:] & z.notna(); e = z[k & z.index.isin(days)]; o = z[k & ~z.index.isin(days)]; P.append(dict(name=nm, value=float(o.mean() - e.mean()), se=float(np.hypot(e.std() / len(e) ** .5, o.std() / len(o) ** .5)), n=len(e)))
    m, se, p = pooled(P[:3]); fc = dict(measure="how much worse a held day is when a US release falls in it, in daily volatility units (above 0 = release days are worse, as the idea says); Bitcoin and gold pooled, coins shown but not pooled", improvement=m, se=se, p=p, n=sum(q["n"] for q in P[:3]), periods=P); keep("S4-DERISK", r, n, fc, b.lab_clue("derisk", "btc", 1, 1, active=.12, link_measured=float(m * (.12 * .88) ** .5)), {"loss reduction": round(b.evaluate(o1[0])["eq_pp"], 2)})
# ------------------------------------------------------------------ release-day and shock events
def ev_series(ix, dates, val, hold, skip=0):
    """Value held on sessions D+skip .. D+skip+hold-1 (decision dates); a newer event replaces an older one."""
    s = pd.Series(np.nan, ix); s0 = np.zeros(len(ix)); k = pd.Series(val, dates); 
    for d, v in k.items():
        i = ix.searchsorted(d)
        if i < len(ix) and ix[i] == d: s0[i + skip:i + skip + hold] = v
    return pd.Series(s0, ix)
def bc(): c = b.rets().btc.fillna(0); return np.exp(np.log1p(c).cumsum())
def release():
    T = releases().normalize().unique(); B, g = bc(), data()[1]
    def clue(c, hold=5): r = np.log(c).diff(); z = (r / r.rolling(20).std().shift(1)).clip(-2.5, 2.5); d = T[T.isin(c.index)]; return ev_series(c.index, d, z.reindex(d).fillna(0).values, hold), z.reindex(d)
    Z = lambda h: dict(btc=clue(B, h)[0], gold=clue(g, h)[0]); r, n = money(Z(5)); r["neighbours"] = {f"{h} sessions": eq(b.add_stream(direction(Z(h))[b.START:])[0]) for h in (3, 10)}; P = []
    def evl(c, lo, hi, late): z = clue(c)[1]; l = np.log(c); s = l.diff().rolling(20).std() * 5 ** .5; y = ((l.shift(-5 - late) - l.shift(-late)) / s).reindex(z.index); k = z.notna() & y.notna() & (z.index >= lo) & (z.index <= hi); return z[k], y[k].clip(-4, 4)
    for nm, c, lo, hi, lt in (("Bitcoin 2015-2025", B, "2014", "2025-06-30", 0), ("gold futures 2000-2004", mk("gold_old")["GC"], "2000", "2004-12-31", 1), ("gold 2005-2014", g, "2005", "2014-12-31", 1), ("gold 2015-2025", g, "2015", "2025-06-30", 1)): z, y = evl(c, lo, hi, lt); k = b.link(z, y, 6); P.append(dict(name=nm, value=k["link"], se=k["se"], n=k["n"]))
    for role in ("p", "e"):
        for lo, hi in (("2001-01-01", "2012-12-31"), ("2013-01-01", "2025-06-30")): A, C_ = {}, {}; [(A.__setitem__(m, e[0]), C_.__setitem__(m, e[1])) for m, c in mk(role).items() for e in [evl(c, lo, hi, 1)]]; A, C_ = pd.DataFrame(A), pd.DataFrame(C_); q = (A * C_).mean(axis=1) / (A.stack().std() * C_.stack().std()); q = q.dropna(); s = b._sums([q.values], 6, 4000, 1)[0]; P.append(dict(name=f"{'practice' if role == 'p' else 'exam'} markets {lo[:4]}-{hi[:4]}", value=float(q.mean()), se=float(s.std()), n=len(q)))
    m, se, p = pooled(P); fc = dict(measure="link between the release-day move and the next five sessions (event by event, other markets averaged by event)", link=m, se=se, p=p, n=sum(q["n"] for q in P[:4]), periods=P); keep("S6-H4", r, n, fc, b.lab_clue("direction", "btc", 5, 3, active=.35, link_measured=pooled(P[:4])[0]), uses(Z(5)))
PRI = dict(gold=dict(hawkish=-1, growth=-1, dovish=1, riskoff=1), btc=dict(hawkish=-1, growth=1, dovish=1, riskoff=-1))
def shock():
    T = releases().normalize().unique(); y2, ry, dx = st_("f_dgs2_lh", "value"), st_("f_dfii10_lh", "value"), st_("y_dxy_lh"); sp = Q.yh("GSPC").adj; sp = sp[sp.index < END]; dy, dr, dd, ds = y2.diff() * 100, ry.diff(), np.log(dx).diff(), np.log(sp).diff(); f = lambda s, d: s.get(d, np.nan)
    def cls(d): a, s = f(dy, d), f(ds, d); return None if not (np.isfinite(a) and np.isfinite(s)) or abs(a) < 1 or abs(s) < .001 else ("hawkish" if s < 0 else "growth") if a > 0 else ("dovish" if s > 0 else "riskoff")
    def s1(k): return pd.Series({d: PRI[k].get(cls(d), 0) for d in T}, dtype=float)
    def s2(k):
        o = {}
        for d in T: a, q = (-np.sign(f(dr, d)) if k == "gold" else np.sign(f(ds, d))), -np.sign(f(dd, d)); o[d] = float(a) if np.isfinite(a) and np.isfinite(q) and a == q else 0.
        return pd.Series(o)
    B, g = bc(), data()[1]; gl = pd.concat([mk("gold_old")["GC"][:"2004-11-17"].pipe(lambda x: x * g.iloc[0] / x.iloc[-1]), g]); miners = [m for m in ("GDXJ", "PL=F", "PA=F") if m in mk("e")]; eqs = {m: c for r_ in ("p", "e") for m, c in mk(r_).items() if group(m) == "eq" and m not in miners}
    for code, sg in (("V2-D1", s1), ("V2-D2", s2)):
        def Z(h): o = {}; [o.__setitem__(k, ev_series(c.index, s[s != 0].index, s[s != 0].values, h, 1 if k == "btc" else 0)) for k, c in (("btc", B), ("gold", g)) for s in [sg(k)]]; return o     # gold: decided on D, filled at D+1's close; Bitcoin: from 00:00 of D+2, as registered
        r, n = money(Z(5)); r["neighbours"] = {f"{h} sessions": eq(b.add_stream(direction(Z(h))[b.START:])[0]) for h in (3, 10)}; P = []; tr = {}
        def evl(c, k, lo, hi, late=1): s = sg(k); s = s[s != 0]; l = np.log(c); v = l.diff().rolling(20).std() * 5 ** .5; raw = (l.shift(-5 - late) - l.shift(-late)); y = (raw / v).reindex(s.index); q = y.notna() & (s.index >= lo) & (s.index <= hi); return s[q], y[q].clip(-4, 4), (s * raw.reindex(s.index))[q]
        for nm, c, k, lo, hi in (("gold 2000-2012", gl, "gold", "2000", "2012-12-31"), ("gold 2013-2025", gl, "gold", "2013", "2025-06-30"), ("Bitcoin 2015-2025", B, "btc", "2014", "2025-06-30")): s, y, raw = evl(c, k, lo, hi); q = (s * y).values; e = b._sums([q], 8, 4000, 1)[0]; P.append(dict(name=nm, value=float(q.mean()), se=float(e.std()), n=len(q))); tr[nm] = b.expected_value(raw.values - (.002 if k == "btc" else .001))
        for nm, L, k in (("precious metals and miners", {m: mk("e")[m] for m in miners}, "gold"), ("share funds and indexes", eqs, "btc")):
            for lo, hi in (("2001-01-01", "2012-12-31"), ("2013-01-01", "2025-06-30")):
                X = pd.DataFrame({m: s * y for m, c in L.items() for s, y, _ in [evl(c, k, lo, hi)]}).mean(axis=1).dropna(); e = b._sums([X.values], 8, 4000, 1)[0]; P.append(dict(name=f"{nm} {lo[:4]}-{hi[:4]}", value=float(X.mean()), se=float(e.std()), n=len(X)))
        r["poker"] = tr; m, se, p = pooled(P[:3]); fc = dict(measure="average result of the five sessions in the direction of the rule, in units of their volatility; headline = gold and Bitcoin, other markets shown", improvement=m, se=se, p=p, n=sum(q["n"] for q in P[:3]), periods=P); keep(code, r, n, fc, b.lab_clue("direction", "gold", 5, 3, active=.3, link_measured=pooled(P[:2])[0]), uses(Z(5)))
# ------------------------------------------------------------------ regime sizes
def regime():
    p, g = data(); B = bc(); LB = ("bull", "sideways", "bear", "volatile")
    def lab_(c, w=63):
        r = np.log(c).diff(); ret, v = c.pct_change(w), r.rolling(w).std(); o = pd.Series("", c.index, dtype=object); R_, V_ = ret.values, v.values
        q = lambda s, a: s.expanding(252).quantile(a).shift(1).values; hv, hu, hl = q(v, 2 / 3), q(ret, 2 / 3), q(ret, 1 / 3); k = np.isfinite(hv) & np.isfinite(V_); o[:] = np.where(~k, "", np.where(V_ >= hv, "volatile", np.where(R_ >= hu, "bull", np.where(R_ <= hl, "bear", "sideways")))); return o
    def mult(lb, net, held, w):
        """net dated d is known at the end of d; label of the day before the profit."""
        o = pd.Series(1., lb.index); L = lb.shift(w).reindex(net.index); per = lb.index.to_period("Q"); T_ = {}
        for q in per.unique():
            t = q.start_time; h = (net.index < t - 2 * D) & (held > 0).values; x = net[h]; m = {k: 1. for k in LB}
            if len(x) >= 252 and x.mean() > 0:
                sp = b.sharpe(x)
                for k in LB: y = x[(L[h] == k).values]; s = b.sharpe(y) if len(y) > 20 and y.std() > 0 else sp; m[k] = float(np.clip((len(y) * s + 252 * sp) / (len(y) + 252) / sp, 0, 1.5))
            i = per == q; o[i] = lb[i].map(m | {"": 1.}).values; T_[str(q)] = {k: round(v, 2) for k, v in m.items()}
        return o, T_
    nb, hb = ref("btc"); ng, hg = gold_gld(hold=True, cash=False)
    def rule(w): mb, tb = mult(lab_(B, w), nb, hb.reindex(nb.index).fillna(0), 1); mg, tg = mult(lab_(g, w), ng, hg, 2); return (lambda q, h: on_btc(q) * mb.reindex(q.index.normalize() - D).fillna(1.).values), (lambda c, h: gold_on(c) * mg.reindex(c.index, method="ffill").fillna(1.).values), {"bitcoin": tb, "gold": tg}
    fb, fg, tab = rule(63); r, n = judge(fb, fg); r["neighbours"] = {f"{w} days": eq(account(*rule(w)[:2])[0]) for w in (42, 126)}; r["sizes"] = {a: {k: v for k, v in t.items() if k.endswith("Q1")} for a, t in tab.items()}; r["poker"] = replay(fb, fg); P = []
    # do the regimes that paid best before pay best next? rank link of the size with the next result while the trend is on
    for nm, c, co in [("Bitcoin 2016-2025", B, True), ("gold 2006-2025", g, False)] + [(k, x, True) for k, x in mk("coin").items()] + [(f"{m}", c, False) for m, c in list(mk("e").items())[::6]]:
        on = pd.Series(msig(c, co), c.index).shift(1 if co else 2).fillna(False).astype(float); x = c.pct_change(); v = x.ewm(halflife=20).std().shift(1).replace(0, np.nan); z = (on * x / v * .01).fillna(0); m, _ = mult(lab_(c), z, on.astype(float), 1 if co else 2); k = (on > 0) & (m.shift(1 if co else 2) != 1) & z.ne(0); 
        if k.sum() > 300: q = b.link(m.shift(1 if co else 2)[k], z[k]); P.append(dict(name=nm, value=q["link"], se=q["se"], n=q["n"]))
    m, se, p_ = pooled(P); fc = dict(measure="rank link between the regime size and the next day's result while the trend is on", link=m, se=se, p=p_, n=sum(q["n"] for q in P), periods=P)
    def lf(c, on): c = pd.Series(c.values, pd.date_range("2010-01-01", periods=len(c))); x = c.pct_change().fillna(0); o = pd.Series(np.asarray(on, float), c.index); v = x.ewm(halflife=20).std().shift(1); z = (o.shift(1).fillna(0) * x / v * .01).fillna(0); return o.values * mult(lab_(c), z, o.shift(1).fillna(0), 1)[0].values
    keep("HYBD-REGIME", r, n, fc, lab(lf, "btc", 60), {"position sizing": round(r["eq_pp"], 2)})
# ------------------------------------------------------------------ REV1-STATE
@njit(cache=True)
def _run(l, sg, k, lag, cost, mx):
    n = len(l); o = np.full(n, np.nan)
    for i in range(n - lag - 1):
        th = k * sg[i]
        if not th > 0: continue
        e = i + lag; pk = l[e]
        for j in range(e + 1, min(e + mx, n - 1) + 1):
            if l[j] <= pk - th or j == e + mx: o[i] = (l[j] - l[e] - cost) / th; break
            pk = max(pk, l[j])
    return o
def revstate():
    P = {}; J = [(nm, m, c, role == "coin", lo, hi) for nm, role, lo, hi in SEGS for m, c in mk(role).items()] + [("Bitcoin 2015-2025", "BTC", bc(), True, "2014-10-20", "2025-06-30"), ("gold 2015-2025", "GLD", data()[1], False, "2015-07-20", "2025-06-30")]
    def table(K):
        R_ = {}
        for nm, m, c, co, lo, hi in J:
            l = np.log(c.values); r = np.r_[0, np.diff(l)]; sg = np.sqrt(pd.Series(r * r).ewm(span=20, min_periods=20).mean().values); L = pd.Series(_run(l, np.nan_to_num(sg), K, 0 if co else 1, 2 * (.0015 if co else fee(m)), 250), c.index); on = pd.Series(msig(c, co), c.index); k = L.notna() & (c.index >= lo) & (c.index <= hi) & (np.arange(len(c)) > 200 if not co else np.arange(len(c)) > 30); R_.setdefault(nm, []).append(pd.DataFrame(dict(L=L[k].clip(-3, 10), on=on[k])))
        o = []
        for nm, X in R_.items():
            X = pd.concat(X); h = X.index.year * 2 + (X.index.month > 6); G = X.groupby([h, "on"]).L.agg(["sum", "count"]).unstack(fill_value=0); s1, n1, s0, n0 = G["sum"][True].values, G["count"][True].values, G["sum"][False].values, G["count"][False].values; i = np.random.default_rng(3).integers(0, len(G), (4000, len(G))); d = s1[i].sum(1) / n1[i].sum(1) - s0[i].sum(1) / n0[i].sum(1); o.append(dict(name=nm, value=float(s1.sum() / n1.sum() - s0.sum() / n0.sum()), se=float(np.nanstd(d)), n=int(n1.sum() + n0.sum()), long_days=float(s1.sum() / n1.sum()), flat_days=float(s0.sum() / n0.sum())))
        return o
    P = table(5.); m, se, p = pooled(P); fc = dict(measure="result of a trade with a 5-volatility trailing exit started on a trend-on day minus one started on a trend-off day, in units of the trailing distance; half-years redrawn", improvement=m, se=se, p=p, n=sum(q["n"] for q in P), periods=P, neighbours={f"{k} volatilities": pooled(table(float(k)))[:2] for k in (3, 8)}); print(json.dumps(b.clean(fc), indent=0)[:3500])
    M = b.mint().best; r = b.evaluate(M) | dict(already_inside_mint=True, note="MINT holds only on trend-on days, so this adds 0 extra points. The ablation shows what MINT would lose if it held on every day.", ablation=json.load(open(f"{HERE}/../out/_ablation_both.json")), poker=json.load(open(f"{HERE}/../out/_poker_both.json"))["poker"]); keep("REV1-STATE", r, M, fc, json.load(open(f"{HERE}/../out/_lab_both.json")))
# ------------------------------------------------------------------ capital between the halves
def caplab(wfun, n=150, seed=7500001):
    O = {}
    for j, nm in enumerate(("noise", "blocks", "wild", "shock")):
        sd = seed + 1000 * j; g = np.random.default_rng(sd); rb, rg = b.worlds(nm if nm != "noise" else "wild", n, sd)
        if nm == "noise": i = np.argsort(g.random(rb.shape), 1); rb, rg = np.take_along_axis(rb, i, 1), np.take_along_axis(rg, i, 1)
        hb, hg = b.rule(rb, rg); t_ = lambda h: np.abs(np.diff(h, axis=1, prepend=0)); B, G = hb * rb - t_(hb) * .001, hg * rg - t_(hg) * .0005; w = np.array([wfun(B[i], G[i], hb[i] > 0, hg[i] > 0) for i in range(n)]); new = w * B + (1 - w) * G - t_(w) * .002; base = .5 * B + .5 * G; base, new = base[:, b.WARM:], new[:, b.WARM:]; q = 36500 * (new.mean(1) / new.std(1) * base.std(1) - base.mean(1)); O[nm] = dict(gain=round(float(q.mean()), 2), se=round(float(q.std() / n ** .5), 2), worlds_better=round(float((q > 0).mean()), 2))
    return dict(mode="capital between the halves", asset="both", worlds=n, seed=seed, maker="bench worlds", results=O)
def capital():
    M = b.mint(); ix = M.index
    def acc(wb, cost=.001, late=0):
        """wb: Bitcoin's share known at the end of the day before; gold's side follows two days later (next close, booked a day later)."""
        wb = wb.shift(late).fillna(.5); wg = (1 - wb).shift(2).fillna(.5); return wb * M.btc + wg * M.gold + .5 * M.carry - cost * (wb.diff().abs() + wg.diff().abs()).fillna(0), float((wb.diff().abs() + wg.diff().abs()).sum() / len(ix) * 365)
    p, _ = data(); q = p[p.index.hour == 0]; on = pd.Series(on_btc(q), q.index).reindex(ix).fillna(False); P, days, pg, c, ct = gold_world(); gs = pd.Series(Q.BASE("A0", "gold", pg)[0] > 0, days).shift(1).reindex(ix).fillna(False)
    def sw(lo): a, g = np.where(on, 1., lo), np.where(gs, 1., lo); w = pd.Series(a / (a + g), ix); return w.where(ix.dayofweek == 0).ffill().fillna(.5)
    n, t = acc(sw(.5)); r = b.evaluate(n, x2=acc(sw(.5), .002)[0], late=acc(sw(.5), late=1)[0], turnover=t, capital=0.); r["neighbours"] = {f"weight {l} when off": eq(acc(sw(l))[0]) for l in (.25, .75, .01)} | {"2015 to June 2020": eq(n, end="2020-06-30"), "July 2020 on": eq(n, start="2020-07-01")}
    S_ = {k: Q.repair(Q.yh(f).adj) for k, f in dict(gold="GCF", silver="SIF", oil="CLF", bonds="ZNF", shares="ESF", euro="6EF").items()}; X, ON = {}, {}
    for k, c_ in S_.items(): f = gold_on(c_); X[k] = pan(c_, f.astype(float), .0004); ON[k] = pd.Series(f, c_.index)
    X, ON = pd.DataFrame(X)["2001-06-01":END - D].fillna(0), pd.DataFrame(ON)["2001-06-01":END - D].ffill().astype(float); X = X[X.index.dayofweek < 5]; ON = ON.reindex(X.index).fillna(0); PP = []
    for nm, lo, hi in (("six sleeves 2001-2012", "2001-06-01", "2012-12-31"), ("six sleeves 2013-2025", "2013-01-01", "2025-06-30")): a = np.where(ON > 0, 1., .5); w = pd.DataFrame(a / a.sum(1, keepdims=True), X.index, X.columns); wk = X.index.to_period("W"); w = w.groupby(wk).transform("first").shift(2).fillna(1 / 6); y = (w * X).sum(axis=1) - .0004 * w.diff().abs().sum(axis=1).fillna(0); g = b.gain(X.mean(axis=1)[lo:hi], y[lo:hi], 252, 63); PP.append(dict(name=nm, value=g["gain"], se=g["se"]))
    PP += [dict(name=k, value=v["eq_pp"], se=v["se"]) for k, v in r["neighbours"].items() if "20" in k]; m, se, pv = pooled(PP[:2]); T = []
    d = (n - M.best); r["poker"] = dict(months_changed=b.expected_value(d.resample("MS").sum().values), note="monthly difference against MINT")
    def wl(B, G, ob, og): a = np.where(ob, 1., .5); g = np.where(og, 1., .5); w = a / (a + g); k = np.arange(len(w)) // 7 * 7; return w[k]
    keep("SWITCH", r, n, dict(measure="switching towards sleeves in trend against equal weights, six other-market sleeves, points a year at the basket's own risk", improvement=m, se=se, p=pv, n=6, periods=PP), caplab(wl))
    def rp(k, lo=.2):
        v1, v2 = (M.btc + M.carry).rolling(k).std().shift(1), M.gold.rolling(k).std().shift(1); w = (1 / v1 / (1 / v1 + 1 / v2)).where((v1 > 0) & (v2 > 0)); w = w.fillna(w.where((v1 > 0) | (v2 > 0))).clip(lo, 1 - lo); return w.where(ix.day == 1).ffill().fillna(.5)
    n, t = acc(rp(60)); r = b.evaluate(n, x2=acc(rp(60), .002)[0], late=acc(rp(60), late=1)[0], turnover=t, capital=0.); r["average_bitcoin_share"] = float(rp(60).mean()); r["neighbours"] = {f"{k} days": eq(acc(rp(k))[0]) for k in (30, 120)} | {"fixed share equal to its average": eq(acc(pd.Series(r["average_bitcoin_share"], ix), 0.)[0]), "2015 to June 2020": eq(n, end="2020-06-30"), "July 2020 on": eq(n, start="2020-07-01")}; tw = acc(pd.Series(r["average_bitcoin_share"], ix), 0.)[0]; g = b.gain(tw, n); r["over_twin"] = g; r["twin_pp"] = g["gain"]; r["poker"] = dict(months_changed=b.expected_value((n - M.best).resample("MS").sum().values), note="monthly difference against MINT"); PP = []
    pr = list(__import__("itertools").combinations(X.columns, 2))
    for nm, lo, hi in (("15 pairs of six other sleeves 2001-2012", "2001-06-01", "2012-12-31"), ("15 pairs of six other sleeves 2013-2025", "2013-01-01", "2025-06-30")):
        Y0, Y1 = [], []
        for a, c_ in pr:
            x = X[[a, c_]] * np.array([1., 3.]); v = x.rolling(42).std().shift(2); w = (1 / v[a] / (1 / v[a] + 1 / v[c_])).clip(.2, .8); mo = X.index.to_period("M"); w = w.groupby(mo).transform("first").fillna(.5); s0, s1 = .5 * x.sum(axis=1), w * x[a] + (1 - w) * x[c_] - .0004 * 2 * w.diff().abs().fillna(0); k = .1 / 252 ** .5 / s0.std(); Y0.append(s0 * k); Y1.append(s1 * .1 / 252 ** .5 / s1.std())
        g = b.gain(sum(Y0)[lo:hi] / 15, sum(Y1)[lo:hi] / 15, 252, 63); PP.append(dict(name=nm, value=g["gain"], se=g["se"]))
    m, se, pv = pooled(PP)
    def wl(B, G, ob, og): v = lambda x: pd.Series(x).rolling(60).std().shift(1).values; a, g = v(B), v(G); w = np.where((a > 0) & (g > 0), (1 / np.maximum(a, 1e-9)) / (1 / np.maximum(a, 1e-9) + 1 / np.maximum(g, 1e-9)), .5); w = np.clip(w, .2, .8); k = np.arange(len(w)) // 30 * 30; return w[k]
    keep("RISK-SPLIT", r, n, dict(measure="weights by 1/volatility against half and half, one leg made three times as volatile (as Bitcoin is to gold), points a year at equal risk", improvement=m, se=se, p=pv, n=15, periods=PP), caplab(wl))
if __name__ == "__main__": globals()[sys.argv[1]]()
