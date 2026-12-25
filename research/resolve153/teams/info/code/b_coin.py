"""Coins and shares. usage: b_coin.py hash addr stable disp prem company views volume bigwin rev2 neigh"""
from lib import *
from a_fut import daily, onto, sd1, cotz, tbook
CO = "DE L T PA AX TO HK NS".split()
@functools.lru_cache(None)
def foreign():
    """{country: frame of adjusted closes}, {country: volumes}. Eight countries."""
    P, V = {}, {}
    for c in CO:
        A = {os.path.basename(f)[:-4]: Y(os.path.basename(f)[:-4]) for f in glob.glob(f"{I}/y/*.{c}.csv") if os.path.basename(f)[:-4] not in "AMS.JO IMP.JO CEF.TO PHYS.TO MNT.TO MNS.TO GOLDBEES.NS 1540.T 1541.T 1542.T".split()}
        P[c] = pd.DataFrame({k: a.adj.where(a.adj > 0) for k, a in A.items()}); V[c] = pd.DataFrame({k: a.v for k, a in A.items()}); k = P[c].notna().sum(axis=1) > 3; P[c], V[c] = P[c][k], V[c][k]
    return P, V
def cret(p): return p.pct_change(fill_method=None).clip(-.25, .25)
STABLES = "usdc|usdt|busd|dai|pax$|gusd|husd|tusd|sai|usdk|fdusd|pyusd|frax|lusd|susd|usdd|usde|eurc|usdm|crvusd|buidl|sdai|wbtc|weth|hbtc|renbtc|paxg|xaut|btc$|_avaxc|wnxm|leo_eos|eos_eth|trx_eth|bnb_eth"
import re
def hash_(h, a=30, bb=60):
    f, s = h.rolling(a).mean(), h.rolling(bb).mean(); lo = (f < s).values; o = np.zeros(len(h)); d, run = 1e9, 0
    for i in range(len(h)): d = 0 if (not lo[i] and run >= 5) else d + 1; run = run + 1 if lo[i] else 0; o[i] = np.exp(-d / 30) if not lo[i] else 0.
    return pd.Series(o, h.index)
def late1(s): return s.set_axis(s.index + D)
def pxr(s): return s.pct_change(fill_method=None).clip(-.6, 1.5).dropna()
def hash():
    H, P = cmx("HashRate"), cmx("PriceUSD"); f = lambda a: (std(late1(hash_(H[a])))[H[a].index[0] + 120 * D:], pxr(P[a]), .0015); U = "ltc bch doge etc dash zec eth xmr".split(); H = {k: v for k, v in H.items() if k in P}; new = {a: f(a) for a in H if a not in U + ["btc"]}; old = {a: f(a) for a in U if a in H}
    if "eth" in old: z, r, c = old["eth"]; old["eth"] = (z[:"2022-09-14"], r[:"2022-09-30"], c)
    print("   coins", list(new), list(old)); standard_run("HASH", dict(btc=std(late1(hash_(H["btc"])))), 21, {"mined coins not used before": new}, used=old, ppy={k: 365 for k in ("mined coins not used before", "used before", "all other markets, new and used")})
def addr():
    A, P = cmx("AdrActCnt"), cmx("PriceUSD"); g = lambda q: std(late1(np.log(q.where(q > 0).rolling(28, min_periods=20).mean() / q.where(q > 0).rolling(182, min_periods=150).mean()))); U = "ltc bch doge etc dash zec eth".split(); ok = [a for a in A if a in P and not re.search(STABLES, a) and a != "btc" and A[a].median() >= 100]; f = lambda a: (g(A[a]), pxr(P[a]), .0015); new = {a: f(a) for a in ok if a not in U}; old = {a: f(a) for a in U if a in A}
    print("   coins", len(new), list(new)); n = "coins not used before"; standard_run("ADDRESSES", dict(btc=g(A["btc"])), 21, {n: new}, used=old, ppy={k: 365 for k in (n, "used before", "all other markets, new and used")})
def stable():
    C, Q = coins(); s = cut(pd.read_csv(f"{RAW}/early/stable.csv", index_col=0, parse_dates=True).v.asfreq("D").ffill()); g = lambda s: std((np.log(s) - np.log(s.shift(28))).shift(1).replace([np.inf, -np.inf], np.nan).dropna()); N, H, K = {}, {}, "each chain's own coin"
    for f in sorted(glob.glob(f"{I}/st_*.csv")):
        k = os.path.basename(f)[3:-4]; k2 = "LUNA" if k == "LUNA" else k
        if k2 not in C: continue
        x = cut(pd.read_csv(f, index_col=0, parse_dates=True).v).asfreq("D").ffill(); x = x.where(x > 1e7); r = pxr(C[k2]); z = g(x)
        if k == "LUNA": z, r = z[:"2022-05-01"], r[:"2022-05-12"]
        if len(z.dropna()) > 250: N[k] = (z, r, .0015); H[k] = (z, (r - b.rets().btc.reindex(r.index)).dropna(), .0025)
    print("   chains", list(N)); standard_run("BRK2-STABLE", dict(btc=g(s)), 14, {K: N, "coin minus Bitcoin": H}, ppy={K: 365, "coin minus Bitcoin": 365})
def disp():
    C, Q = coins(); top = Q.rolling(30, min_periods=20).mean().rank(axis=1, ascending=False) <= 50; r7 = np.log(C / C.shift(7)); z = std(r7.where(top).std(axis=1)[r7.where(top).notna().sum(axis=1) >= 15]); P = {}; F, _ = foreign()
    def grp(X, cost, zc): r = X.mean(axis=1); s = np.log1p(X.fillna(0)).rolling(5).sum().where(X.notna()); k = s.notna().sum(axis=1) >= 6; return std(s.std(axis=1)[k], 252, 120), r[k], cost
    for c in F: P[c] = grp(cret(F[c]), .0005, 252)
    G = data3.GROUP; al = [m for m in OLD21 + NEW if m not in ("GC",)]; com = pd.DataFrame({m: fut(m) for m in al if G.get(m) in ("grain", "soft", "meat", "energy", "metal")}); cur = pd.DataFrame({m: fut(m) for m in al if G.get(m) == "currency"}); P["commodity futures"] = grp(com, .0004, 252); P["currency futures"] = grp(cur, .0004, 252)
    standard_run("FG-DISP", dict(btc=z), 7, {"shares of 8 countries, commodities, currencies": P}, h=5)
def wgc():
    import openpyxl; wb = openpyxl.load_workbook("/mnt/project-files/flowgold_raw/wgc_gold_premiums_2026-12-18.xlsx", read_only=True, data_only=True); S = {}
    for k, sh in (("china", "Chinese premiums-discounts"), ("india", "Indian premiums-discounts")):
        q = {}
        for r in wb[sh].iter_rows(values_only=True):
            try: d = pd.Timestamp(r[0])
            except Exception: continue
            if r[0] is None or d is pd.NaT or d >= END: continue            # rows from July 2025 on are dropped unread
            if isinstance(r[1], (int, float)): q[d] = float(r[1])
        S[k] = pd.Series(q).sort_index()
    return S
def comp(S, lag=7):
    gc = Y("GC_F").c; fri = pd.date_range("2003-07-04", "2025-06-27", freq="W-FRI"); P = {}
    for k, s in S.items(): q = 1e4 * s / gc.reindex(s.index, method="ffill"); q.index = q.index + lag * D; q = q.reindex(q.index.union(fri)).ffill(limit=10).reindex(fri); sg = 1 if k == "china" else -1; P[k + " level"] = sg * ((q - q.rolling(52, min_periods=26).mean()) / q.rolling(52, min_periods=26).std()); c = q - q.shift(4); P[k + " change"] = sg * c / c.expanding(52).std()
    P = pd.DataFrame(P).clip(-3, 3); z = P.mean(axis=1); return z / z.expanding(52).std(), P
def prem():
    z, P = comp(wgc()); f = lambda z, m: (onto(z.dropna(), fut(m).index, 7), fut(m), fcost(m)); g = daily(z.dropna()); i = daily(P["india change"].dropna()); oi, ai = own(dict(gold=i), 20); ai.to_frame("r").to_parquet(f"{OUT}/FG-GOLDPREM_india.parquet")
    # daily check from fund prices: Indian and Chinese gold funds against the world price in local money (India sign minus, China plus), 4-week change
    G = Y("GC_F").c; E = {}
    for n, fx, s in (("GOLDBEES.NS", "INR_X", -1), ("518880.SS", "CNY_X", 1)): a = Y(n).c; p = np.log(a) - np.log(G.reindex(a.index, method="ffill")) - np.log(Y(fx).c.reindex(a.index, method="ffill")); p = p.rolling(5).mean(); c = p - p.shift(20); E[n] = s * (c / c.shift(1).rolling(250, min_periods=120).std()).clip(-3, 3).dropna()
    ck = {n: link({"GC": (onto(q, fut("GC").index, 5), fut("GC"), 0)}, 20) for n, q in E.items()}; ck["agreement of the two Indian measures"] = float(pd.concat([i, E["GOLDBEES.NS"]], axis=1).dropna().corr("spearman").iloc[0, 1]); print("   check", ck)
    d = standard_run("FG-GOLDPREM", dict(gold=g), 20, {"silver and platinum": {m: f(z, m) for m in ("SI", "PL")}, "India's change on silver and platinum": {m: f(P["india change"], m) for m in ("SI", "PL")}, "India's change on gold since 2013 (used)": {"GC": f(P["india change"], "GC")}}, extra=dict(india=dict(own=oi), fund_check=ck)); r = oi["real"]; print("   India's change alone on gold: gain", r["eq_pp"], r["se"], "x2", r["x2cost_pp"], "late", r["late_pp"], "alone", r["own_gross"]["sr"], r["own_net"]["sr"], r["own_net"]["se"])
def _company(up, others):
    """While the market itself rises: +1 with company, -1 without, minus the past average of that sign."""
    s = pd.Series(np.where(others >= .5, 1., -1.), up.index).where(up == 1); m = s.shift(1).expanding(120).mean(); return (s - m).where(up == 1).fillna(0.).where(m.notna())
def company():
    F, _ = foreign(); P = {}; W = {}; H = {"with": [], "without": []}
    for c in F:
        p = F[c].ffill(limit=5); r = cret(F[c]); u = (p > p.shift(100)).astype(float).where(p.shift(100).notna() & p.notna()); tot, n = u.sum(axis=1), u.notna().sum(axis=1)
        for m in p:
            o = (tot - u[m].fillna(0)) / (n - u[m].notna()).clip(lower=1); x = r[m].dropna(); z = _company(u[m], o.where(n >= 6)).reindex(x.index); P[m] = (z, x, .0005); W[m] = c; l = np.log1p(x).cumsum(); v = np.log1p(x).ewm(halflife=20, min_periods=20).std(); y = (l.shift(-31) - l.shift(-1)) / (v * 30 ** .5); up = u[m].reindex(x.index) == 1; oo = o.reindex(x.index); H["with"].append(y[up & (oo >= .5)]); H["without"].append(y[up & (oo < .5)])
    # difference between rises with and without company, blocks of 182 days over all markets together
    a = pd.concat([pd.DataFrame(dict(y=pd.concat(H[k]).dropna(), w=float(k == "with"))) for k in H]); g = a.assign(k=(a.index - pd.Timestamp("1990-01-01")).days // 182).groupby(["k", "w"]).y.agg(["sum", "count"]).unstack(fill_value=0).values; q = g[np.random.default_rng(1).integers(0, len(g), (4000, len(g)))].sum(1); d = lambda s: s[..., 1] / s[..., 3] - s[..., 0] / s[..., 2]; v = float(d(g.sum(0))); e = float(d(q).std()); cp = dict(gain=v, se=e, lo=v - 1.645 * e, hi=v + 1.645 * e, p=float(st.norm.sf(v / e)), unit="usual 30-day moves, rise with company minus without", n=len(a)); print("   with minus without", cp)
    C, Q = coins(); top = Q.rolling(30, min_periods=30).mean().rank(axis=1, ascending=False) <= 30; uc = (C > C.shift(30)).astype(float).where(C.shift(30).notna() & top); o = uc.drop(columns="BTC"); sb = o.mean(axis=1).where(o.notna().sum(axis=1) >= 5); zb = _company((C.BTC > C.BTC.shift(30)).astype(float), sb).where(sb.notna()).dropna(); M = pd.DataFrame({m: Y(m + "_F").c for m in ("SI", "PL", "PA", "HG")}).ffill(limit=5); sg = (M > M.shift(100)).astype(float).where(M.shift(100).notna()).mean(axis=1); g = Y("GLD").c; ug = (g > g.shift(100)).astype(float); zg = _company(ug, sg.reindex(g.index).ffill(limit=3)).dropna()
    standard_run("MARKETS1-COMPANY", dict(btc=zb, gold=zg), 30, {"shares of 8 countries": P}, weights={"shares of 8 countries": W}, extra=dict(comparison=cp))
def us():
    A = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["date", "adj", "v", "m", "kind"]); A = A[A.kind == "share"]; A["date"] = pd.to_datetime(A.date); A = A[(A.date < END) & (A.date >= "1995-01-01")].drop_duplicates(["m", "date"]); return A.pivot(index="date", columns="m", values="adj"), A.pivot(index="date", columns="m", values="v")
def views():
    import urllib.parse; O = {os.path.basename(f)[:-5]: pd.Series(json.load(open(f)), dtype=float) for f in glob.glob(f"{I}/wiki/*.json")}; print("   companies", len(O)); p, _ = us(); p = p[p.index >= "2014-06-01"]; r = cret(p); mk = r.mean(axis=1); P = {}
    for s, v in O.items():
        if s not in p: continue
        v.index = pd.to_datetime(v.index); v = cut(v).asfreq("D"); v = v.where(v > 0); x = std(np.log(v.rolling(7, min_periods=5).mean() / v.shift(7).rolling(28, min_periods=20).mean()).rolling(5, min_periods=3).mean(), 365, 90).dropna(); x.index = x.index + D; q = (r[s] - mk).dropna(); P[s] = (onto(x, q.index, 4), q, .0005)
    a = b.gain  # the coin book of Project 226 is the own-history account
    n, S = panel(P, 5); K = link(P, 5, 1); o = dict(new={"company articles, own part of the return": n}, links={"company articles": K}, first="company articles, own part of the return"); save("VIEWS-BTC", o); S.to_frame("r").to_parquet(f"{OUT}/VIEWS-BTC_new.parquet")
def volume():
    x = lambda q: std(np.log(q.where(q > 0).rolling(7, min_periods=5).mean() / q.where(q > 0).rolling(182, min_periods=150).mean()), 365, 90); F, V = foreign(); P, W = {}, {}
    for c in F:
        r = cret(F[c])
        for m in r: q = r[m].dropna(); P[m] = (x(V[c][m].reindex(q.index)), q, .0005); W[m] = "foreign shares"
    p, v = us(); r = cret(p)
    for m in r: q = r[m].dropna(); P[m] = (x(v[m].reindex(q.index)), q, .0005); W[m] = "US shares"
    C, Q = coins(); rk = Q.rolling(30, min_periods=30).mean().rank(axis=1, ascending=False); r = C.pct_change(fill_method=None).clip(-.6, 1.5)
    for m in C:
        t = (rk[m] > 20) & (rk[m] <= 100)
        if t.sum() > 300 and m not in P: q = r[m].dropna(); P[m] = (x(Q[m].reindex(q.index)).where(t.reindex(q.index)), q, .0015); W[m] = "coins 21 to 100"
    a = pd.read_csv(f"{STORE}/y_btc.csv.gz"); a = a[a.t < "2025-07-01"]; vb = cut(pd.Series(a.volume.values, pd.to_datetime(a.t.str[:10]))).asfreq("D"); N = "shares and smaller coins, 3 groups"; g = {N: P, **{k: {m: P[m] for m in P if W[m] == k} for k in sorted(set(W.values()))}}; standard_run("DIR-H2", dict(btc=x(vb)), 1, g, weights={N: W}, ppy={"coins 21 to 100": 365})
def bigwin():
    A, P, M = cmx("AdrActCnt"), cmx("PriceUSD"), cmx("CapMVRVCur"); OLD = set(pd.read_parquet(f"{RAW}/income/cm.parquet", columns=["coin"]).coin.unique()); ok = [a for a in A if a in P and a in M and not re.search(STABLES, a)]; ix = pd.date_range("2012-01-01", END - D); D_ = lambda S, k: pd.DataFrame({a: S[a] for a in k}).reindex(ix)
    def f(k, a, z, cm=1., late=0):
        p, m, u = D_(P, k), D_(M, k), D_(A, k); r = p.pct_change(fill_method=None).clip(-.8, 3); mv = np.log(m.where(m > 0)).shift(2); u = u.where(u > 0); ad = np.log(u.rolling(30, min_periods=20).mean() / u.rolling(365, min_periods=200).mean()).shift(2); h = mv.notna() & ad.notna() & r.notna() & (u.rolling(30).median() >= 100); q = lambda x: (lambda y: y.sub(y.mean(axis=1), axis=0).div(y.std(axis=1), axis=0))(x.where(h)); s = (-q(mv) + q(ad)).where(h.sum(axis=1) >= 6); v = r.rolling(60, min_periods=28).std(); R = s.rank(axis=1, pct=True); g = lambda k: (k.astype(float) / v).pipe(lambda w: w.div(w.sum(axis=1), axis=0).fillna(0)); H = .5 * g(R > 2 / 3) - .5 * g(R <= 1 / 3); H = H[H.index.dayofweek == 6].reindex(ix).ffill().fillna(0).shift(1 + late).fillna(0); return ((H * r.fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .0015 * cm)[a:z], float(h.sum(axis=1)[a:z].mean())
    kn = [a for a in ok if a not in OLD and a != "btc"]; ke = [a for a in ok]; print("   all", len(ke), "outside the old 47:", len(kn), kn); O = {}
    for n, k, a, z in (("all coins, before June 2018", ke, "2013-01-01", "2018-05-31"), ("coins outside the old list, from June 2018", kn, "2018-06-01", "2025-06-30")):
        x, m = f(k, a, z); on = x[x != 0]; O[n] = dict(net=res.sr(x[on.index[0]:], 365), gross=res.sr(f(k, a, z, 0)[0][on.index[0]:], 365), x2=res.sr(f(k, a, z, 2)[0][on.index[0]:], 365), coins_a_day=m, first=str(on.index[0].date())); x[on.index[0]:].to_frame("r").to_parquet(f"{OUT}/BIGWIN_{a[:4]}.parquet"); print("  ", n, {i: (round(v["sr"], 2), round(v["se"], 2)) for i, v in O[n].items() if isinstance(v, dict)}, m, O[n]["first"])
    json.dump(b.clean(O), open(f"{OUT}/BIGWIN-COINS.json", "w"), indent=1)
def rev2():
    def z_(p, n=30, w=365):
        c = p.dropna(); r = c.pct_change(); x = std(np.log(r.rolling(10).std() / r.rolling(60).std()).replace([np.inf, -np.inf], np.nan), w, 90); up = c > c.shift(n); return x.where(up, 0.).where(x.notna()), r.clip(-.25, .25)
    F, _ = foreign(); P, W = {}, {}
    for c in F:
        for m in F[c]: z, r = z_(F[c][m], 21, 252); P[m] = (z, r, .0005); W[m] = c
    bz = z_((1 + b.rets().btc.fillna(0)).cumprod()); gz = z_(Y("GLD").adj, 21, 252); K = "shares of 8 countries"; standard_run("REV2-FEAT", dict(btc=bz[0].dropna(), gold=gz[0].dropna()), 30, {K: P}, weights={K: W})
if __name__ == "__main__":
    for w in sys.argv[1:]: globals()[w]()
