"""Part B: income mechanisms on markets never opened for them. usage: income.py <names> [reserve]   writes /tmp/work/quant/B_<code>.json and s_<code>.parquet"""
from qx import *
part = "reserve" if "reserve" in sys.argv else "all" if "all" in sys.argv else "open"; SFX = "" if part == "open" else "_" + part
cal = lambda x: x.dropna().pipe(lambda x: x.reindex(pd.date_range(x.index[0], min(x.index[-1], END - D))).fillna(0))
bd = lambda E, lim=5: E[E.index.dayofweek < 5].sort_index().ffill(limit=lim)
def fin(code, f, ev=None, judge=True, **more):
    """f(cm) -> daily result above T-bills at cost multiple cm. Reward for risk over all years, and money on MINT's days as a 20% book."""
    g, n, n2 = (cal(f(c)) for c in (0, 1, 2)); s = n[n.ne(0).cumsum() > 0]; o = dict(all_years=res.sr(s), doubled=res.sr(n2.reindex(s.index).fillna(0)), gross=res.sr(g.reindex(s.index).fillna(0)), to_2014=res.sr(s[:"2014-12-31"]) if (s.index < "2014").sum() > 700 else None, from_2015=res.sr(s["2015":]) if (s.index >= "2015").sum() > 700 else None, first=str(s.index[0])[:10], last=str(s.index[-1])[:10], **more)
    if ev is not None: o["evidence"] = ev
    if judge and s.index[-1] > pd.Timestamp("2024-01-01"): j = res.judge(g, n, n2, late=n.shift(1).fillna(0)); a = j.pop("account"); a.to_frame("r").to_parquet(f"{W}/s_{code}{SFX}.parquet"); o["money"] = j
    dump(f"B_{code}{SFX}", o); q = lambda r: None if r is None else (round(r["sr"], 2), round(r["se"], 2)); m = o.get("money") or {}; print(f"{code}{SFX}: SR {q(o['all_years'])} x2 {q(o['doubled'])} gross {q(o['gross'])} to2014 {q(o['to_2014'])} 2015+ {q(o['from_2015'])} {o['first']} | money {m.get('eq_pp') and round(m['eq_pp'], 2)} ({m.get('se') and round(m['se'], 2)}) x2 {m.get('x2cost_pp') and round(m['x2cost_pp'], 2)} | ev {json.dumps(b.clean(ev))[:900] if ev else ''}", flush=True); return o
def ev_mean(x, t, q="Q"):
    """Mean of events; whole periods are the units."""
    x = pd.Series(np.asarray(x, float)); by = pd.Series(pd.DatetimeIndex(t).to_period(q).astype(str)); k = x.notna(); x, by = x[k], by[k]; m = x.groupby(by.values).agg(["sum", "size"]); v = x.mean(); e = float(np.sqrt(((m["sum"] - v * m["size"]) ** 2).sum()) / len(x)); return dict(value=float(v), se=e, p=float(st.norm.sf(v / e)), n=len(x), periods=len(m))
def rlink(e, q="M"):
    r = lambda s: (s.rank() - s.rank().mean()) / s.rank().std(); return ev_mean((r(e.x) * r(e.y)).values, e.t.values, q)
def lag2(Wt, R, cost, cm): H = Wt.shift(2).fillna(0); return (H * R.fillna(0)).sum(axis=1) - Wt.diff().abs().shift(1).fillna(0).sum(axis=1) * cost * cm
GOLDCO = set("GOLD AEM KGC HL CDE AU GFI HMY PAAS AG IAG SSRM BTG BVN NEM ABX.TO K.TO AEM.TO WPM.TO FRES.L NST.AX EVN.AX GFI.JO ANG.JO HAR.JO ^XAU ^HUI PE&OLES.MX".split())
def oldfile(names, part_=part):
    y = pd.read_parquet(f"{b.RAW}/tech1/yahoo.parquet"); y = y[y.m.isin(names) & (y.date < END)]; O = {}
    for m, g in y.groupby("m"):
        if part_ != "all" and reserve(m) != (part_ == "reserve"): continue
        g = g[g.adj > 0].drop_duplicates("date").set_index("date").sort_index(); g.index = g.index.astype("datetime64[ns]"); c = repair(g.adj); O[m] = pd.DataFrame(dict(o=c * (g.o / g.c).where(lambda q: (q - 1).abs() < .25, 1.), h=c * (g.h / g.c).clip(1, 1.3), l=c * (g.l / g.c).clip(.7, 1), c=c, v=g.v))
    return O
GOODS = "CL=F NG=F HO=F RB=F ZC=F ZS=F ZW=F ZL=F ZM=F ZO=F CT=F SB=F OJ=F LE=F GF=F HE=F".split()
def rawall(tradable=True): P = panels(("raw",), part, True)["raw"]; P = {m: F for m, F in P.items() if not (tradable and F.attrs["grp"] == "spot")}; return P | oldfile(GOODS)
def shares(ohlcv=False): return panels(("shares",), part, ohlcv)["shares"]
def country(m, F): return F.attrs["grp"]
# ---------------------------------------------------------------- shares against each other
def sharepanel(): P = shares(True); C = bd(pd.DataFrame({m: F.c for m, F in P.items()})); G = pd.Series({m: F.attrs["grp"] for m, F in P.items()}); return P, C, G.reindex(C.columns)
def inrank(S, G, n=5): O = pd.DataFrame(np.nan, S.index, S.columns); [O.__setitem__(list(k), S[k].rank(axis=1, pct=True).where(S[k].notna().sum(axis=1) >= n)) for k in (list(G.index[G == g]) for g in G.unique()) if len(k) >= n]; return O.astype(float)
def monthly(Wt): e = pd.Series(Wt.index.month, Wt.index).diff().fillna(1) != 0; return Wt.where(e, np.nan).ffill().fillna(0)
def frogbook(C, L, skip, cost, k=252, cm=1.):
    R = C.pct_change(fill_method=None).clip(-.5, .5); n = R.notna(); up, dn = (R > 0).astype(float).where(n), (R < 0).astype(float).where(n); ret = C.shift(skip) / C.shift(L) - 1; ID = np.sign(ret) * (dn.rolling(L - skip, min_periods=int(.8 * (L - skip))).mean() - up.rolling(L - skip, min_periods=int(.8 * (L - skip))).mean()).shift(skip); me = pd.Series(C.index, C.index).groupby(C.index.to_period("M")).last().values; Wt = pd.DataFrame(np.nan, C.index, C.columns)
    for d in me:
        r = ret.loc[d].dropna(); r = r[C.loc[d].reindex(r.index).notna()]
        if len(r) < 40: continue
        t = r.rank(pct=True); w = pd.Series(0., C.columns)
        for sg, K in ((1, t.index[t > 2 / 3]), (-1, t.index[t <= 1 / 3])): q = ID.loc[d, K].rank(pct=True, method="first"); w[q.index[q <= 1 / 3]] += sg; w[q.index[q > 2 / 3]] -= sg
        Wt.loc[d] = w.where(w <= 0, w / w[w > 0].sum()).where(w >= 0, w / -w[w < 0].sum())
    return lag2(Wt.ffill().fillna(0), R, cost, cm).loc[lambda s: Wt.ffill().abs().sum(axis=1).shift(2).fillna(0) > 0]
def frog():
    _, C, G = sharepanel(); co = panels(("coins",), part)["coins"]; K = pd.DataFrame(co); c = res.sr(cal(frogbook(K, 90, 7, .0015))); fin("Q5-FROG", lambda cm: frogbook(C, 252, 21, .0005, cm=cm), dict(coins_90_days=c, winners_only_note="as registered, both sides"), shares=C.shape[1], coins=K.shape[1])
def value():
    P, C, G = sharepanel(); I = bd(pd.DataFrame({m: c for m, c in panels(("index",), part)["index"].items()})); M = {}
    for s, (k, p) in {"GBP": ("DEXUSUK", 1), "CAD": ("DEXCAUS", -1), "AUD": ("DEXUSAL", 1), "NZD": ("DEXUSNZ", 1), "SEK": ("DEXSDUS", -1), "NOK": ("DEXNOUS", -1), "JPY": ("DEXJPUS", -1), "CHF": ("DEXSZUS", -1), "DKK": ("DEXDNUS", -1), "INR": ("DEXINUS", -1), "ZAR": ("DEXSFUS", -1)}.items(): M[s] = _c(k, p)
    M = bd(pd.DataFrame(M)); Gs = dict(shares=(C, G, .0005), indexes=(I, None, .0005), money=(M, None, .0004))
    def f(cm=1., only=None, parts="vm"):
        O = {}
        for g, (X, H, cost) in Gs.items():
            if only and g != only: continue
            l = np.log(X); r = X.pct_change(fill_method=None).clip(-.4, .4).fillna(0); v = r.ewm(halflife=60, min_periods=120).std().where(X.notna()); val = l.rolling(252, min_periods=126).mean().shift(int(252 * 4.5)) - l; mom = l.shift(21) - l.shift(252); Wt = 0
            for p in parts: s = dict(v=val, m=mom)[p].where(v.notna()); k = (inrank(s, H) - .5 if H is not None else s[s.notna().sum(axis=1) >= 5].reindex(s.index).rank(axis=1)); k = k.sub(k.mean(axis=1), axis=0); Wt = Wt + k.div(k.abs().sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
            me = pd.Series(X.index, X.index).groupby(X.index.to_period("M")).last().values; Wt = (Wt / v).loc[me].fillna(0) * .01; Wt = Wt.reindex(X.index).ffill().fillna(0); z = lag2(Wt, r, cost, cm); z = z[z.ne(0).cumsum() > 0]; O[g] = z / z.expanding(250).std().shift(1).where(lambda q: q > 1e-6) * .1 / 252 ** .5
        return pd.DataFrame(O).mean(axis=1).dropna().clip(-.1, .1)
    fin("Q3-VALUE", f, dict(by_group={g: res.sr(cal(f(only=g))) for g in Gs}, value_alone=res.sr(cal(f(parts="v"))), strength_alone=res.sr(cal(f(parts="m")))))
def _c(k, p): c = _csv0(f"{R1}/fred/{k}.csv")[:"2000-12-31"]; c.index = c.index.astype("datetime64[ns]"); return repair(c ** p)
def _csv0(f): return pd.to_numeric(pd.read_csv(f, index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()
def fundmom():
    P, C, G = sharepanel(); I = bd(pd.DataFrame(panels(("index",), part)["index"]))
    def one(E, H, cm, n=252, fr=1 / 3):
        R = E.pct_change(fill_method=None).clip(-.5, .5); v = R.rolling(60, min_periods=40).std(); s = (np.log(E.shift(21)) - np.log(E.shift(n))) / v; r = inrank(s, H) if H is not None else s.rank(axis=1, pct=True).where(s.notna().sum(axis=1) >= 10); w, q = ((r > 1 - fr) / v).fillna(0), ((r <= fr) / v).fillna(0); Wt = .5 * w.div(w.sum(axis=1), axis=0).fillna(0) - .5 * q.div(q.sum(axis=1), axis=0).fillna(0); Wt = monthly(Wt); z = lag2(Wt, R, .0005, cm) - Wt.shift(2).abs().sum(axis=1).fillna(0) / 2 * .005 / 252; z = z[z.ne(0).cumsum() > 0]; return z / z.expanding(250).std().shift(1) * .1 / 252 ** .5
    f = (lambda cm: pd.DataFrame(dict(i=one(I, None, cm), s=one(C, G, cm))).mean(axis=1).dropna()) if part != "reserve" else (lambda cm: one(C, G, cm).dropna()); I = C if part == "reserve" else I; fin("FUND-MOMENTUM", f, dict(indexes_alone=res.sr(cal(one(I, None, 1.).dropna())), shares_alone=res.sr(cal(one(C, G, 1.).dropna()))))
def busy():
    P, C, G = sharepanel(); V = pd.DataFrame({m: P[m].v for m in C}).reindex(C.index); R = C.pct_change(fill_method=None).clip(-.5, .5); cm_ = {g: R[G.index[G == g]].mean(axis=1) for g in G.unique()}; mk = pd.DataFrame({m: cm_[G[m]] for m in C}); be = pd.DataFrame({m: R[m].rolling(120, min_periods=80).cov(mk[m]) / mk[m].rolling(120, min_periods=80).var() for m in C}).shift(1); own = R - be * mk; s = own.rolling(60, min_periods=40).std(); o5 = own.rolling(5).sum() / (s * 5 ** .5); lv = np.log(V.where(V > 0)); hv = lv.rolling(5).mean() - lv.rolling(60, min_periods=40).mean(); hv = hv - pd.DataFrame({m: hv[G.index[G == G[m]]].median(axis=1) for m in C}); wk = np.arange(len(C)) % 5 == 4; thin, bus = -o5.where(hv < 0), o5.where(hv > 0)
    def book(sc): z = sc[wk]; Wt = z.rank(axis=1, pct=True) - .5; Wt = Wt.sub(Wt.mean(axis=1), axis=0); Wt = Wt.div(Wt.abs().sum(axis=1), axis=0).fillna(0); return Wt.rolling(4, min_periods=1).mean().reindex(C.index).ffill().fillna(0)
    def net(Wt, cm): own_ = (R - be * mk).fillna(0); bh = (Wt * be.fillna(1)); return ((Wt.shift(2) * own_).sum(axis=1) - .0005 * cm * (Wt.diff().abs().sum(axis=1) + bh.T.groupby(G).sum().T.diff().abs().sum(axis=1)).shift(1).fillna(0))["2001-01":]
    f_ = np.log(C).shift(-21) - np.log(C).shift(-1); f_ = f_ - be * pd.DataFrame({m: f_[G.index[G == G[m]]].mean(axis=1) for m in C}); L = {}
    for nm, sc in (("thin moves reversed", thin), ("busy moves followed", bus)): a = pd.concat([sc[wk].stack(), f_[wk].stack()], axis=1).dropna(); a.columns = list("xy"); d = a.groupby(level=0).apply(lambda q: q.x.rank().corr(q.y.rank()) if len(q) > 20 else np.nan).dropna(); e = ev_mean(d.values, d.index); L[nm] = dict(e, book=res.sr(cal(net(book(sc), 1.))))
    W_ = (book(thin) + book(bus)) / 2; fin("BUSY-MOVES", lambda cm: net(W_, cm), L, shares=C.shape[1])
# ---------------------------------------------------------------- reversal, dips
def miners(): S = panels(("shares", "index"), part, True); P = {m: F for k in S.values() for m, F in k.items() if m in GOLDCO}; return P | ({} if reserve("NEM") != (part == "reserve") else oldfile(["NEM"]))
def rev():
    raw, mi = rawall(), miners(); sp = pd.read_parquet(f"{R1}/new.parquet"); sp = sp[sp.m == "^GSPC"].set_index("date").adj; sp.index = sp.index.astype("datetime64[ns]"); rs = sp.pct_change()
    def one(c, cm, cost, hedge=False, n=21):
        r = c.pct_change().fillna(0)
        if hedge: q = rs.reindex(c.index).fillna(0); be = (r.rolling(120, min_periods=60).cov(q) / q.rolling(120, min_periods=60).var()).shift(1).fillna(0).clip(-1, 3); r = r - be * q
        l = r.cumsum(); v = r.ewm(halflife=20, min_periods=60).std() * 252 ** .5; w = ((.1 / v).clip(upper=1.5) * -np.sign(l - l.shift(n))).fillna(0); w = w.where(np.arange(len(w)) % 7 == 0).ffill().fillna(0); return (w.shift(2).fillna(0) * r - w.diff().abs().shift(1).fillna(0) * cost * (1.5 if hedge else 1) * cm)["1984":]
    A = lambda cm: pd.DataFrame({m: one(F.c, cm, .0004) for m, F in raw.items()}).mean(axis=1); B_ = lambda cm: pd.DataFrame({m: one(F.c, cm, .0005, True) for m, F in mi.items()}).mean(axis=1); k = lambda z: z / z.expanding(120).std().shift(1) * .1 / 252 ** .5; f = lambda cm: pd.DataFrame(dict(a=k(A(cm)), b=k(B_(cm)))).mean(axis=1).dropna().clip(-.1, .1); g = b.rets().gold; g = g[g != 0]; z = -(np.log1p(g).rolling(21).sum() / (g.rolling(60).std() * 21 ** .5)); G = res.book(z, b.rets().gold, .0005, 21, late=1); own = res.judge(*G); own.pop("account").to_frame("r").to_parquet(f"{W}/s_GOLD-REV_T1gold.parquet"); fin("GOLD-REV", f, dict(raw_materials=res.sr(cal(A(1.))), gold_mines_less_market=res.sr(cal(B_(1.))), gold_itself_T1=own), markets=[len(raw), len(mi)])
def sig(c, ma=200, k=5, z=1.): l = np.log(c); s = l.diff().rolling(60, min_periods=40).std(); f = (l - l.shift(k)) / (s * k ** .5); return ((c > c.rolling(ma).mean()) if ma else pd.Series(True, c.index)) & (f < -z), f
def hold(g, n=5): i = np.arange(len(g)); last = np.maximum.accumulate(np.where(np.asarray(g), i, -10 ** 6)); return (i - last < n).astype(float)
def dip(F, cost, cm=1., ma=200, tb=True, late=0): g, _ = sig(F.c, ma); w = pd.Series(hold(g), F.index).shift(late).fillna(0); ro = (F.o.shift(-1) / F.o - 1).fillna(0).clip(-.4, .4); x = (w.shift(1).fillna(0) * (ro - (rf(F.index).shift(-1).fillna(0) if tb else 0)) - w.shift(1).diff().abs().fillna(0) * cost * cm).shift(1).fillna(0); return x[F.index[min(200, len(F) - 1)]:]
def upweek(P, cost, coin=False):
    """Dip trades less the average 5-session hold in an up-trend of the same market, % a trade."""
    L = []
    for m, F in P.items(): g, _ = sig(F.c); w = hold(g); a = np.flatnonzero(np.diff(np.r_[0, w]) > 0); a = a[(a >= 200) & (a + 6 < len(F))]; o = F.o.values; r = o[a + 6] / o[a + 1] - 1; up = (F.c > F.c.rolling(200).mean()).values; q = pd.Series(o).shift(-6) / pd.Series(o).shift(-1) - 1; q = q.where(up & (np.arange(len(F)) >= 200)).clip(-.5, 1.); L.append(pd.DataFrame(dict(t=F.index[a], x=100 * (np.clip(r, -.5, 1.) - q.mean()), raw=100 * (r - 2 * cost), m=m)))
    T = pd.concat(L); e = ev_mean(T.x, T.t); return dict(e, unit="% a trade above an ordinary up-trend week", net_pct_a_trade=float(T.raw.mean()), before_2015=ev_mean(T.x[T.t < "2015"], T.t[T.t < "2015"]) if (T.t < "2015").sum() > 50 else None, from_2015=ev_mean(T.x[T.t >= "2015"], T.t[T.t >= "2015"])), T
def golddips():
    raw, mi = rawall(), miners(); f = lambda cm: pd.DataFrame(dict(a=pd.DataFrame({m: dip(F, .0004, cm, tb=False) for m, F in raw.items()}).mean(axis=1), b=pd.DataFrame({m: dip(F, .0005, cm) for m, F in mi.items()}).mean(axis=1))).pipe(lambda x: x / x.expanding(250).std().shift(1) * .006).mean(axis=1).dropna().clip(-.1, .1); A = panels(("shares", "index", "money"), part, True); al = {m: F for k in A.values() for m, F in k.items()}; e1, T = upweek(raw | mi, .00045); e2, T2 = upweek(al, .0005); w = T2.nsmallest(10, "raw"); fin("GOLD-DIPS", f, dict(metal_like=e1, raw_only=upweek(raw, .0004)[0], mines_only=upweek(mi, .0005)[0], all_new_shares_indexes_money=e2, book_all_new=res.sr(cal(pd.DataFrame({m: dip(F, .0005) for m, F in al.items()}).mean(axis=1).dropna())), worst_ten=[(str(t)[:10], m, round(r, 1)) for t, m, r in zip(w.t, w.m, w.raw)]), markets=[len(raw), len(mi), len(al)])
def coindips():
    P = coins(lambda m: reserve(m) == (part == "reserve"), True); V = pd.DataFrame({m: F.v for m, F in P.items()}).rolling(30, min_periods=20).median(); A = pd.read_parquet(f"{b.RAW}/income/coins.parquet", columns=["s", "date", "qv"]); A = A[~A.s.isin(STABLE) & (A.date < END)]; Q_ = A.pivot_table(index="date", columns="s", values="qv", aggfunc="last").asfreq("D").rolling(30, min_periods=20).median().rank(axis=1, ascending=False).resample("MS").first(); U = lambda m, ix: (Q_[m.split("#")[0]].reindex(ix, method="ffill").between(42, 151)).values; X = {}; Tw = {}; L = []
    def one(m, F, cm, twin=False):
        r = F.c.pct_change().fillna(0).clip(-.9, 3); u = U(m, F.index); w = (F.c > F.c.rolling(200).mean()).astype(float) if twin else pd.Series(hold(sig(F.c)[0]), F.index); H = (w.where(u, 0.)).shift(1).fillna(0); return (H * (r - TB.reindex(F.index).values) - H.diff().abs().fillna(0) * .0015 * cm)["2018-06":], H["2018-06":]
    f = lambda cm: pd.DataFrame({m: one(m, F, cm)[0] for m, F in P.items()}).sum(axis=1) / 110; tw = pd.DataFrame({m: one(m, F, 1., True)[0] for m, F in P.items()}).sum(axis=1) / 110
    for m, F in P.items():
        u = U(m, F.index); g, _ = sig(F.c); w = hold(g); a = np.flatnonzero(np.diff(np.r_[0, w]) > 0); a = a[(a >= 200) & (a + 5 < len(F))]; a = a[u[a]]; c = F.c.values; q = pd.Series(c).shift(-5) / pd.Series(c) - 1; up = (F.c > F.c.rolling(200).mean()).values & u & (np.arange(len(F)) >= 200)
        if len(a) and up.sum() > 20: L.append(pd.DataFrame(dict(t=F.index[a], x=100 * (np.clip(c[a + 5] / c[a] - 1, -.8, 1.5) - q[up].clip(-.8, 1.5).mean()), y=100 * (c[a + 5] / c[a] - 1.003))))
    T = pd.concat(L); d, t = cal(f(1.)), cal(tw); fin("COIN-DIPS", f, dict(ev_mean(T.x, T.t, "M"), unit="% a trade above an ordinary up-trend 5 days of the same coin", net_pct_a_trade=float(T.y.mean()), up_trend_holding=res.sr(t), dips_against_up_trend_holding=b.gain(t, d.reindex(t.index).fillna(0))), coins=len(P))
def matched():
    P = {m: c for k in panels(("shares", "index", "raw"), part).values() for m, c in k.items()} if 0 else {(k, m): c for k, v in panels(("shares", "index", "raw"), part).items() for m, c in v.items()}; L = []; O = {}
    for (k, m), c in P.items(): lr = np.log(c).diff(); sd = lr.rolling(60, min_periods=40).std(); l = np.log(c); f = (l.diff(5) / (sd * 5 ** .5) < -1.5).fillna(False); f = f & ~f.shift(1, fill_value=False); L.append(pd.DataFrame(dict(t=c.index, x=l.diff(250) / (sd * 250 ** .5), y=((l.shift(-11) - l.shift(-1)) / (sd * 10 ** .5)).clip(-4, 4), m=m, k=k, sd=sd))[f.values])
    e = pd.concat(L).dropna(); w = e.copy(); g = w.t.dt.to_period("M"); w["x"] -= w.groupby(g).x.transform("mean"); w["y"] -= w.groupby(g).y.transform("mean"); a = rlink(e); E = dict(link=a, same_month=rlink(w), before_2015=rlink(e[e.t < "2015"]), from_2015=rlink(e[e.t >= "2015"]), by_class={k: rlink(q) for k, q in e.groupby("k")}, needed=res.needed_link(.0005, float(e.sd.median()), 10)); E["equivalence"] = res.equivalence(a["value"], a["se"], E["needed"])
    def f(cm):
        for (k, m), c in P.items(): l = np.log(c); r = c.pct_change().fillna(0) - (rf(c.index) if k != "raw" else 0); sd = l.diff().rolling(60, min_periods=40).std(); q = (l.diff(5) / (sd * 5 ** .5) < -1.5).fillna(False); w = (np.sign(l.diff(250)).where(q) * (.1 / 252 ** .5 / sd).clip(upper=3)).ffill(limit=9).fillna(0); O[m] = w.shift(2).fillna(0) * r - w.diff().abs().shift(1).fillna(0) * .0005 * cm
        return pd.DataFrame(O).mean(axis=1)["1989":]
    fin("MATCHED-YEARTREND", f, E, markets=len(P))
def hedge():
    P = panels(("index",), part, True)["index"]; d = lambda cm: pd.DataFrame({m: dip(F, .0003, cm, ma=0) for m, F in P.items()}).pipe(lambda x: x.div(x.expanding(250).std().shift(1)) * .006).mean(axis=1).dropna()
    def tr(F): c = F.c; r = c.pct_change().fillna(0) - rf(c.index); v = r.ewm(halflife=20, min_periods=60).std(); w = ((c > c.shift(21)) * .006 / v).clip(upper=2).fillna(0); return w.shift(2).fillna(0) * r - w.diff().abs().shift(1).fillna(0) * .0003
    T = pd.DataFrame({m: tr(F) for m, F in P.items()}).mean(axis=1); x = d(1.); k = .1 / (x.std() * 252 ** .5); per = lambda s: s.groupby(s.index.to_period("M")).sum(); a, t = per(x) * k * 100, per(T).reindex(per(x).index); lo = t < 0; q = lambda z: (float(z.mean()), float(z.std() / len(z) ** .5), len(z)); u, v = q(a[lo]), q(a[~lo]); s = a.groupby(a.index.asfreq("Q")).sum(); fin("DIP-HEDGE", d, dict(in_months_trend_loses=dict(value=u[0], se=u[1], months=u[2]), in_other_months=dict(value=v[0], se=v[1], months=v[2]), difference=dict(value=u[0] - v[0], se=float(np.hypot(u[1], v[1])), p=float(st.norm.sf((u[0] - v[0]) / np.hypot(u[1], v[1])))), monthly_link=float(a.corr(t)), unit="% a month at 10% risk"), markets=len(P))
# ---------------------------------------------------------------- charts, calendar, events, trend
def charts():
    from detect import detect
    import importlib.util; from micro import shapes
    P = panels(("shares", "index", "raw"), part, True); L = []; n = 0; Z = {}
    for k, v in P.items():
        for m in sorted(v)[:90 if k == "shares" else 30]:
            F = v[m]; d = F.dropna(subset=["c"]).assign(date=F.index).reset_index(drop=True); d["h"], d["l"] = d.h.fillna(d.c), d.l.fillna(d.c); x = shapes(d)
            if x is not None: Z[k, m] = x
    avg = {k: pd.DataFrame({m: (c.diff() / v.shift(1)).clip(-8, 8) for (q, m), (c, v, _) in Z.items() if q == k}).mean(axis=1) for k in P}; H = 10
    for (k, m), (c, v, E) in Z.items():
        e = E[(E[:, 0] < 16) & (E[:, 4] == 1) & (E[:, 12] == 1)]; u = np.cumsum((c.diff() / v.shift(1)).clip(-8, 8).fillna(0).values); a = np.cumsum(avg[k].reindex(c.index).fillna(0).values)
        for t, s in zip(e[:, 3].astype(int), e[:, 1]):
            x = t + 1
            if x + H < len(c): L.append((k, c.index[t], s, s * (u[x + H] - u[x]) / H ** .5, s * (u[x + H] - u[x] - a[x + H] + a[x]) / H ** .5, 2 * .0005 / (v.values[t] * H ** .5)))
    T = pd.DataFrame(L, columns=["k", "t", "s", "plain", "less", "cost"]); e = ev_mean(T.less, T.t); o = dict(less_group=e, plain=ev_mean(T.plain, T.t), before_2015=ev_mean(T.less[T.t < "2015"], T.t[T.t < "2015"]), from_2015=ev_mean(T.less[T.t >= "2015"], T.t[T.t >= "2015"]), by_class={k: ev_mean(q.less, q.t) for k, q in T.groupby("k")}, needed=float(T.cost.mean()), equivalence_less=res.equivalence(e["value"], e["se"], float(T.cost.mean())), markets=len(Z)); p = o["plain"]; o["equivalence_plain"] = res.equivalence(p["value"], p["se"], o["needed"]); dump(f"B_TECH-ACCOUNT{SFX}", o); print("TECH-ACCOUNT", json.dumps(b.clean(o)), flush=True)
def turn(ix, last=1, first=3): m = pd.Series(1, ix).groupby(ix.to_period("M")); k = m.cumcount(); n = m.transform("size"); return pd.Series(((n - k <= last) | (k < first)).astype(float).values, ix)
def month():
    I = panels(("index",), "all")["index"]; NEW = "000001.SS 399001.SZ FTSEMIB.MI GD.AT PSI20.LS ^ATX ^ISEQ ^JN0U.JO ^KQ11 ^NSEI ^OMX ^OMXC25 ^OMXH25 ^TA125.TA".split(); P = {m: I[m] for m in NEW if m in I} | {m: F.c for m, F in oldfile("^BSESN ^BVSP ^IBEX ^JKSE ^KLSE ^KS11 ^MXX ^NZ50 ^STI ^TWII".split(), "all").items()}; P = {m: c for m, c in P.items() if reserve(m) == (part == "reserve")}; A = {}
    for m, c in P.items(): x = c.pct_change().clip(-.25, .25).dropna(); w = turn(x.index) > 0; g = x.index.to_period("M"); A[m] = x[w].groupby(g[w]).mean() - x[~w].groupby(g[~w]).mean()
    A = 1e4 * pd.DataFrame(A); a = A.mean(axis=1).dropna(); a = a[A.notna().sum(axis=1) >= 3]; q = lambda z: dict(value=float(z.mean()), se=float(z.std() / len(z) ** .5), months=len(z)); net = lambda cm: pd.DataFrame({m: (lambda r, w: w * (r - rf(r.index)) - w.diff().abs().fillna(0) * .0003 * cm)(c.pct_change().fillna(0).clip(-.25, .25), turn(c.index)) for m, c in P.items()}).mean(axis=1)["1990":]
    fin("MONTH-TURN", net, dict(all=q(a), to_2012=q(a[:"2012"]), from_2013=q(a["2013":]), unit="hundredths of a % a day, inside minus outside", right_sign=int((A.mean() > 0).sum()), of=A.shape[1], needed_from_costs_bp_a_day=1e4 * .0006 / 4))
def reldates(old=True):
    O = {}; S = "/home/user/wt/ll06yn/research/timemachine/data/store"
    for n, r in (("cpi", 10), ("nfp", 50)): t = pd.DatetimeIndex([x.strip() for x in open(f"{R1}/rel_{r}.txt") if x[:2] in ("19", "20") and x[4] == "-"]); O[n] = t[t < END]
    import re; L = []
    for y in range(1994, 2001):
        f = f"{R1}/fomc{y}.html"
        if not os.path.exists(f): import subprocess; subprocess.run(["curl", "-s", "-m", "40", "-o", f, f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm"])
        for q in re.findall(r"((?:January|February|March|April|May|June|July|August|September|October|November|December)[^<]{0,30}) Meeting - \d{4}", open(f, errors="ignore").read()): z = re.sub(r"(\w+) \d+-(\w+ )?(\d+)", lambda k: f"{(k[2] or k[1]).strip()} {k[3]}", q); L.append(pd.to_datetime(f"{z.strip()} {y}", errors="coerce"))
    x = pd.read_csv(f"{S}/e_fomc_release.csv.gz").t.str[:10]; O["fed"] = pd.DatetimeIndex(sorted(set([t for t in L if t is not pd.NaT and t < pd.Timestamp("2000-08-01")] + list(pd.to_datetime(x[x < "2025-07-01"]))))); return O
def premium():
    rd = reldates(); sp = pd.read_parquet(f"{R1}/new.parquet"); c = sp[sp.m == "^GSPC"].set_index("date").adj; c.index = c.index.astype("datetime64[ns]"); r = (c.pct_change() - rf(c.index))["1955":"2000-07-31"]; O = {k: v[(v >= "1955") & (v < "2000-08-01")] for k, v in rd.items()}; al = O["cpi"].union(O["nfp"]).union(O["fed"]); q = lambda e, r=r: (lambda i, o: dict(value=1e4 * float(i.mean() - o.mean()), se=1e4 * float(np.sqrt(i.var() / len(i) + o.var() / len(o))), inside=1e4 * float(i.mean()), n=len(i)))(r[r.index.isin(e)], r[~r.index.isin(e)]); f = lambda cm: pd.Series(r.index.isin(al).astype(float), r.index).pipe(lambda w: w * r - 2 * w * .0003 * cm); z = {k: q(v, r[v.min():]) for k, v in O.items()}
    fin("HYBD-PREM", f, dict(all=q(al), by_release=z, eras={f"{a}-{e}": q(al, r[a:e]) for a, e in (("1955", "1969"), ("1970", "1984"), ("1985", "2000-07"))}, needed_bp=6., unit="hundredths of a %, release day less other days"), judge=False)
def runup():
    rd = reldates(); al = rd["cpi"].union(rd["nfp"]).union(rd["fed"]); al = al[al >= "1971"]; P = {(k, m): c for k, v in panels(("index", "raw", "money"), part).items() for m, c in v.items()}; L = []; sds = []
    for (k, m), c in P.items(): l = np.log(c); sd = l.diff().rolling(60, min_periods=40).std(); x = -(l.shift(1) - l.shift(6)) / (sd.shift(1) * 5 ** .5); y = (l.shift(-4) - l.shift(1)) / (sd.shift(1) * 5 ** .5); e = pd.DataFrame(dict(t=c.index, x=x.clip(-4, 4), y=y.clip(-4, 4), ev=c.index.isin(al), k=k, m=m)).iloc[::1]; L.append(e["1971":]); sds.append(float(sd.median()))
    e = pd.concat(L).dropna(); r = lambda s: (s.rank() - s.rank().mean()) / s.rank().std(); e["z"] = r(e.x) * r(e.y); by = e.t.dt.to_period("Q").astype(str); a = ev_mean(e.z[e.ev], e.t[e.ev]); o = ev_mean(e.z[~e.ev], e.t[~e.ev]); q = e.groupby([by, "ev"]).z.agg(["sum", "size"]).unstack(); v = a["value"] - o["value"]; inf = ((q["sum"][True] - a["value"] * q["size"][True]) / a["n"] - (q["sum"][False] - o["value"] * q["size"][False]) / o["n"]).fillna(0); se = float(np.sqrt((inf ** 2).sum())); need = res.needed_link(.0004, float(np.median(sds)), 5)
    def f(cm):
        O = {}
        for (k, m), c in P.items(): l = np.log(c); r_ = c.pct_change().fillna(0) - (rf(c.index) if k == "index" else 0); sd = l.diff().rolling(60, min_periods=40).std(); nx = pd.Series(c.index.isin(al), c.index).shift(-1).fillna(False).astype(bool); w = ((-(l.diff(5)) / (sd * 5 ** .5)).clip(-2.5, 2.5) * (.006 / sd).clip(upper=3)).where(nx).ffill(limit=4).fillna(0); O[m] = w.shift(1).fillna(0) * r_ - w.diff().abs().shift(0).fillna(0) * .0004 * cm
        return pd.DataFrame(O).mean(axis=1)["1973":]
    fin("S6-H3", f, dict(release_days=a, other_days=o, difference=dict(value=v, se=se, p=float(st.norm.sf(v / se))), by_class={k: ev_mean(g.z[g.ev], g.t[g.ev]) for k, g in e.groupby("k")}, needed=need, equivalence=res.equivalence(a["value"], a["se"], need)), markets=len(P))
def d5():
    P = {(k, m): c for k, v in panels(("index", "raw", "money"), part).items() for m, c in v.items()}
    def one(k, c, cm): r = c.pct_change().fillna(0) - (rf(c.index) if k == "index" else 0); l = r.cumsum(); s = (np.sign(l.diff(21)) + np.sign(l.diff(63)) + np.sign(l.diff(252))) / 3; v = r.ewm(halflife=30, min_periods=60).std(); w = (s * .006 / v).clip(-3, 3); w = w.where(np.arange(len(w)) % 5 == 0).ffill().fillna(0); return w.shift(2).fillna(0) * r - w.diff().abs().shift(1).fillna(0) * (.0005 if k == "index" else .0004) * cm, (w * 0 + (.006 / v).clip(upper=3)).fillna(0).shift(2) * r
    def f(cm, cl=None, hold_=False): G = {}; [G.setdefault(k, {}).__setitem__(m, one(k, c, cm)[int(hold_)]) for (k, m), c in P.items() if cl in (None, k)]; return pd.DataFrame({k: pd.DataFrame(v).mean(axis=1).pipe(lambda z: z[z.ne(0).cumsum() > 0]).pipe(lambda z: z / z.expanding(250).std().shift(1).where(lambda q: q > 1e-6) * .006) for k, v in G.items()}).mean(axis=1).dropna().clip(-.1, .1)
    fin("MI1-D5", f, dict(by_class={k: res.sr(cal(f(1., k))) for k in ("index", "raw", "money")}, against_holding=b.gain(*(lambda h, x: (h, x.reindex(h.index).fillna(0)))(cal(f(1., None, True)), cal(f(1.)))), without_spot_prices=res.sr(cal(pd.DataFrame({m: one(k, c, 1.)[0] for (k, m), c in P.items() if not m.startswith("D")}).mean(axis=1).dropna()))), markets=len(P))
def wait():
    H = pd.read_parquet(f"{b.RAW}/income/h1.parquet", columns=["s", "h", "c"]); H = H[~H.s.isin(STABLE + ["BTCUSDT"] + [t + "USDT" for t in TEN])]; Z = {}; X = {}
    for m, g in H.groupby("s"):
        if reserve(m) != (part == "reserve") or len(g) < 5000: continue
        c = pd.Series(g.c.values, pd.to_datetime(g.h.values * 3600, unit="s") + pd.Timedelta(hours=1)).sort_index(); c = c[~c.index.duplicated()]; c = c.reindex(pd.date_range(c.index[0], c.index[-1], freq="h")).ffill(limit=48); c = c[c.index < END]; r = c.pct_change().fillna(0).clip(-.6, 2).values; x = c.values; n = len(x); on = np.zeros(n, bool); on[720:] = x[720:] > x[:-720]; dec = c.index.hour == 0; d = c[dec]; v = np.sqrt((d.pct_change() ** 2).ewm(halflife=20, min_periods=20).mean()).reindex(c.index).ffill().values
        base, new = np.zeros(n), np.zeros(n); hb = hn = 0.; sigp = np.nan; t0 = -1
        for i in range(n):
            if dec[i]:
                if on[i] and hb == 0 and v[i] > 0: hb = min(.4 / (v[i] * 365 ** .5), 1.); sigp, t0 = x[i], i
                if not on[i]: hb = hn = 0.; t0 = -1
            if t0 >= 0 and hn == 0 and i >= t0 + 12 and on[i] and x[i] >= sigp and v[i] > 0: hn = min(.4 / (v[i] * 365 ** .5), 1.)
            base[i], new[i] = hb, hn
        f = lambda w, cm: pd.Series(np.r_[0, w[:-1]] * r - np.abs(np.diff(w, prepend=0)) * .0015 * cm, c.index).resample("D").sum(); a, o = f(new, 1.), f(base, 1.); Z[m] = sums(a, o); X[m] = a - o * a.std() / o.std() if o.std() > 0 else a - o; X[m + "|b"] = o
    j = joint(Z, 365); j.pop("draws"); B_ = pd.DataFrame({m: v for m, v in X.items() if m.endswith("|b")}).mean(axis=1); N_ = pd.DataFrame({m: X[m + "|b"] + (X[m]) for m in Z}).mean(axis=1); dump(f"B_WAIT-BTC{SFX}", dict(per_coin=j)); print("WAIT-BTC", b.clean(j), flush=True)
def matched2():
    """After looking: MATCHED-YEARTREND set against the average of its class."""
    P = {(k, m): c for k, v in panels(("shares", "index", "raw"), part).items() for m, c in v.items()}; O = {}; R = {(k, m): (c.pct_change().fillna(0) - (rf(c.index) if k != "raw" else 0)).clip(-.3, .3) for (k, m), c in P.items()}; av = {k: pd.DataFrame({m: r for (q, m), r in R.items() if q == k}).mean(axis=1) for k in ("shares", "index", "raw")}
    def f(cm):
        for (k, m), c in P.items(): r = R[k, m]; a = av[k].reindex(r.index); be = (r.rolling(250, min_periods=120).cov(a) / a.rolling(250, min_periods=120).var()).shift(1).fillna(1.).clip(0, 3); l = np.log(c); sd = l.diff().rolling(60, min_periods=40).std(); q = (l.diff(5) / (sd * 5 ** .5) < -1.5).fillna(False); w = (np.sign(l.diff(250)).where(q) * (.1 / 252 ** .5 / sd).clip(upper=3)).ffill(limit=9).fillna(0); O[m] = w.shift(2).fillna(0) * (r - be.shift(1).fillna(1.) * a) - w.diff().abs().shift(1).fillna(0) * .0005 * cm * 1.3       # the hedges of many markets net out; 30% extra trading is charged
        return pd.DataFrame(O).mean(axis=1)["1989":]
    fin("MATCHED-NEUTRAL", f, markets=len(P))
def strength():
    """Secondary: the same 12-1 month rule on every fund, index and share we have (old file and new), one third each."""
    y = pd.read_parquet(f"{b.RAW}/tech1/yahoo.parquet", columns=["date", "adj", "m", "kind"]); US = {"SPY", "MDY", "IJR", "DIA", "GLD", "TLT", "DX-Y.NYB"}; y = y[(y.kind == "other") & (y.date < END) & ~y.m.str.contains("=") & ~y.m.str.startswith("^") & ~y.m.isin(US)]; E = bd(y.drop_duplicates(["date", "m"]).pivot(index="date", columns="m", values="adj").astype(float)); E.index = E.index.astype("datetime64[ns]"); _, C, G = sharepanel(); I = bd(pd.DataFrame(panels(("index",), part)["index"]))
    def one(E, H, cm, n=252, fr=1 / 3): R = E.pct_change(fill_method=None).clip(-.5, .5); v = R.rolling(60, min_periods=40).std(); s = (np.log(E.shift(21)) - np.log(E.shift(n))) / v; r = inrank(s, H) if H is not None else s.rank(axis=1, pct=True).where(s.notna().sum(axis=1) >= 10); w, q = ((r > 1 - fr) / v).fillna(0), ((r <= fr) / v).fillna(0); Wt = monthly(.5 * w.div(w.sum(axis=1), axis=0).fillna(0) - .5 * q.div(q.sum(axis=1), axis=0).fillna(0)); z = lag2(Wt, R, .0005, cm) - Wt.shift(2).abs().sum(axis=1).fillna(0) / 2 * .005 / 252; z = z[z.ne(0).cumsum() > 0]; return z / z.expanding(250).std().shift(1) * .1 / 252 ** .5
    leg = lambda E, H, side: (lambda R, v: (lambda s: (lambda r, a: monthly(((r > 2 / 3) if side > 0 else (r <= 1 / 3)).astype(float).div(((r > 2 / 3) if side > 0 else (r <= 1 / 3)).sum(axis=1), axis=0).fillna(0)).shift(2).fillna(0).mul(R.fillna(0)).sum(axis=1).sub(a) * side)(inrank(s, H), R.mean(axis=1)))((np.log(E.shift(21)) - np.log(E.shift(252))) / v))(E.pct_change(fill_method=None).clip(-.5, .5), E.pct_change(fill_method=None).rolling(60, min_periods=40).std())
    f = lambda cm: pd.DataFrame(dict(e=one(E, None, cm), i=one(I, None, cm), s=one(C, G, cm))).mean(axis=1).dropna(); fin("FUND-MOMENTUM-ALL", f, dict(neighbours={n: res.sr(cal(pd.DataFrame(dict(i=one(I, None, 1., k), s=one(C, G, 1., k))).mean(axis=1).dropna())) for n, k in (("6 months", 126), ("9 months", 189))}, winners_leg=res.sr(cal(leg(C, G, 1)["1990":])), losers_leg=res.sr(cal(leg(C, G, -1)["1990":])), index_from_2015=res.sr(cal(one(I, None, 1.).dropna())["2015":]), shares_from_2015=res.sr(cal(one(C, G, 1.).dropna())["2015":])))
J = dict(matched2=matched2, strength=strength, frog=frog, value=value, fundmom=fundmom, busy=busy, rev=rev, golddips=golddips, coindips=coindips, matched=matched, hedge=hedge, charts=charts, month=month, premium=premium, runup=runup, d5=d5, wait=wait)
if __name__ == "__main__":
    if "charts" in sys.argv: import tl; sys.path.insert(0, "/home/user/wt/2rwvad/research/tech1/patterns")
    for a in sys.argv[1:]:
        if a in J:
            try: J[a]()
            except Exception as e: import traceback; print("FAILED", a); traceback.print_exc()
