"""N3: releases, Fed days and war news on old decades and unused markets. usage: n3.py h1|d1|causal|dir7"""
import sys, os, json, pickle; sys.path[:0] = ["/tmp/work/news", "/home/user/mint/research/resolve153"]
import res, numpy as np, pandas as pd; from scipy import stats as st; from rd import dates; b = res.b; RAW = "/tmp/e8/raw"; RL = f"{RAW}/r153_news/rel"; STORE = "/home/user/wt/ll06yn/research/timemachine/data/store"; END = pd.Timestamp("2025-07-01")
Y = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["date", "m", "adj", "kind"]); Y = Y[(Y.date < END) & (Y.kind != "share")]; OLD = pd.read_parquet(f"{RAW}/r153_news/old_idx.parquet")
yh = lambda m: Y[Y.m == m].set_index("date").sort_index().adj
def fred(n): x = pd.read_csv(f"{RL}/{n}.csv"); s = pd.Series(pd.to_numeric(x.iloc[:, 1], errors="coerce").values, pd.to_datetime(x.iloc[:, 0])).dropna(); return s[s.index < END]
old = lambda m: OLD[OLD.m == m].set_index("date").sort_index().adj
FXN = dict(yen="DEXJPUS", pound="DEXUSUK", franc="DEXSZUS", canada="DEXCAUS", australia="DEXUSAL", sweden="DEXSDUS", norway="DEXNOUS", denmark="DEXDNUS")
def bond(n, dur): y = fred(n); return (1 - dur * y.diff().fillna(0) / 100).cumprod()
def usd(n): s = fred(n); return s if n in ("DEXUSUK", "DEXUSAL") else 1 / s      # price of the foreign currency in dollars
def two(): x = pd.read_csv(f"{STORE}/f_dgs2_lh.csv.gz"); s = pd.Series(x.value.values, pd.to_datetime(x.t.str[:10])).dropna(); return s[s.index < END]
def score(rows, blk=28):
    """Rank link over all market-days; whole dates kept together in blocks of blk days."""
    t = rows.dropna(); a = t.c.rank() / len(t) - .5; q = t.y.rank() / len(t) - .5; k = pd.DatetimeIndex(t.index).as_unit("s").asi8 // 86400 // blk; g = (a * q).groupby(k).agg(["sum", "size"]); g = pd.DataFrame(dict(s=(a * q).values, k=k)).groupby("k").s.agg(["sum", "size"]); m = g["sum"].sum() / g["size"].sum(); sc = 1 / (a.std() * q.std()); se = ((g["sum"] - m * g["size"]) ** 2).sum() ** .5 / g["size"].sum() * sc; v = m * sc; return dict(link=float(v), se=float(se), p=float(st.norm.sf(v / se)), n=len(t), days=int(t.index.nunique()), markets=int(t.m.nunique()))
def bookSR(rows, h=5, cost=.0005):
    """Reward for risk of an equal-weight book of the events (net and gross); one position per market-event held h sessions, size to equal risk."""
    t = rows.dropna(); O = {}
    for nm, c in (("gross", 0.), ("net", cost)):
        x = (np.sign(t.c) * t.y * h ** .5 * t.v - 2 * c) / (t.v * h ** .5); d = x.groupby(level=0).mean(); yrs = (d.index[-1] - d.index[0]).days / 365.25; k = b._sums([d.values], 6, 3000, 1)[0]; f = (len(d) / yrs) ** .5; O[nm] = dict(sr=float(d.mean() / d.std() * f), se=float(k.std() / d.std() * f))
    return O
show = lambda n, q, s=None: print(f"{n:42s} link {q['link']:+.3f} ({q['se']:.3f}) n {q['n']} days {q['days']} mk {q['markets']}", "" if s is None else {k: (round(v['sr'], 2), round(v['se'], 2)) for k, v in s.items()}, flush=True)
def old_markets():
    M = {k: usd(v)["1976-06":"2000-07-31"] for k, v in FXN.items()} | {"10-year": bond("DGS10", 7.)["1976-06":"2000-07-31"], "30-year": bond("DGS30", 11.)["1977-03":"2000-07-31"], "5-year": bond("DGS5", 4.)["1976-06":"2000-07-31"], "US shares": old("^GSPC")["1976-06":"2000-07-31"], "gold miners": old("^XAU")["1984-01":"2000-07-31"]}; return M
USED = set("6A=F 6B=F 6C=F 6E=F 6J=F 6M=F 6N=F 6S=F GC=F SI=F HG=F PA=F PL=F CL=F HO=F RB=F NG=F ZN=F ZB=F ZF=F TLT SPY EWG EWJ EWU EWA EWC EWZ EWW EWH EWS EWY XLF XLU VNQ XHB".split())
def new_markets():
    skip = USED | {"^GSPC", "^IRX", "^VIX", "GLD", "DIA", "ZT=F"}; o = {}
    for m, q in Y.groupby("m"):
        if m in skip or m.endswith("=X") and m in ("USDCAD=X", "USDCHF=X", "USDMXN=X", "NZDUSD=X") or m.startswith("^"): continue        # foreign indexes close before the release
        o[m] = q.set_index("date").sort_index().adj["2000-08-01":]
    o["gold miners"] = old("^XAU")["2000-08-01":]; return o
def rel_days(lo, hi):
    if lo < "2000": d = pd.DatetimeIndex(sorted(set(dates(10)) | set(dates(50)))); return d[(d >= lo) & (d <= hi)]
    L = [pd.to_datetime(pd.read_csv(f"{STORE}/e_{k}_release.csv.gz").t.str[:10]) for k in ("cpi", "nfp", "fomc")]; d = pd.DatetimeIndex(sorted(set(pd.concat(L)))); return d[(d >= lo) & (d <= hi) & (d < END)]
def z2(): d = two().diff(); return (d / d.shift(1).rolling(60, min_periods=30).std()).clip(-3, 3), d
def drift(M, days, z, h=5, learn=True, sign=None):
    L = []
    for m, p in M.items():
        r = p.pct_change(fill_method=None).clip(-.2, .2); v = (r ** 2).ewm(halflife=20, min_periods=20).mean() ** .5; x = pd.DataFrame(dict(r=r, v=v, y=sum(r.shift(-1 - j) for j in range(1, h + 1)) / (v * h ** .5), same=r / v.shift(1)))
        x = x[x.index.isin(days)]
        if learn: x["z"] = z.reindex(x.index); x = x.dropna(subset=["z", "same"]); x["c"] = x.z * np.sign((x.z * x.same).expanding(24).sum())
        else: x["c"] = sign(m).reindex(x.index); x = x[x.c != 0]
        L.append(x.assign(m=m)[["m", "c", "y", "v"]])
    return pd.concat(L).dropna()
def out(k, o): f = "/tmp/work/news/n3.pkl"; q = pickle.load(open(f, "rb")) if os.path.exists(f) else {}; q[k] = o; pickle.dump(q, open(f, "wb"))
def h1():
    z, _ = z2(); O = {}
    for nm, M, d in (("1977 to July 2000, old decades", old_markets(), rel_days("1976-09-01", "2000-07-31")), ("2000 to 2025, unused markets", new_markets(), rel_days("2000-08-01", "2025-06-30"))):
        t = drift(M, d, z); q = score(t); s = bookSR(t); show(nm, q, s); O[nm] = q | dict(book=s); gm = t[t.m == "gold miners"]; O[nm + ", gold miners"] = score(gm); show("   gold miners", O[nm + ", gold miners"]); sd = drift(M, d, z).assign(y=lambda x: x.y)
        for a, e in (("CPI and jobs", None),) if False else (): pass
        if nm.startswith("1977"):
            for a, lo, hi in (("before 1988", "1976", "1987-12-31"), ("1988 on", "1988", "2000-12-31")): show("   " + a, score(t[lo:hi] if False else t[(t.index >= lo) & (t.index <= hi)]))
    out("h1", O)
PRI = dict(gold=dict(hawkish=-1, growth=-1, dovish=1, riskoff=1), btc=dict(hawkish=-1, growth=1, dovish=1, riskoff=-1))
def d1():
    dy = two().diff() * 100; ds = np.log(old("^GSPC")).diff()
    def cls(d): a, s = dy.get(d, np.nan), ds.get(d, np.nan); return None if not (np.isfinite(a) and np.isfinite(s)) or abs(a) < 1 or abs(s) < .001 else ("hawkish" if s < 0 else "growth") if a > 0 else ("dovish" if s > 0 else "riskoff")
    O = {}; al = pd.DatetimeIndex(sorted(set(rel_days("1976-09-01", "2000-07-31")) | set(rel_days("2000-08-01", "2025-06-30")))); C = {d: cls(d) for d in al}; print(pd.Series(list(C.values())).value_counts().to_dict())
    S = {k: pd.Series({d: float(PRI[k].get(c, 0)) for d, c in C.items()}) for k in PRI}
    om = old_markets(); nm_ = new_markets(); gk = lambda m: S["gold"] if m in ("gold miners", "SI=F", "PL=F", "PA=F", "franc", "yen", "10-year", "30-year", "5-year") else S["btc"]
    for nm, M, days in (("gold miners 1984 to 2000 (gold signs)", {"gold miners": om["gold miners"]}, al), ("gold miners 2000 to 2025 (gold signs)", {"gold miners": nm_["gold miners"]}, al), ("US share indexes 1976 to 2000 (Bitcoin signs)", {m: old(m)["1976-09-01":"2000-07-31"] for m in ("^GSPC", "^IXIC", "^RUT")}, al), ("unused share funds 2000 to 2025 (Bitcoin signs)", {m: p for m, p in nm_.items() if m not in ("gold miners",) and not m.endswith(("=F", "=X", ".NYB")) and m not in ("SLV",)}, al), ("franc and yen 1976 to 2000 (gold signs)", {m: om[m] for m in ("franc", "yen")}, al)):
        t = drift(M, days, None, learn=False, sign=gk); t = t[t.index < "2000-08-01"] if "to 2000" in nm else t[t.index >= "2000-08-01"]; q = score(t); s = bookSR(t); show(nm, q, s); x = (t.c * t.y).groupby(level=0).mean(); q["mean_result"] = [float(x.mean()), float(b._sums([x.values], 8, 3000, 1)[0].std())]; O[nm] = q | dict(book=s)
    for a, e in (("inflation and jobs only, miners", None),): pass
    out("d1", O)
def causal():
    from sklearn.linear_model import LogisticRegression; from sklearn.preprocessing import StandardScaler
    J = pd.read_csv("/tmp/work/news/old/project-thread-2s4rjn/research/causal_pilot/data/fomc_surprises_jk.csv"); J = J[(J.start < "2025-06-20") & (J.Event == "FOMC Rate Decision (Scheduled)") & ~J.start.str.startswith("2020-03-03")]; J["rate"] = J[["ED1", "ED2", "ED3", "ED4"]].mean(axis=1); J["sp"] = J.SP500; J = J.dropna(subset=["rate", "sp"]); pol = np.sign(J.rate) * np.sign(J.sp) < 0; J["mp"], J["cbi"] = np.where(pol, J.rate, 0.), np.where(pol, 0., J.rate); J["d"] = pd.to_datetime(J.start).dt.normalize(); print("meetings from", J.d.min(), len(J))
    MK = {"silver": yh("SI=F"), "platinum": yh("PL=F"), "palladium": yh("PA=F"), "gold miners": old("^XAU"), "dollar index": yh("DX-Y.NYB")} | {k: usd(FXN[k]) for k in ("yen", "pound", "franc", "canada", "australia", "sweden")} | {"10-year": bond("DGS10", 8.), "30-year": bond("DGS30", 15.)}; FE = dict(market=["mom5", "mom20", "vol20"], split=["mom5", "mom20", "vol20", "mp", "cbi", "sp"]); L = []
    for m, p in MK.items():
        p = p.dropna(); c = p.values; dn = p.index.values; lr = np.r_[np.nan, np.diff(np.log(c))]; v = pd.Series(lr).ewm(halflife=20).std().values; O = []
        for q in J.itertuples():
            k = int(np.searchsorted(dn, np.datetime64(q.d), "right")); f = k - 1
            if f < 21 or k + 5 >= len(c): continue
            O.append(dict(d=q.d, mom5=c[f] / c[f - 5] - 1, mom20=c[f] / c[f - 20] - 1, vol20=np.nanstd(lr[f - 19:f + 1]), sp=q.sp, mp=q.mp, cbi=q.cbi, ret=c[k + 5] / c[k] - 1, v=v[f]))
        t = pd.DataFrame(O); y = (t.ret > 0).astype(int).values; yr = t.d.dt.year.values
        for k in FE: t["p_" + k] = np.nan
        for Yr in range(yr.min() + 7, 2026):
            tr = yr < Yr; te = yr == Yr
            if not te.any() or tr.sum() < 50: continue
            for k, co in FE.items(): sc = StandardScaler().fit(t[co][tr]); t.loc[te, "p_" + k] = LogisticRegression(C=.1).fit(sc.transform(t[co][tr]), y[tr]).predict_proba(sc.transform(t[co][te]))[:, 1]
        t = t.dropna(); up = (t.p_market - (t.ret > 0)) ** 2 - (t.p_split - (t.ret > 0)) ** 2; L.append(pd.DataFrame(dict(m=m, c=(t.p_split - .5).values, y=(t.ret / t.v / 5 ** .5).values, v=t.v.values, br=up.values), index=pd.DatetimeIndex(t.d)))
    T = pd.concat(L); O = {}
    for nm, g in (("all unused markets", T), ("silver, platinum, palladium, gold miners", T[T.m.isin(["silver", "platinum", "palladium", "gold miners"])]), ("gold miners", T[T.m == "gold miners"]), ("currencies, dollar and Treasuries", T[~T.m.isin(["silver", "platinum", "palladium", "gold miners"])])): q = score(g, 90); s = bookSR(g); show(nm, q, s); d = g.br.groupby(level=0).mean(); q["split_minus_market_brier"] = [float(d.mean()), float(d.std() / len(d) ** .5)]; print("     ", q["split_minus_market_brier"], g.index.min()); O[nm] = q | dict(book=s)
    out("causal", O)
def dir7():
    g = pd.read_csv(f"{STORE}/g_gpr_1d.csv.gz"); s = pd.Series(g.gprd.values, pd.to_datetime(g.t.str[:10])); s = s[s.index < END - pd.Timedelta(days=14)]; x = np.log(s.rolling(7).mean() / s.rolling(182).mean()); x.index = x.index + pd.Timedelta(days=13); z = b.standard(x).dropna(); print("index from", s.index[0]); O = {}; L = []
    for m, p in (("silver", yh("SI=F")), ("platinum", yh("PL=F")), ("palladium", yh("PA=F")), ("franc", usd("DEXSZUS")["1985-06":]), ("gold miners", old("^XAU")["1984-02":])):
        l = np.log(p); v = l.diff().ewm(halflife=20, min_periods=20).std(); L.append(pd.DataFrame(dict(m=m, c=z.reindex(p.index), y=(l.shift(-2) - l.shift(-1)) / v, v=v)).dropna())
    T = pd.concat(L)
    for nm, g in [("all five", T)] + [(m, q) for m, q in T.groupby("m")] + [("gold miners 1985 to 2000", T[(T.m == "gold miners") & (T.index < "2000-09-01")])]: q = score(g, 91); show(nm, q); O[nm] = q
    out("dir7", O)
if __name__ == "__main__": [print("==", f) or globals()[f]() for f in sys.argv[1:] or ("h1", "d1", "causal", "dir7")]
