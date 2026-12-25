"""Q4: does the cause tell the death of an income before its returns do? Funding incomes of coins; worlds; trend incomes against crowding. q4.py A | B | world | trend"""
from pan import *
import warnings; warnings.filterwarnings('ignore'); mode = sys.argv[1]
def pairs():
    p = pd.read_parquet(f"{RAW}/income/perp.parquet"); p["date"] = pd.to_datetime(p.date); p = p[p.date < END]; f = pd.read_parquet(f"{RAW}/income/funding.parquet"); f["date"] = pd.to_datetime(f.t, unit="s").dt.normalize(); f = f[f.date < END]; T = coins(); s = pd.read_parquet(f"{RAW}/income/coins.parquet"); s["date"] = pd.to_datetime(s.date); S = s[s.date < END].pivot(index="date", columns="s", values="c").astype(float); C = p.pivot(index="date", columns="s", values="c").astype(float); F = f.groupby(["date", "s"]).f.sum().unstack(); oi = pd.read_parquet(f"{RAW}/income/oi.parquet"); oi["date"] = pd.to_datetime(oi.t.str[:10]); oi = oi[oi.date < END]; Q = oi.groupby(["date", "s"]).oi.last().unstack(); O = {}
    for k in C:
        for n in (k, k[4:]):
            if n in S and k in F:
                m = 1000. if n != k else 1.; d = pd.DataFrame(dict(s=S[n], c=C[k] / m, f=F[k])); d["oi"] = Q[k] * C[k] if k in Q else np.nan; d = d.dropna(subset=["s", "c", "f"]); d = d[~d.index.duplicated()]
                if len(d) < 400 or abs(np.log(d.s / d.c)).median() > .05: continue
                r = d.s.pct_change() - d.c.pct_change() + d.f; bad = d.index.to_series().diff().dt.days.gt(2) | r.abs().gt(.2); r[bad] = 0; O[k] = pd.DataFrame(dict(net=r.fillna(0), f=d.f, prem=d.c / d.s - 1, oi=d.oi)); break
    return O
Tb = None
def bills(ix):
    global Tb
    if Tb is None: t = pd.read_csv("/tmp/ext/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; Tb = pd.to_numeric(t, errors="coerce").ffill() / 36500; Tb = Tb[Tb.index < END]
    return Tb.reindex(ix, method="ffill").values
def deaths(y, b, L=180):
    """first day after which the next L days pay less than T-bills while the last L paid more; then at least L days before the next"""
    x = np.r_[0, np.cumsum(y - b)]; n = len(y); o = []; t = L
    while t < n - L:
        if x[t + L] - x[t] < 0 and x[t] - x[t - L] > 0 and x[t] - x[t - L] > .01: o.append(t); t += L
        t += 1
    return o
ew = lambda x, h: pd.Series(x).ewm(halflife=h, min_periods=20).mean().values
def judge(S, D, n, th):
    """lag of each death: first day the score is above its mark, from 90 days before to 180 after (180 = missed). Price of the mark: share of LIVING days (outside those windows) spent above it"""
    lag, on, liv = [], 0, 0
    for k in S:
        v = S[k] > th; w = np.zeros(n[k], bool)
        for d in D[k]: z = np.flatnonzero(v[max(d - 90, 0):d + 181]); lag.append(z[0] - 90 if len(z) else 180); w[max(d - 90, 0):d + 181] = True
        ok = np.isfinite(S[k]) & ~w; on += v[ok].sum(); liv += ok.sum()
    return np.array(lag), on / max(liv, 1)
def tune(S, D, n, rate=.10):
    v = np.concatenate([x[np.isfinite(x)][::20] for x in S.values()]); qs = np.unique(np.quantile(v, np.r_[np.linspace(.02, .95, 40), np.linspace(.955, .999, 20)])); R = [(q, *judge(S, D, n, q)) for q in qs]; ok = [(np.mean(l), q) for q, l, f in R if f <= rate]; return min(ok)[1] if ok else qs[-1]
def scores(d, b):
    y = d.net.values - b; f = d.f.values - b; O = {}; sd = pd.Series(y).ewm(halflife=90, min_periods=30).std().shift(1).values
    for h in (15, 30, 60, 90): O[f"returns, average {h}"] = -ew(y, h)
    z = np.nan_to_num(y / sd); k = .25 * np.nan_to_num(ew(z, 180)); c = np.zeros(len(z))
    for t in range(1, len(z)): c[t] = max(0, c[t - 1] - z[t] + max(k[t - 1], 0))
    O["returns, CUSUM"] = c
    q = pd.Series(f).ewm(halflife=90, min_periods=30).std().shift(1).values; u = np.nan_to_num(f / q); k = .25 * np.nan_to_num(ew(u, 180)); c = np.zeros(len(u))
    for t in range(1, len(u)): c[t] = max(0, c[t - 1] - u[t] + max(k[t - 1], 0))
    O["funding rate, CUSUM"] = c; O["chance (returns, average 30, moved 400 days)"] = np.roll(O["returns, average 30"], 400)
    for h in (3, 7, 14, 30, 60): O[f"funding rate, average {h}"] = -ew(f, h)
    for h in (7, 30): O[f"premium, average {h}"] = -ew(d.prem.values, h)
    oi = np.log(d.oi.where(d.oi > 0)).ffill().values; g = pd.Series(oi); O["crowding, open interest growth 60"] = (g - g.shift(60)).values; O["crowding leaves, open interest fall 60"] = -(g - g.shift(60)).values
    return O
def block(vals, dates, B=2000, L=91):
    q = (pd.DatetimeIndex(dates) - pd.Timestamp("2019-01-01")).days.values // L; u = np.unique(q); g = np.random.default_rng(1); G = [np.asarray(vals)[q == z] for z in u]; return float(np.std([np.concatenate([G[i] for i in g.integers(0, len(u), len(u))]).mean() for _ in range(B)]))
if mode in ("A", "B"):
    P = pairs(); a, b = halves(P); K = a if mode == "A" else b; RES = {"pairs": len(K)}
    for nm in ("funding", "net return"):
        S, D, n, dt = {}, {}, {}, {}
        for k in K:
            d = P[k]; bl = bills(d.index); D[k] = deaths(d.f.values if nm == "funding" else d.net.values, bl); n[k] = len(d); dt[k] = d.index
            for q, v in scores(d, bl).items(): S.setdefault(q, {})[k] = v
        dd_ = [dt[k][t] for k in K for t in D[k]]; o = dict(deaths=len(dd_), quarters=len(set(pd.DatetimeIndex(dd_).to_period("Q"))) if dd_ else 0, by_year=pd.Series([x.year for x in dd_]).value_counts().sort_index().to_dict()); J = json.load(open(OUT + "/q4_A.json"))[nm] if mode == "B" else None; L_ = {}
        for q in S:
            th = tune(S[q], D, n) if mode == "A" else J["rules"][q]["mark"]; l, f = judge(S[q], D, n, th); L_[q] = l; o.setdefault("rules", {})[q] = dict(mark=float(th), months=float(np.mean(l) / 30.4), median=float(np.median(l) / 30.4), living_days_on=f, missed=float((l == 180).mean()), before=float((l < 0).mean()))
        if mode == "A": best = {g: min([q for q in S if q.startswith(g)], key=lambda q: o["rules"][q]["months"]) for g in ("returns", "funding", "premium", "crowding")}
        else: best = J["best"]
        o["best"] = best
        for g in ("funding", "premium", "crowding"): e = (L_[best["returns"]] - L_[best[g]]) / 30.4; o[f"months {g} is earlier than returns"] = [float(e.mean()), block(e, dd_)]
        RES[nm] = o; print("##", nm, o["deaths"], o["quarters"], o["by_year"], best); [print("   ", q, clean(v)) for q, v in o["rules"].items()]; print({k: clean(v) for k, v in o.items() if k.startswith("months")})
        # what would leaving at the alarm have been worth: own money, points a year over T-bills, trading .2% a switch
        for g in ("returns", "funding"):
            z = []; ho = []
            for k in K:
                y = P[k].net.values - bills(P[k].index); s = S[best[g]][k]; out = np.r_[True, np.nan_to_num(s[:-1], nan=9.) > o["rules"][best[g]]["mark"]]; w = (~out).astype(float); z.append(pd.Series(w * y - .002 * np.abs(np.diff(w, prepend=0)), P[k].index)); ho.append(pd.Series(y, P[k].index))
            z, ho = pd.concat(z, axis=1).mean(1), pd.concat(ho, axis=1).mean(1); e = z - ho; m = e.groupby(np.arange(len(e)) // 91).mean(); o[f"leaving by {g} less holding, points on own money"] = [36500 * float(e.mean()), 36500 * float(m.std() / len(m) ** .5), 36500 * float(ho.mean())]; print("   ", g, clean(o[f"leaving by {g} less holding, points on own money"]))
    save("q4_" + mode, RES)
elif mode == "world":
    # planted deaths: income of Sharpe s dies on a random day; cause = level of the income seen with its own noise and reported `lead` days before it reaches returns
    RES = {}; Y = 365
    for s in (.5, 1., 2., 4.):
        for r2 in (.1, .3, .6, .9):
            out = {}
            for nm in ("returns", "cause", "both"):
                S, D, n = {}, {}, {}; g = np.random.default_rng(3)
                for k in range(200):
                    T = 3650; d = int(g.integers(1000, 2600)); mu = np.where(np.arange(T) < d, s, 0.) / Y ** .5; x = mu + g.standard_normal(T); m = np.where(np.arange(T) < d, 1., 0.); e = g.standard_normal(T); e = pd.Series(e).ewm(halflife=30).mean().values; e = e / e.std(); c = m + e * .5 * (1 / r2 - 1) ** .5; q = s / Y ** .5; llr = np.clip(-(q * (x - q / 2)), -9, 9); lc = -(c - .5) / (.25 * (1 / r2 - 1)) / 87.
                    z = llr if nm == "returns" else lc if nm == "cause" else llr + lc; v = np.zeros(T); a = 0.
                    for t in range(T): a = max(0, a + z[t]); v[t] = a
                    S[k], D[k], n[k] = v, d, T
                def jd(th):
                    L, fa, yr = [], 0, 0.
                    for k in S: A = np.flatnonzero(S[k] > th); pre = A[A < D[k]]; fa += len(pre) > 0; yr += D[k] / 365; po = A[A >= D[k]]; L.append((po[0] - D[k]) if len(po) else 3650 - D[k])
                    return np.median(L) / 30.4, fa / yr
                v = np.concatenate([x[::50] for x in S.values()]); R = [jd(t) for t in np.unique(np.quantile(v[v > 0], np.linspace(.3, .999, 60)))]; ok = [a for a, f in R if f <= .05]; out[nm] = float(min(ok)) if ok else None
            RES[f"Sharpe {s}, cause explains {r2}"] = out; print(s, r2, clean(out), flush=True)
    save("q4_world", RES)
else:
    # trend incomes: does crowding or cost tell next half-year's trend income better than its own past?
    from dd import _book
    RES = {}; T = coins(); R = T["r"]; import q1lib as q; H, act = q.trend_books(R, 365, True); x = (H * R.fillna(0) - .0015 * H.diff().abs().fillna(0)).where(act) / .01; f = pd.read_parquet(f"{RAW}/income/funding.parquet"); f["date"] = pd.to_datetime(f.t, unit="s").dt.normalize(); f = f[f.date < END]; F = f.groupby(["date", "s"]).f.sum().unstack().reindex(R.index)
    m = pd.DataFrame(dict(y=x.mean(axis=1))); V = T["qv"].sum(axis=1); L = 180; z = lambda s: s.rolling(30).mean()
    C = {"own last 180 days": m.y.rolling(L).mean(), "funding level (crowding)": -z(F.median(axis=1)), "share of coins in a trend": -(H > 0).where(act).mean(axis=1).rolling(30).mean(), "volume against a year": z(V) / V.rolling(365, min_periods=200).mean(), "links between coins": -R.rolling(60).corr(R.mean(axis=1)).mean(axis=1), "swing": vol(R).median(axis=1)}
    fut = m.y.rolling(L).mean().shift(-L)
    def lk(a, b):
        d = pd.DataFrame(dict(a=a, b=b)).dropna(); r = d.rank(); c = r.a.corr(r.b); g = np.random.default_rng(2); n = len(d); A = r.a.values; z = [np.corrcoef(np.roll(A, int(g.integers(120, n - 120))), r.b.values)[0, 1] for _ in range(500)]; return [float(c), float(np.std(z)), float(np.mean(np.array(z) >= c)), n // L]
    RES["coins"] = {k: lk(v, fut) for k, v in C.items()}; print(clean(RES["coins"]))
    c = pd.read_parquet(f"{RAW}/income/cot.parquet"); c.columns = ["m", "d", "oi", "l", "s"]; c["d"] = pd.to_datetime(c.d).dt.tz_localize(None).dt.normalize(); c = c[c.d < END]; c[["oi", "l", "s"]] = c[["oi", "l", "s"]].apply(pd.to_numeric); c["net"] = (c.l - c.s) / c.oi; N = c.pivot_table(index="d", columns="m", values="net"); y = others(["future"]) if 0 else None
    yy = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["m", "kind"]).drop_duplicates(); fu = [k for k in yy.m if k.endswith("=F")]; o = others(list(yy[yy.m.isin(fu)].kind.unique()))["r"]; mp = {k[:-2]: k for k in fu if k in o}; ks = [k for k in N if k in mp]; print("futures", len(ks), ks)
    if len(ks) >= 5:
        R = o[[mp[k] for k in ks]]["1998":]; R.columns = ks; H, act = q.trend_books(R, 252, False); x = (H * R.fillna(0)).where(act) / .01; A, B, G = [], [], []; N = N[ks].reindex(R.index, method="ffill").shift(4); rk = N.rolling(252 * 3, min_periods=200).rank(pct=True); pr = x.rolling(126, min_periods=80).mean(); ft = x.rolling(126, min_periods=80).mean().shift(-126); lc = []; lp = []; ds = R.index[300:-126:126]
        for t in ds:
            u = pd.DataFrame(dict(c=-rk.loc[t], p=pr.loc[t], f=ft.loc[t])).dropna()
            if len(u) > 8: lc.append(u.c.corr(u.f, method="spearman")); lp.append(u.p.corr(u.f, method="spearman"))
        RES["futures, crowding (speculators' net share, 3-year rank) against next half-year, across markets"] = [float(np.mean(lc)), float(np.std(lc) / len(lc) ** .5), len(lc)]; RES["futures, own last half-year"] = [float(np.mean(lp)), float(np.std(lp) / len(lp) ** .5), len(lp)]; print(clean(RES))
    save("q4_trend", RES)
