"""Fast ideas on 40 coins never used in minutes (15-minute bars), and on coins' own headlines. usage: fast.py shock jumps lever orders state speed"""
from mc import *
T0 = pd.Timestamp("2020-01-01"); NB = int((END - T0).total_seconds() // 900)
def bars(name="k15"):
    """{coin: h, l, c, q, b on a full 15-minute grid from January 2020}; bar i covers i to i+1."""
    d = pd.read_parquet(f"{N_}/{name}.parquet"); i = d.t.values // 15 - T0.value // 10**9 // 900; O = {}; s = d.s.values; k = np.argsort(s, kind="stable"); s, i = s[k], i[k]; V = {f: d[f].values[k] for f in "hlcqb"}; e = np.flatnonzero(np.r_[True, s[1:] != s[:-1], True])
    for a, z in zip(e[:-1], e[1:]):
        ok = (i[a:z] >= 0) & (i[a:z] < NB); x = {}
        for f in V: y = np.full(NB, np.nan); y[i[a:z][ok]] = V[f][a:z][ok]; x[f] = y
        O[s[a]] = x
    return O
def minute_coin(s):
    m = pd.read_parquet(f"{RAW}/trend/m_{s}USDT.parquet"); a = m.t.values * 60; g = int(T0.value // 10**9 // 60); i = m.t.values - g; n = NB * 15; O = {}
    for f in "hlc": x = np.full(n, np.nan); k = (i >= 0) & (i < n); x[i[k]] = m[f].values[k]; O[f] = x
    c = pd.Series(O["c"]).ffill().values; return O["h"], O["l"], c
WK = lambda i: (np.asarray(i) // 672); YR = lambda i: (T0 + pd.to_timedelta(np.asarray(i) * 15, unit="min")).year
def events(B, th, base, side, hold, lag, gap=None, rest=False):
    """Move of one 15-minute bar beyond th usual sizes (usual = root mean square of the `base` bars before). side +1 follow, -1 fade. One trade a coin at a time. Returns gross % and in daily units."""
    L = []
    for s, x in B.items():
        c = x["c"]; r = np.full(NB, np.nan); r[1:] = np.log(c[1:] / c[:-1]); r2 = pd.Series(r * r); sd = np.sqrt(r2.rolling(base, min_periods=int(base * .8)).mean().shift(1)).values; z = r / sd; J = np.flatnonzero(np.abs(np.nan_to_num(z)) > th); free = 0; day = np.sqrt(r2.rolling(1920, min_periods=960).mean().shift(1) * 96).values
        for j in J:
            if j < free or j + lag + hold >= NB: continue
            free = j + hold; d = side * np.sign(z[j]); p = c[j + lag]
            if rest:
                p = c[j]; ok = x["l"][j + 1] < p * (1 - 1e-4) if d > 0 else x["h"][j + 1] > p * (1 + 1e-4)
                if not ok: continue
            e = c[j + lag + hold]; g = d * (e / p - 1); L.append((s, j, d, 100 * g, g / day[j], z[j]))
    return pd.DataFrame(L, columns="s j d g u z".split()).dropna()
def summ(E, cost, rest=False):
    w = WK(E.j); y = YR(E.j); f = lambda k, c="g": tstat(E[c][k], w[k]) if k.sum() > 60 else None; a = np.ones(len(E), bool); o = dict(gross_pct=f(a), net_pct=tstat(E.g - 100 * cost, w), usual_day_units=f(a, "u"), up=f((E.d > 0).values), down=f((E.d < 0).values), years={"2020-21": f(y <= 2021), "2022-23": f((y >= 2022) & (y <= 2023)), "2024-25": f(y >= 2024)}, coins=int(E.s.nunique()), coins_positive=int((E.groupby("s").g.mean() > 0).sum()), poker=b.expected_value(E.g / 100 - cost)); o["equivalence"] = res.equivalence(o["gross_pct"]["value"], o["gross_pct"]["se"], 100 * cost); return o
def stream_(E, cost, hold, cap=.1):
    """Daily book: a tenth of the money a trade, less when more than ten are open; booked on the day of exit."""
    E = E.sort_values("j"); n = np.searchsorted(E.j.values, E.j.values, "right") - np.searchsorted(E.j.values, E.j.values - hold, "right"); w = np.minimum(cap, 1 / np.maximum(n, 1)); d = (T0 + pd.to_timedelta((E.j.values + hold) * 15, unit="min")).normalize(); f = lambda k: pd.Series((E.g.values / 100 - k * cost) * w, d).groupby(level=0).sum().reindex(pd.date_range(d.min(), END - D)).fillna(0); return f(0), f(1), f(2)
def shock():
    B = bars(); O = {"signal price, 4 h (primary)": (E := events(B, 4., 96, -1, 16, 0))}; o = dict(primary=summ(E, .003)); o["resting"] = summ(events(B, 4., 96, -1, 16, 0, rest=True), .0007); o["later_15min"] = summ(events(B, 4., 96, -1, 16, 1), .003)["gross_pct"]; o["others_gross"] = {n: tstat(q.g, WK(q.j)) for n, q in {"3 usual": events(B, 3., 96, -1, 16, 0), "6 usual": events(B, 6., 96, -1, 16, 0), "1 h": events(B, 4., 96, -1, 4, 0), "24 h": events(B, 4., 96, -1, 96, 0)}.items()}; o["book"] = J(*stream_(E, .003, 16), "x_shock"); save("S3-SHOCK", o)
def jumps():
    B = bars(); E = events(B, 5., 672, 1, 96, 1); o = dict(primary=summ(E, .003), at_futures_cost=res.equivalence(tstat(E.g, WK(E.j))["value"], tstat(E.g, WK(E.j))["se"], .10)); m = {}
    # the ordinary rise of coins taken out: same coin, same side, average 24 h result in the same quarter
    drift = []
    for s, x in B.items(): c = x["c"]; f = np.full(NB, np.nan); f[:-96] = 100 * (c[96:] / c[:-96] - 1); q = pd.Series(f).groupby(np.arange(NB) // 8736).mean(); k = E.s == s; drift.append(pd.Series(E.d[k] * q.reindex(E.j[k].values // 8736).values, E.index[k]))
    dr = pd.concat(drift).reindex(E.index); o["beyond_ordinary_drift_pct"] = tstat(E.g - dr, WK(E.j)); o["others_gross"] = {n: tstat(q.g, WK(q.j)) for n, q in {"at once": events(B, 5., 672, 1, 96, 0), "4 usual": events(B, 4., 672, 1, 96, 1), "6 usual": events(B, 6., 672, 1, 96, 1), "6 h": events(B, 5., 672, 1, 24, 1)}.items()}; r = events(B, 5., 672, 1, 96, 0, rest=True); o["resting"] = summ(r, .0007); o["book"] = J(*stream_(E, .003, 96), "x_jumps"); save("JUMPS", o)
def ny(h, days): return (((days + pd.Timedelta(hours=h)).tz_convert("UTC").tz_localize(None) - T0).total_seconds().values // 900).astype(int) - 1
def lever():
    B = bars(); B["ETHUSDT"] = (lambda q: dict(c=q[2][14::15]))(minute_coin("ETH")); hol = set(pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["date", "m"]).query("m=='GLD'").date); days = pd.date_range("2020-01-02", "2025-06-30", freq="B", tz="America/New_York"); days = days[[d.tz_localize(None) in hol for d in days]]; a, z = ny(15, days), ny(16, days); nd = days.tz_localize(None); L = []
    for s, x in B.items(): c = x["c"]; q = pd.DataFrame(dict(m=c[a] / np.r_[np.nan, c[z][:-1]] - 1, h=100 * (c[z] / c[a] - 1)), nd).dropna(); q["s"] = s; L.append(q)
    q = pd.concat(L); q["g"] = np.sign(q.m) * q.h; q = q[q.index >= "2020-09-01"]; w = lambda k: tstat(q.g[k], q.index[k].to_period("W")); e = q.s == "ETHUSDT"; t = q.index >= "2024-06-04"; O = dict(ethereum_with_fund=w(e & t), ethereum_before=w(e & ~t), coins40=w(~e), coins40_since_june_2024=w(~e & t), after_big_moves=w(~e & (q.m.abs() > .05)))
    try:
        P = pd.read_parquet(f"{N_}/shares60m.parquet"); P["s_"] = P.s; R = []
        for s, g in P.groupby("s"):
            g = g.sort_values("t"); g["d"] = g.t.dt.normalize(); last = g[g.t.dt.hour == 15].drop_duplicates("d").set_index("d"); pc = last.c.shift(1); R.append(pd.DataFrame(dict(m=last.o / pc - 1, h=100 * (last.c / last.o - 1), s=s)).dropna())
        R = pd.concat(R); R["g"] = np.sign(R.m) * R.h; f = R.s.isin(["MSTR", "COIN", "NVDA", "TSLA"]); u = lambda k: tstat(R.g[k], R.index[k].to_period("W")); O["shares_with_double_funds"] = u(f); O["other_shares"] = u(~f); O["each"] = {s: u(R.s == s) for s in R.s.unique()}; O["note"] = "half hour from 15:30, last hourly bar of Yahoo"
    except FileNotFoundError: pass
    O["pooled_new"] = tstat(q.g[(e & t)], q.index[e & t].to_period("W")); save("LEVERAGED-FUNDS", O)
def orders():
    """Orders at each change of the 30-day trend (four books a day). Rest at the price of the decision for 30 minutes."""
    B = bars(); L = []
    def flips(c, h, l, s, step=1):
        n = 2 * step
        for hr in (0, 24, 48, 72):
            i = np.arange(hr + 96 * 31, len(c) // step, 96); i = i[i * step + n < len(c)]; p = c[i * step - 1]; on = p > c[(i - 2880) * step - 1]; k = np.flatnonzero(on[1:] != on[:-1]) + 1; k = k[np.isfinite(p[k]) & np.isfinite(c[(i[k] - 2880) * step - 1]) & np.isfinite(c[(i[k - 1] - 2880) * step - 1])]
            for j in k:
                a = i[j] * step; g = 1 if on[j] else -1; q = p[j]; f = np.nanmin(l[a:a + n]) < q * (1 - 1e-4) if g > 0 else np.nanmax(h[a:a + n]) > q * (1 + 1e-4); L.append((s, i[j], g, f, 0. if f else -100 * g * (c[a + n - 1] / q - 1), -100 * g * (c[a + n - 1] / q - 1)))
    for s, x in B.items(): flips(x["c"], x["h"], x["l"], s)
    for s in ("BTC", "ETH"): h, l, c = minute_coin(s); flips(c, h, l, s + " minutes", 15)
    E = pd.DataFrame(L, columns="s j g f x drift".split()).dropna(); O = {}
    for n, k in {"coins40": ~E.s.str.contains("minutes"), "BTC": E.s == "BTC minutes", "ETH": E.s == "ETH minutes"}.items(): q = E[k]; w = WK(q.j); fr = float(q.f.mean()); a = tstat(q.x, w); O[n] = dict(orders=len(q), filled=fr, saving_before_fees_pct=a, with_002=tstat(q.x + .02 * q.f, w), with_003=tstat(q.x + .03 * q.f, w), fee_gap_needed_pct=-a["value"] / fr, fee_gap_needed_range=[-a["hi"] / fr, -a["lo"] / fr], drift_if_all_wait=tstat(q.drift, w), unfilled_cost=float(q.x[~q.f].mean()), buys=tstat(q.x[q.g > 0], w[q.g > 0]), sells=tstat(q.x[q.g < 0], w[q.g < 0]))
    save("ORDERS-PATIENT", O)
def feat_h(a):
    c = a.c; l = np.log(c); r = l.diff(); x = pd.DataFrame({f"r{k}": l.diff(k) for k in (1, 6, 24, 72)}); x["vol24"] = r.rolling(24).std() * 24 ** .5; x["volratio"] = x.vol24 / (r.rolling(168).std() * 24 ** .5); g = (a.h - a.l) / c; x["range24"] = g.rolling(24).mean(); x["rangez"] = (g - g.rolling(168).mean()) / g.rolling(168).std(); x["trend168"] = c / c.rolling(168).mean() - 1; return x
def wf(X, y, h=1, mt=500, C=.1):
    from sklearn.linear_model import LogisticRegression; from sklearn.preprocessing import StandardScaler
    P = pd.Series(np.nan, X.index); fx = np.isfinite(X).all(axis=1); ok = fx & y.notna(); Qs = X.index.to_period("Q")
    for q in Qs.unique():
        te = np.flatnonzero(Qs == q); tr = np.flatnonzero(ok.values); tr = tr[tr + h < te[0]]
        if len(tr) < mt: continue
        s = StandardScaler().fit(X.values[tr]); m = LogisticRegression(C=C, max_iter=500).fit(s.transform(X.values[tr]), (y.values[tr] > 0).astype(int)); u = m.predict_proba(s.transform(X.values[tr]))[:, 1]; k = te[fx.values[te]]; P.iloc[k] = 0. if not len(k) else (m.predict_proba(s.transform(X.values[k]))[:, 1] - u.mean()) / max(u.std(), 1e-6) # = (m.predict_proba(s.transform(X.values[k]))[:, 1] - u.mean()) / max(u.std(), 1e-6)
    return P
def state():
    B = bars(); ix = pd.date_range(T0 + pd.Timedelta(hours=1), END, freq="h"); P = {}; G, N, N2, R = {}, {}, {}, []
    for s, x in B.items():
        f = lambda v, g: getattr(np, g)(v.reshape(-1, 4), axis=1); A_ = pd.DataFrame(dict(c=x["c"][3::4], h=f(x["h"], "max"), l=f(x["l"], "min")), ix); F_ = feat_h(A_); F_ = F_[F_.index.hour == 0]; y = np.log(A_.c.shift(-24) / A_.c).reindex(F_.index); z = wf(F_, y); z.index = z.index - D; y.index = y.index - D; v = np.exp(y.shift(1)) - 1; P[s] = (z, y); g, n, n2 = res.book(z.dropna(), v[z.first_valid_index():], .0015, 1); G[s], N[s], N2[s] = g, n, n2; R.append(float(z.corr(z.shift(1)))); 
    k = plink(P); vol = float(np.nanmedian([p[1].std() for p in P.values()])); m = lambda X: pd.DataFrame(X).mean(axis=1).dropna(); need = {c: res.needed_link(c / 100, vol, 1, float(np.mean(R))) for c in (.15, .10, .05)}; save("S1-STATE", dict(link=k, honest_link=honest(P), rho=float(np.mean(R)), vol_day=vol, needed_link_by_cost_side=need, equivalence=res.equivalence(k["link"], k["se"], need[.15]), needed_bitcoin=res.needed_link(.001, .035, 1, float(np.mean(R))), book_gross_pct=boot(m(G)), book_net_pct=boot(m(N)), book_sr_gross=res.sr(m(G)), book_sr_net=res.sr(m(N)), book=J(m(G), m(N), m(N2), "x_state")))
def speed():
    p = "/mnt/project-files/news_test/news_cd.parquet"; a = pd.read_parquet(p, columns=["t", "title"]); a["t"] = pd.to_datetime(a.t).dt.tz_localize(None); a = a[(a.t >= "2019-11-01") & (a.t < "2024-01-01")].sort_values("t"); U = r"\b(?:surg|soar|rall(?:y|ies)|jump|gain|approv|adopt|bullish|record high|buys|launch|partner)"; W = r"\b(?:crash|plung|drop|fall|hack|ban(?:s|ned)?\b|lawsuit|sue[sd]?\b|bearish|sell-off|slump|fraud|reject|liquidat)"; NM = dict(ETH=r"ethereum|\bether\b|\beth\b", XRP=r"\bxrp\b|ripple", BNB=r"\bbnb\b", LTC="litecoin", ADA="cardano", SOL="solana", DOGE="dogecoin", LINK="chainlink"); a = a[~a.title.str.contains(r"bitcoin|\bbtc\b", case=False, regex=True)]; R = []
    for s, n in NM.items():
        q = a[a.title.str.contains(n, case=False, regex=True)]; q = q.assign(s=q.title.str.contains(U, case=False).astype(int) - q.title.str.contains(W, case=False).astype(int)); q = q[q.s != 0]; q = q.groupby(q.t.dt.floor("2h")).head(1); _, _, c = minute_coin(s); m = ((q.t - T0).dt.total_seconds() // 60).astype(int).values + 1; k = (m > 61) & (m + 130 < len(c)); q, m = q[k], m[k]
        for dl in (0, 5, 15, 60): R.append(pd.DataFrame(dict(coin=s, dl=dl, g=100 * q.s.values * (c[m + dl + 60] / c[m + dl] - 1), ab=100 * np.abs(c[m + dl + 60] / c[m + dl] - 1), t=q.t.values)))
    R = pd.concat(R).dropna(); f = lambda q: tstat(q.g, q.t.dt.to_period("W")); k = f(R[R.dl == 0]); save("S3-SPEED", dict(by_delay={str(d): f(R[R.dl == d]) for d in (0, 5, 15, 60)}, each={s: f(q) for s, q in R[R.dl == 0].groupby("coin")}, perfect_reader=float(R[R.dl == 0].ab.mean()), equivalence=res.equivalence(k["value"], k["se"], .30), equivalence_at_futures_cost=res.equivalence(k["value"], k["se"], .10)))
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
