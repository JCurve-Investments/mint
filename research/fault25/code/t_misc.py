"""Tests 5 V2-D4, 6 V2-V3, 16 HYB1-STACK, 17 HYB2-OPTIN, 25 TECH-PICTURE. usage: t_misc.py fed | vol | hyb | pic"""
from t_trend import *
import glob, zipfile, urllib.request
STORE = "/home/user/wt/ll06yn/research/timemachine/data/store"
def store(n, col="close"): x = pd.read_csv(f"{STORE}/{n}.csv.gz"); s = pd.Series(x[col].astype(float).values, pd.to_datetime(x.t, utc=True).dt.tz_localize(None).dt.normalize()); s = s[~s.index.duplicated()]; return s[s.index < END]
def one(p, r, cost, fund=None, hold=None):
    """Small book in a few markets: p = holding for the next day; money() charges the changes; equal parts; three cost levels."""
    out = []
    for k in (0, 1, 2): x = money(p, r, cost, fund, k); out.append(x.sum(axis=1) / max(p.shape[1], 1))
    return out
def fed():
    S = "TLT IEF SHY LQD TIP HYG EMB AGG BWX MUB GLD SLV GDX GDXJ PPLT PALL FXE FXY FXB FXA FXC FXF IYR VNQ XLU EEM EFA EWZ".split(); Y = {s: yh(s) for s in S}; ix = pd.DatetimeIndex(sorted(set().union(*[y.index for y in Y.values()]))); ix = ix[ix.dayofweek < 5]
    O = pd.DataFrame({s: (y.o * y.adj / y.c).where(y.o > 0) for s, y in Y.items()}).reindex(ix); Cc = pd.DataFrame({s: y.adj for s, y in Y.items()}).reindex(ix); sd = Cc.pct_change(fill_method=None).pipe(ewv).reindex(ix)
    y2 = store("f_dgs2_lh", "value"); dy = y2.diff().reindex(ix); ts = dy / dy.rolling(250, min_periods=100).std().shift(1); d = {k: pd.to_datetime(pd.read_csv(f"{STORE}/e_{k}_release.csv.gz").t, utc=True).dt.tz_localize(None).dt.normalize() for k in ("fomc", "cpi", "nfp")}; o = {}
    on = O.shift(-1); fwd = {h: O.shift(-1 - h) / on - 1 for h in (1, 3, 5, 10)}; NET = {}
    def ev(days, h=5, cm=1.):
        q = days[(days < END - 12 * D)]; q = q[q.isin(ix)]; sg = -np.sign(dy.reindex(q)); x = (fwd[h].reindex(q).mul(sg, axis=0) - 2 * .0005 * cm * (sg != 0).values[:, None]) / (sd.reindex(q) * h ** .5); m = x.mean(axis=1)[sg != 0].dropna(); return m
    def rep(m): t = float(m.mean() / (m.std() / len(m) ** .5)); return dict(mean_in_own_swings=round(float(m.mean()), 4), se=round(float(m.std() / len(m) ** .5), 4), p=round(float(st.norm.sf(t)), 4), events=len(m), right=round(float((m > 0).mean()), 3))
    F_ = {k: pd.DatetimeIndex(v) for k, v in d.items()}; F_["ordinary days"] = pd.DatetimeIndex([t for t in ix if t >= pd.Timestamp("2004-01-01") and not any(t in v for v in F_.values())])
    o["PRIMARY Fed days, 5 sessions, after costs"] = rep(ev(F_["fomc"])); o["before costs"] = rep(ev(F_["fomc"], cm=0.)); o["doubled"] = rep(ev(F_["fomc"], cm=2.)); o["inflation days"] = rep(ev(F_["cpi"])); o["jobs days"] = rep(ev(F_["nfp"])); z = F_["ordinary days"]; o["ordinary days"] = rep(ev(z)); o["Fed days by holding time"] = {h: rep(ev(F_["fomc"], h)) for h in (1, 3, 10)}
    o["Fed days to 2014"], o["Fed days 2015 on"] = (rep(ev(F_["fomc"][m])) for m in (F_["fomc"] < "2015", F_["fomc"] >= "2015")); big = ts.reindex(F_["fomc"]).abs() > 1; o["Fed days, big yield moves"] = rep(ev(F_["fomc"][big.values])); m_ = ev(F_["fomc"]); o["per group"] = {}
    for g, L in dict(bonds="TLT IEF SHY LQD TIP HYG EMB AGG BWX MUB", metals="GLD SLV GDX GDXJ PPLT PALL", currencies="FXE FXY FXB FXA FXC FXF", property_utilities_shares="IYR VNQ XLU EEM EFA EWZ").items():
        q = F_["fomc"]; q = q[q.isin(ix)]; x = fwd[5][L.split()].reindex(q).mul(-np.sign(dy.reindex(q)), axis=0) - .001; o["per group"][g] = round(100 * float(x.mean(axis=1).mean()), 3)
    # money: every kind of day apart, held as a small book. Day return is open to open, so the holding decided at close t earns open t+1 to open t+2.
    ro = (O.shift(-1) / O - 1).shift(-1).clip(-.3, .3); w0 = (.10 / 250 ** .5 / sd).clip(upper=4)
    for nm, ds in (("Fed", F_["fomc"]), ("all three", F_["fomc"].append(F_["cpi"]).append(F_["nfp"]))):
        sg = (-np.sign(dy)).where(pd.Series(ix.isin(ds), ix), 0.).fillna(0); hld = sg.rolling(5, min_periods=1).sum().clip(-1, 1); w = w0.mul(hld, axis=0).where(O.notna(), 0.); out = []
        for k in (0, 1, 2): out.append(((w * ro.reindex(columns=w.columns)).fillna(0) - w.diff().abs().fillna(0) * .0005 * k).sum(axis=1) / O.notna().sum(axis=1).clip(lower=1))
        out = [x["2004":][: END - 12 * D] for x in out]; out = [x.set_axis(x.index + pd.tseries.offsets.BDay(2)) for x in out]; o["money, " + nm] = sr(out[1], 252, 63); o["mint, " + nm] = mint(*[x.groupby(x.index).sum().reindex(pd.date_range("2019-01-01", END - D), fill_value=0.) for x in out]); series("V2-D4" if nm == "Fed" else "V2-D4-ALL", out[1])
    save("fed", o)
def rv(z): lr = np.log(z.c).diff(); return (lr ** 2).groupby(lr.index.floor("D")).sum() ** .5
def vol():
    f = f"{F}/dvol_ETH.json"
    if not os.path.exists(f):
        R, a, e = [], pd.Timestamp("2021-03-24"), END - pd.Timedelta(hours=1)
        while a < e:
            z = min(a + 900 * D, e); u = f"https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=ETH&start_timestamp={int(a.timestamp() * 1000)}&end_timestamp={int(z.timestamp() * 1000)}&resolution=43200"; q = json.loads(urllib.request.urlopen(u, timeout=40).read())["result"]; R += q["data"]; a = z
        json.dump(R, open(f, "w"))
    q = pd.DataFrame(json.load(open(f))); dve = pd.Series(q[4].values, pd.to_datetime(q[0], unit="ms")); dve = dve[dve.index < END]; dve = dve[dve.index.hour == 12].pipe(lambda s: s.set_axis(s.index.floor("D"))); dve = dve[~dve.index.duplicated()] / 100
    b1 = pd.read_parquet(f"{RAW}/news/btc1h.parquet"); L = []
    for z in sorted(glob.glob(f"{RAW}/coins/ETH/*.zip")): a = pd.read_csv(zipfile.ZipFile(z).open(zipfile.ZipFile(z).namelist()[0]), header=None); a = a[pd.to_numeric(a[0], errors="coerce").notna()].astype(float); L.append(pd.DataFrame(dict(c=a[4].values), pd.to_datetime(np.where(a[0] > 1e14, a[0] / 1000, a[0]), unit="ms")))
    e1 = pd.concat(L).sort_index(); e1 = e1[~e1.index.duplicated()][:END - pd.Timedelta(hours=1)]; iv1 = pd.read_csv(f"{RAW}/btc_atm_iv_1d.csv", parse_dates=["date"]).set_index("date").atm_iv_1d_ann.pipe(lambda s: s.set_axis(s.index - D)); sk = {a: pd.read_csv(f"{RAW}/volopt/skew_{a}.csv", index_col=0, parse_dates=True).atm.pipe(lambda q: q.set_axis(q.index - D)) for a in ("BTC", "ETH")}; o = {}; sys.path.insert(0, "/home/user/mint/research/p226/teams/volopt/code"); import opt; x_ = opt.day_book("ETH", 0, 1); near_e = pd.Series(x_.iv.values.astype(float), x_.index - 2 * D); near_e = near_e[~near_e.index.duplicated()].sort_index()
    ql = lambda y, f: np.exp(2 * (y - f)) - 2 * (y - f) - 1; G = {}
    for A, h1, dv, near in (("BTC", b1, store("d_btc_dvol_1d") / 100, iv1), ("ETH", e1, dve, near_e)):
        v = np.log(rv(h1).clip(lower=1e-3)); ix = v.index; an = lambda s: np.log(s.reindex(ix).ffill(limit=3) / 365 ** .5); q = pd.DataFrame({"d": v, "w": v.rolling(7).mean(), "m": v.rolling(30).mean(), "dvol": an(dv), "near": an(near)}); o[A + " days with both prices"] = int(q.dropna().shape[0])
        # the raw option price is fixed at the start of day t+1 at the latest known value: option price of day t forecasts day t+1
        for h in (1, 5):
            y = pd.concat([v.shift(-k) for k in range(1, h + 1)], axis=1).mean(axis=1, skipna=False); z = q.assign(y=y).dropna(); S = {"past only": ["d", "w", "m"], "with option prices": ["d", "w", "m", "dvol", "near"], "with index only": ["d", "w", "m", "dvol"], "with near option only": ["d", "w", "m", "near"]}; P = {k: pd.Series(np.nan, z.index) for k in S}; SM = {k: pd.Series(np.nan, z.index) for k in S}
            for Q in pd.date_range("2022-04-01", END, freq="QS"):
                tr = z[z.index < Q - (h + 1) * D]; te = z[(z.index >= Q) & (z.index < Q + pd.DateOffset(months=3))]
                for k, c in S.items(): M_ = np.c_[np.ones(len(tr)), tr[c]]; w = np.linalg.solve(M_.T @ M_ + 1e-3 * np.eye(M_.shape[1]), M_.T @ tr.y); P[k].loc[te.index] = np.c_[np.ones(len(te)), te[c]] @ w; SM[k].loc[te.index] = .5 * np.log(np.mean(np.exp(2 * (tr.y - M_ @ w))))
            for k in list(S)[1:]:
                sq = ((z.y - P["past only"]) ** 2 - (z.y - P[k]) ** 2).dropna(); es = float(b._sums(np.array([sq.values]), 28, 3000, 5)[0].std()); o[f"{A} {h}d {k}, squared error of the log"] = dict(gain_pct=round(100 * float(sq.mean()) / float(((z.y - P["past only"]) ** 2).mean()), 1), z=round(float(sq.mean()) / es, 2)); g = (ql(z.y, P["past only"] + SM["past only"]) - ql(z.y, P[k] + SM[k])).dropna(); G[A, h, k] = g; s = b.bmean(g.values, 28) if hasattr(b, "bmean") else None; e = b._sums(np.array([g.values]), 28, 3000, 5)[0].std(); m = float(g.mean()); o[f"{A} {h}d {k}"] = dict(gain_pct=round(100 * m / float(ql(z.y, P['past only'] + SM['past only']).mean()), 1), z=round(m / float(e), 2), p=round(float(st.norm.sf(m / float(e))), 5), days=len(g))
            if h == 1: G[A, "P"] = P; G[A, "ret"] = np.log(h1.c.groupby(h1.index.floor("D")).last()).diff()
    x = pd.concat([G["BTC", 1, "with option prices"], G["ETH", 1, "with option prices"]], axis=1).dropna(); m = x.mean(axis=1); e = float(b._sums(np.array([m.values]), 28, 3000, 5)[0].std()); o["PRIMARY next day, both coins"] = dict(gain=round(float(m.mean()), 4), se=round(e, 4), p=round(float(st.norm.sf(float(m.mean()) / e)), 6), days=len(m))
    # what is it worth: a 30-day trend long/flat, sized by each forecast
    B_ = {}
    for k in ("past only", "with option prices"):
        W_ = pd.DataFrame({A: ((G[A, "ret"].rolling(30).sum() > 0).astype(float) * (.02 / np.exp(G[A, "P"][k]))).clip(upper=2) for A in ("BTC", "ETH")}).dropna(); R_ = pd.DataFrame({A: np.expm1(G[A, "ret"]) for A in ("BTC", "ETH")}).reindex(W_.index); B_[k] = one(W_, R_, .001)
    o["money: size by the better forecast against size by past only"] = eqgain(B_["past only"][1], B_["with option prices"][1]); o["doubled"] = eqgain(B_["past only"][2], B_["with option prices"][2])["gain"]; o["mint, better sized book"] = mint(*B_["with option prices"])["points"]; o["mint, plain book"] = mint(*B_["past only"])["points"]; save("vol", o)
def blend(X, y, lag, start, lams=(300.,), step="QS"):
    """Heavily shrunken ridge, refitted each quarter on finished outcomes; always gives a forecast."""
    X = X.copy(); f = pd.Series(0., X.index); W = {}
    for Q in pd.date_range(start, END, freq=step):
        tr = X.index < Q - lag * D; te = (X.index >= Q) & (X.index < Q + pd.DateOffset(months=3)); ok = tr & y.notna().values; mu, sd = X[ok].mean(), X[ok].std().replace(0, np.nan); Z = ((X - mu) / sd).clip(-3, 3).fillna(0).values
        if ok.sum() < 300 or not te.any(): continue
        A = Z[ok]; yy = y[ok].clip(-3, 3).values; w = np.linalg.solve(A.T @ A + len(A) * np.eye(A.shape[1]) * 1., A.T @ yy); f[te] = Z[te] @ w; W[str(Q)[:7]] = w
    return f, W
def act(f, r, mult=1.): a = f.abs().where(f != 0).expanding(60).mean().ffill(); return ((f / a).clip(-2, 2).fillna(0) * (.10 / 365 ** .5 / ewv(r)).clip(upper=2)).rolling(5, min_periods=1).mean() * mult
def hyb():
    sys.path.insert(0, "/home/user/wt/ll06yn/research/hybrid/engine"); os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1"); import hybrid as hy; o = {}; bk = {}; R_ = b.rets(); FA = {}
    for a, cost in (("btc", .001), ("gold", .0004)):
        D_ = hy.sim.Data(a, start=hy.START[a]); X, _ = hy.features(D_); ix = pd.DatetimeIndex(D_.days); X = pd.DataFrame({k: v[1] for k, v in X.items()}, ix); r = R_[a].reindex(ix).fillna(0); ok = X.notna().mean() > .02; X = X.loc[:, ok].shift(-1); FA[a] = X
        lp = np.log1p(r).cumsum(); y = (lp.shift(-5) - lp) / (ewv(r) * 5 ** .5); X = X.where(X.notna()); o[a + " inputs"] = X.shape[1]; g = np.random.default_rng(16); pl = pd.DataFrame(g.standard_normal(X.shape), ix, X.columns); nu = [c for c in X.columns]; ysim = pd.Series(g.standard_normal(len(ix)), ix); c_ = []
        for amp in (0., .10): yy = (ysim + amp * pl.iloc[:, 0]); f, _ = blend(pl, yy, 7, "2018-01-01"); c_.append(round(float(f["2018":].corr(yy["2018":], method="spearman")), 3))
        o[a + " control: link of forecast with outcome, nothing planted / link .10 planted"] = c_; f, W = blend(X, y, 7, "2020-01-01"); ff = f["2020":]; yy = y["2020":]; bk[a] = (act(f, r)["2020":], r["2020":], cost); L = b.link(ff[yy.notna()].values, yy.dropna().values, L=60); o[a + " link with next 5 days"] = {k: round(float(L[k]), 4) for k in ("link", "se")}; P = [money(bk[a][0].to_frame(), bk[a][1].to_frame().set_axis([0], axis=1).set_axis(bk[a][0].to_frame().columns, axis=1), cost, None, k).iloc[:, 0] for k in (0, 1, 2)]; bk[a + "P"] = P; o[a + " book"] = sr(P[1]); o[a + " doubled"] = sr(P[2])["sr"]; o[a + " biggest weights"] = {X.columns[i]: round(float(W[max(W)][i]), 4) for i in np.argsort(-np.abs(W[max(W)]))[:6]}
    T = [pd.concat([bk["btcP"][k], bk["goldP"][k]], axis=1).fillna(0).mean(axis=1) for k in (0, 1, 2)]; o["PRIMARY both, small book beside MINT"] = mint(*T); o["both"] = sr(T[1]); o["by year"] = {int(q): round(100 * float(z.sum()), 1) for q, z in T[1].groupby(T[1].index.year)}; series("HYB1-STACK", T[1]); save("hyb1", o)
    # 17: the option inputs alone
    o = {}; W_, Rr = {}, {}; c = coins(); LK = []
    for A in ("BTC", "ETH"):
        s = pd.read_csv(f"{RAW}/volopt/skew_{A}.csv", index_col=0, parse_dates=True); s.index = s.index - D; s = s[s.index < END].asfreq("D").ffill(limit=5); r = (R_.btc if A == "BTC" else c["r"]["ETH"]).reindex(s.index).fillna(0); v = ewv(r) * 365 ** .5; lp = np.log1p(r).cumsum(); X = pd.DataFrame({"option price against swings": np.log(s.atm / v), "lean of puts against calls": s.rr, "change in lean, week": s.rr.diff(7), "change in price, week": np.log(s.atm).diff(7), "wings": np.log((s.put + s.call) / 2 / s.atm), "lean x month": s.rr * np.sign(lp.diff(30))}); y = (lp.shift(-5) - lp) / (ewv(r) * 5 ** .5); f, W = blend(X, y, 7, "2020-07-01"); ff, yy = f["2020-07":], y["2020-07":]; k = yy.notna() & (ff != 0); L = b.link(ff[k].values, yy[k].values, L=60); o[A + " link"] = {q: round(float(L[q]), 4) for q in ("link", "se")}; o[A + " weights"] = dict(zip(X.columns, np.round(W[max(W)], 4).tolist())); W_[A] = act(f, r)["2020-07":]; Rr[A] = r["2020-07":]
    P = one(pd.DataFrame(W_), pd.DataFrame(Rr), .001); o["PRIMARY both, net"] = sr(P[1]); o["gross"] = sr(P[0])["sr"]; o["doubled"] = sr(P[2])["sr"]; o["mint"] = mint(*P); o["each"] = {A: sr(one(pd.DataFrame(W_)[[A]], pd.DataFrame(Rr)[[A]], .001)[1]) for A in W_}
    q = pd.read_csv("/home/user/wt/ll06yn/research/hybrid/options/out/forecasts_btc.csv", parse_dates=["date"]); q = q[(q.model == "opt_gex") & (q.insample == 0) & (q.date < END)].set_index("date"); r = R_.btc.reindex(q.index); vv = r.abs().shift(-1) / ewv(R_.btc).reindex(q.index); o["dealer position, days on record"] = len(q); o["dealer position negative: next day's size of move against usual"] = [round(float(vv[q.gex_neg == 1].mean()), 3), round(float(vv[q.gex_neg == 0].mean()), 3), int((q.gex_neg == 0).sum())]; series("HYB2-OPTIN", P[1]); save("hyb2", o)
def _job(a):
    sys.path.insert(0, "/home/user/wt/2rwvad/research/tech1/forward"); import reader as rd; s, weeks = a; y = yh(s); L = []; O_ = []; n = y.index
    for w in weeks:
        i = n.searchsorted(w, "right"); z = y.iloc[max(0, i - 160):i]
        if len(z) < 125 or (w - z.index[-1]).days > 0 or i + 11 >= len(n): continue
        p = rd.prepare(*(z[k].values for k in ("o", "h", "l", "c", "v", "adj")))
        if p is None: continue
        g = (y.adj / y.c).values; o_ = y.o.values * g; o_ = np.where(o_ > 0, o_, y.adj.values); L.append(rd.paint(*p[:4])); O_.append((w, s, p[4], o_[i + 5] / o_[i] - 1, o_[i + 10] / o_[i] - 1))
    if not L: return None
    L = np.array(L); sc = np.concatenate([rd.score(L[j:j + 64]) for j in range(0, len(L), 64)]); return pd.DataFrame(O_, columns=["w", "s", "vol", "r1", "r2"]).assign(sc=sc)
def pic():
    from concurrent.futures import ProcessPoolExecutor
    f = f"{F}/pic.parquet"
    if not os.path.exists(f):
        S = [s[:-5] for s in os.listdir(f"{F}/yh") if s.rsplit(".", 2)[-2] in ("HK", "KS", "T", "L", "SW", "SA", "TO", "PA", "DE", "AX", "ST", "NS") and not s.startswith("i_")]; wk = pd.date_range("2015-01-07", END - 16 * D, freq="W-WED")
        with ProcessPoolExecutor(4) as ex: q = pd.concat([x for x in ex.map(_job, [(s, wk) for s in S]) if x is not None])
        q.to_parquet(f)
    q = pd.read_parquet(f); q["x"] = q.s.str.rsplit(".", n=1).str[-1]; o = dict(shares=int(q.s.nunique()), pictures=len(q)); G = q.groupby(["w", "x"]); q = q[G.s.transform("count") >= 8].copy(); G = q.groupby(["w", "x"]); q["y"] = q.r2.clip(-.5, .5) / (q.vol * 10 ** .5); q["y"] -= G.y.transform("mean"); q["k"] = G.sc.rank(pct=True); q["ky"] = G.y.rank(pct=True); G = q.groupby(["w", "x"]); q["k"] -= G.k.transform("mean"); q["ky"] -= G.ky.transform("mean")
    pr = (q.k * q.ky).groupby(q.w).mean() / (q.k ** 2).mean(); boot = lambda s: float(b._sums(np.array([s.values]), 13, 3000, 5)[0].std()); o["PRIMARY rank link inside each exchange"] = dict(link=round(float(pr.mean()), 4), se=round(boot(pr), 4), p=round(float(st.norm.sf(pr.mean() / boot(pr))), 4), weeks=len(pr)); o["to 2019 / 2020 on"] = [round(float(pr[:"2019"].mean()), 4), round(float(pr["2020":].mean()), 4)]; o["by exchange"] = {k: round(float((z.k * z.ky).mean() / (z.k ** 2).mean()), 4) for k, z in q.groupby("x")}
    n = G.s.transform("count"); m = np.maximum((n / 10).round(), 1); rk = G.sc.rank(method="first"); q["pos"] = ((rk > n - m) * 1. - (rk <= m) * 1.) / m; q["w1"] = q.pos / q.vol * .01
    nx = q.x.nunique(); pw = q.pivot_table(index="w", columns="s", values="w1").fillna(0) / nx; r1 = q.pivot_table(index="w", columns="s", values="r1").reindex_like(pw).fillna(0).clip(-.5, .5); h = (pw + pw.shift(1).fillna(0)) / 2; out = [(h * r1).sum(axis=1) - h.diff().abs().fillna(h.abs()).sum(axis=1) * .001 * k for k in (0, 1, 2)]
    o["money before costs, after, doubled (Sharpe)"] = [sr(x, 52, 13) for x in out]; o["turnover a year"] = round(float(h.diff().abs().sum(axis=1).mean() * 52 / h.abs().sum(axis=1).mean()), 1)
    dd = [x.set_axis(x.index + 8 * D).reindex(pd.date_range(x.index[0], END - D), fill_value=0.) for x in out]; o["mint"] = mint(*dd); series("TECH-PICTURE", dd[1]); save("pic", o)
if __name__ == "__main__": globals()[sys.argv[1]]()
