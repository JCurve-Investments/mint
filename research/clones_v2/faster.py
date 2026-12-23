"""V2 family 4, faster information. usage: faster.py <part> <practice|exam>, parts: laggards orders risk monthend fed"""
from v2 import *
EXAM = "ETH XRP SOL BNB DOGE".split(); TAKE, MAKE, THRU = .0006, .0002, .0001; E0, E1 = pd.Timestamp("2019-11-01"), END; N1 = int((E1 - E0).total_seconds() // 60); T0 = int(E0.value // 60e9)
def m1(s):
    d = pd.read_parquet(f"{RAW}/v2/m1_{s}.parquet"); ix = d.t.values - T0; k = (ix >= 0) & (ix < N1); d, ix = d[k], ix[k]; c = np.full(N1, np.nan); h, l, o = c.copy(), c.copy(), c.copy(); c[ix], h[ix], l[ix], o[ix] = d.c, d.h, d.l, d.o; f = pd.Series(c).ffill().values; q = np.isnan(c); h[q] = f[q]; l[q] = f[q]; o[q] = f[q]; return o, h, l, f
def jumps(c, w, k=5, lo=.003):
    """Minutes at which the last w minutes' move first passes k usual sizes (usual = last 7 days)."""
    r = np.full(len(c), np.nan); r[w:] = np.log(c[w:] / c[:-w]); s = pd.Series(r[::w] ** 2).rolling(int(10080 / w), min_periods=int(4000 / w)).mean().shift(1) ** .5; sd = np.repeat(s.values, w)[:len(c)]; J = np.flatnonzero(np.abs(r) > np.maximum(k * sd, lo)); out = []; last = -10 ** 9
    for i in J:
        if i - last >= 60: out.append(i)
        last = i if i - last >= 60 else last
    return np.array(out), r, sd
def perday(L): x = pd.DataFrame(L, columns=["i", "v"]); d = E0 + pd.to_timedelta(x.i, unit="min"); return x.v.groupby(d.dt.normalize().values if hasattr(d, "dt") else d.normalize()).mean()
def tt(L):
    if len(L) < 10: return dict(n=len(L))
    v = perday(L); return dict(n=len(L), days=len(v), mean_pct=100 * v.mean(), se=100 * v.std() / len(v) ** .5, p=float(st.ttest_1samp(v, 0, alternative="greater").pvalue), halves=[100 * v[:len(v) // 2].mean(), 100 * v[len(v) // 2:].mean()])
def laggards(stage):
    """Practice picks the share (.25/.5) and holding time (15/60/240) on Ethereum's first two years only; exam uses all coins afterwards."""
    _, _, _, b = m1("BTC"); J, r, sd = jumps(b, 5); R = {}; F_ = "out/fast_laggards_choice.json"; cut = int((pd.Timestamp("2022-01-01") - E0).total_seconds() // 60); sel = None if stage == "practice" else json.load(open(os.path.join(H_, F_)))
    A_ = {}
    for s in (["ETH"] if stage == "practice" else EXAM):
        o, h, l, c = m1(s); r5 = lambda x: np.log(x[5::5] / x[:-5:5]); y, x = pd.Series(r5(c)), pd.Series(r5(b)); be = (y.rolling(8640, min_periods=2000).cov(x) / x.rolling(8640, min_periods=2000).var()).values
        for share in ((.25, .5) if stage == "practice" else (sel["share"],)):
            for H in ((15, 60, 240) if stage == "practice" else (sel["hold"],)):
                for i in J:
                    if (i < cut) != (stage == "practice") or i + H + 10 >= N1: continue
                    bt = be[min(i // 5 - 2, len(be) - 1)]; mv = np.log(c[i] / c[i - 5]); g = np.sign(r[i])
                    if not np.isfinite(bt) or bt <= 0 or c[i - 5] == c[i - 60] or g * mv > share * bt * abs(r[i]): continue
                    p = c[i + 1]; q = c[i + 1 + H]; A_.setdefault((share, H, "market"), []).append((i, g * (q / p - 1) - 2 * TAKE)); A_.setdefault((share, H, "no cost"), []).append((i, g * (q / p - 1)))
                    fill = (l[i + 2:i + 7].min() < p * (1 - THRU)) if g > 0 else (h[i + 2:i + 7].max() > p * (1 + THRU)); 
                    if fill: A_.setdefault((share, H, "resting"), []).append((i, g * (q / p - 1) - MAKE - TAKE))
                    else: A_.setdefault((share, H, "resting, missed trades would have made"), []).append((i, g * (q / p - 1)))
    O = {" ".join(map(str, k)): tt(v) for k, v in A_.items()}
    if stage == "practice": k = max((k for k in A_ if k[2] == "resting"), key=lambda k: np.mean([v for _, v in A_[k]])); json.dump(dict(share=k[0], hold=k[1]), open(os.path.join(H_, F_), "w")); O["chosen"] = list(k)
    save(f"fast_laggards_{stage}", O)
def trendpos(c):
    """MINT-like: every 6 hours, long if price is above 30 days ago, sized by past risk, change only past a 0.1 band."""
    ix = np.arange(43200, len(c), 360); on = c[ix] > c[ix - 43200]; d = pd.Series(np.log(c[::1440])).diff(); v = (d ** 2).ewm(alpha=.06, min_periods=20).mean() ** .5; s = np.minimum(.4 / 365 ** .5 / v.values[np.maximum(ix // 1440 - 0, 0)], .85); w = np.nan_to_num(on * s); p = np.zeros(len(ix)); h = 0.
    for k in range(len(ix)):
        if abs(w[k] - h) > .1 or (w[k] == 0) != (h == 0): h = w[k]
        p[k] = h
    return ix, p
def orders(stage):
    """Cost of each change of position: market order now, against a resting order for 30 minutes and then a market order."""
    O = {}; P_ = []
    for s in (["BTC"] if stage == "practice" else EXAM):
        o, h, l, c = m1(s); ix, p = trendpos(c); dl = np.diff(p, prepend=0); K_ = [k for k in np.flatnonzero(dl) if ix[k] + 40 < N1]; L = []; size = []; fl = 0; tot = 0.
        for k in K_:
            i, g = ix[k], np.sign(dl[k]); q = c[i]; lo, hi = l[i + 1:i + 31], h[i + 1:i + 31]; f = (lo.min() < q * (1 - THRU)) if g > 0 else (hi.max() > q * (1 + THRU)); fl += f; cost = MAKE if f else g * (c[i + 30] / q - 1) + TAKE; L.append((i, TAKE - cost)); tot += abs(dl[k]) * (TAKE - cost)
        O[s] = dict(tt(L), filled=fl / len(K_), saved_per_year_pct=100 * tot / (N1 / 525600)); P_ += [(i, v) for i, v in L]
        g = np.random.default_rng(1); a = np.arange(1440, N1 - 40, 360); a = a[np.isfinite(c[a - 1])]; si = g.choice([-1, 1], len(a)); lo = np.array([l[i + 1:i + 31].min() for i in a]); hi = np.array([h[i + 1:i + 31].max() for i in a]); f = np.where(si > 0, lo < c[a] * (1 - THRU), hi > c[a] * (1 + THRU)); co = np.where(f, MAKE, si * (c[a + 30] / c[a] - 1) + TAKE); O[s]["any_moment"] = dict(filled=float(f.mean()), saving_pct=100 * float(TAKE - co.mean()), after_fill_30m_pct=100 * float((si * (c[a + 30] / c[a] - 1))[f].mean()))
    O["pooled"] = tt(P_); save(f"fast_orders_{stage}", O)
def risk(stage):
    """After a sudden move (15 min, 5 usual sizes) against a held position: half size for 24 h, 5 minutes later. Compared with the same average size held evenly."""
    O = {}; X, Yb = {}, {}
    for s in (["BTC"] if stage == "practice" else EXAM):
        _, _, _, c = m1(s); ix, p = trendpos(c); pos = np.zeros(N1); pos[ix[0]:] = np.repeat(p, 360)[:N1 - ix[0]]; J, r, _ = jumps(c, 15); cut = np.ones(N1); n = 0
        for i in J:
            if pos[i] > 0 and r[i] < 0: cut[i + 5:i + 1445] = .5; n += 1
        ret = np.r_[np.diff(c) / c[:-1], 0]; day = np.arange(N1) // 1440; tr = lambda w: np.abs(np.diff(w, prepend=0)) * TAKE; a = pos * ret - tr(pos); w = pos * cut; b = w * ret - tr(w); k = w.sum() / pos.sum(); D_ = lambda x: pd.Series(np.bincount(day, x), pd.date_range(E0, periods=day[-1] + 1)); X[s], Yb[s] = D_(a) * k, D_(b); O[s] = dict(alarms=n, average_size=k)
    es = lambda x: 100 * float(np.sort(x)[:max(1, len(x) // 50)].mean()); A_, B_ = pd.DataFrame(X).mean(axis=1), pd.DataFrame(Yb).mean(axis=1); g = np.random.default_rng(4); n = len(A_); df = []
    for _ in range(3000): i = (g.integers(0, n - 91, n // 91)[:, None] + np.arange(91)).ravel(); df.append(es(B_.values[i]) - es(A_.values[i]))
    df = np.array(df); fall = lambda x: 100 * float(F.maxdd(x.values[None])[0]); m = es(B_) - es(A_); O["pooled"] = dict(worst_2pct_days=[es(A_), es(B_)], better_by=m, se=float(df.std()), p=float((df - df.mean() >= m).mean()), per_year=[36500 * A_.mean(), 36500 * B_.mean()], worst_fall=[fall(A_), fall(B_)], cost_test=test(B_ - A_, 365)); save(f"fast_risk_{stage}", O)
def monthend(stage):
    """Shares beat bonds this month: funds that keep a fixed split must sell shares and buy bonds in the last days. And the reverse."""
    O = {}; S = ybar("v2/y_SPY").adj
    for nm, bn in (("TLT", "TLT"), ("IEF", "IEF")):
        d = pd.DataFrame(dict(s=S, b=ybar(f"v2/y_{bn}").adj)).dropna(); d = d[:"2013-12-31"] if stage == "practice" else d["2013-12-01":]; r = d.pct_change(); L = []
        for m, g in d.groupby(d.index.to_period("M")):
            if len(g) < 15: continue
            j = d.index.get_loc(g.index[0]); e = d.index.get_loc(g.index[-1]); 
            if j == 0: continue
            z = e - 4; gap = (d.s.iloc[z] / d.s.iloc[j - 1] - d.b.iloc[z] / d.b.iloc[j - 1]); q = np.sign(gap); x = q * ((d.b.iloc[e] / d.b.iloc[z]) - (d.s.iloc[e] / d.s.iloc[z])); L.append((g.index[-1], x - .0012, abs(gap)))
        x = pd.Series([a[1] for a in L], [a[0] for a in L]); w = np.array([a[2] for a in L]); big = w > np.median(w); O[nm] = dict(months=len(x), mean_pct=100 * x.mean(), se=100 * x.std() / len(x) ** .5, p=float(st.ttest_1samp(x, 0, alternative="greater").pvalue), when_gap_is_large=100 * x[big].mean(), halves=[100 * x[:len(x) // 2].mean(), 100 * x[len(x) // 2:].mean()])
    save(f"fast_monthend_{stage}", O)
def fed(stage):
    ev = [t for t in store("e_fomc_release", "hhmm_ny").index if E0 + 2 * D < t < E1]; O = {}
    for s in ("BTC", "ETH", "SOL"):
        c = m1(s)[3]; i = np.array([int((t - E0).total_seconds() // 60) for t in ev]); i = i[np.isfinite(c[i - 1445])]; x = c[i - 5] / c[i - 1445] - 1; O[s] = dict(meetings=len(x), mean_pct=100 * x.mean(), se=100 * x.std() / len(x) ** .5, all_days_pct=100 * float(np.nanmean(c[1440::1440] / c[:-1440:1440][:len(c[1440::1440])] - 1)))
    sp = ybar("v2/y_SPY"); o = [sp.index.get_indexer([t.normalize()])[0] for t in ev]; x = np.array([sp.open.iloc[k] / sp.close.iloc[k - 1] - 1 for k in o if k > 0]); O["shares, night before"] = dict(meetings=len(x), mean_pct=100 * x.mean(), se=100 * x.std() / len(x) ** .5); save("fast_fed", O)
def meetings():
    """Scheduled decision days 2000-2019 from the Fed's own yearly pages (last day of each meeting; calls and unscheduled meetings left out)."""
    import re, urllib.request
    f = f"{RAW}/v2/fomc_old.json"
    if os.path.exists(f): return pd.DatetimeIndex(json.load(open(f)))
    L = []
    for y in range(2000, 2020):
        t = urllib.request.urlopen(urllib.request.Request(f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode("utf8", "ignore")
        for h in re.findall(r"<h5[^>]*>([^<]*)</h5>", t):
            if "Meeting" not in h or "unscheduled" in h.lower(): continue
            q = re.match(r"\s*([A-Z][a-z]+)(?:/([A-Z][a-z]+))?\s+(\d+)(?:\s*-\s*(?:([A-Z][a-z]+)\s+)?(\d+))?", h); mo = q[4] or q[2] or q[1]; L.append(str(pd.Timestamp(f"{mo} {q[5] or q[3]} {y}").date()))
    json.dump(L, open(f, "w")); return pd.DatetimeIndex(L)
def fedold(stage):
    import urllib.request; M = meetings(); M = M[M < "2019-11-01"]; sp = ybar("v2/y_SPY"); L = {t: sp.open.iloc[sp.index.get_loc(t)] / sp.close.iloc[sp.index.get_loc(t) - 1] - 1 for t in M if t in sp.index}; x = pd.Series(L); al = (sp.open / sp.close.shift(1) - 1)["2000":"2019-10"]; T_ = lambda x, c: dict(meetings=len(x), mean_pct=100 * x.mean(), after_cost=100 * (x.mean() - c), se=100 * x.std() / len(x) ** .5, p=float(st.ttest_1samp(x, c, alternative="greater").pvalue), halves=[100 * x[:len(x) // 2].mean(), 100 * x[len(x) // 2:].mean()]); O = dict(per_year=len(M) / 19.83, E13a_shares=T_(x, .0006), all_nights_pct=100 * al.mean()); b = {}
    for t in M[M >= "2015-02-01"]:
        e = pd.Timestamp(f"{t.date()} 14:00", tz="America/New_York").tz_convert("UTC"); u = f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=3600&start={(e - 26 * pd.Timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M:%SZ')}&end={e.strftime('%Y-%m-%dT%H:%M:%SZ')}"; r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()); q = {k[0]: k[3] for k in r}; s = int(e.timestamp()); a, z = q.get(s - 86400), q.get(s - 3600)
        if a and z: b[t] = z / a - 1
    O["E13b_bitcoin"] = T_(pd.Series(b), .0012); save("fast_fed_old", O)
def monthold(stage):
    import urllib.request; q = {}
    for s in ("GSPC", "TNX"):
        f = f"{RAW}/v2/old_{s}.json"
        if not os.path.exists(f): open(f, "wb").write(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/%5E{s}?period1=0&period2=1027900800&interval=1d", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
        q[s] = ybar(f"v2/old_{s}").close
    d = pd.DataFrame(q).dropna(); rb = -8 * d.TNX.diff() / 100 + d.TNX.shift(1) / 25200; d["b"] = (1 + rb.fillna(0)).cumprod(); L = []
    for m, g in d.groupby(d.index.to_period("M")):
        j, e = d.index.get_loc(g.index[0]), d.index.get_loc(g.index[-1])
        if len(g) < 15 or j == 0: continue
        z = e - 4; gap = d.GSPC.iloc[z] / d.GSPC.iloc[j - 1] - d.b.iloc[z] / d.b.iloc[j - 1]; L.append((g.index[-1], np.sign(gap) * (d.b.iloc[e] / d.b.iloc[z] - d.GSPC.iloc[e] / d.GSPC.iloc[z]) - .0012))
    x = pd.Series(dict(L)); save("fast_monthend_old", dict(months=len(x), first=str(x.index[0].date()), mean_pct=100 * x.mean(), se=100 * x.std() / len(x) ** .5, p=float(st.ttest_1samp(x, 0, alternative="greater").pvalue), halves=[100 * x[:len(x) // 2].mean(), 100 * x[len(x) // 2:].mean()]))
NEW = "ADA LTC LINK TRX ETC".split()
def orders2(stage):
    """Correction: missed orders gave the saving back, so how long to wait? Bitcoin practice picks the wait, five more coins judge it."""
    F_ = os.path.join(H_, "out/fast_orders2_choice.json"); O = {}
    def run(s, W):
        o, h, l, c = m1(s); ix, p = trendpos(c); dl = np.diff(p, prepend=0); L = []; tot = 0.
        for k in np.flatnonzero(dl):
            i, g = ix[k], np.sign(dl[k])
            if i + 70 >= N1: continue
            q = c[i]; f = (l[i + 1:i + W + 1].min() < q * (1 - THRU)) if g > 0 else (h[i + 1:i + W + 1].max() > q * (1 + THRU)); cost = MAKE if f else g * (c[i + W] / q - 1) + TAKE; L.append((i, TAKE - cost)); tot += abs(dl[k]) * (TAKE - cost)
        return L, 100 * tot / (N1 / 525600)
    if stage == "practice":
        for W in (2, 5, 15, 30, 60): L, y = run("BTC", W); O[W] = dict(tt(L), saved_per_year_pct=y)
        b = max(O, key=lambda w: O[w]["mean_pct"]); json.dump(dict(wait=b), open(F_, "w")); O["chosen"] = b
    else:
        W = json.load(open(F_))["wait"]; P_ = []
        for s in NEW: L, y = run(s, W); O[s] = dict(tt(L), saved_per_year_pct=y); P_ += L
        O["pooled"] = tt(P_)
    save(f"fast_orders2_{stage}", O)
def risk2(stage):
    """Correction: the 24-hour cut protected but gave up profit. Shorter cuts, or only when the 30-day trend is weak."""
    F_ = os.path.join(H_, "out/fast_risk2_choice.json"); O = {}; ch = None if stage == "practice" else json.load(open(F_)); C_ = [(h, k) for h in (3, 6, 24) for k in ("always", "weak trend")] if stage == "practice" else [tuple(ch["choice"])] if stage == "exam" else [(24, "always")]; es = lambda x: 100 * float(np.sort(x)[:max(1, len(x) // 50)].mean()); day = np.arange(N1) // 1440; D_ = lambda x: pd.Series(np.bincount(day, x), pd.date_range(E0, periods=day[-1] + 1)); tr = lambda w: np.abs(np.diff(w, prepend=0)) * TAKE; X, Yb = {c: {} for c in C_}, {c: {} for c in C_}
    for s in (["BTC"] if stage == "practice" else NEW):
        _, _, _, c = m1(s); ix, p = trendpos(c); pos = np.zeros(N1); pos[ix[0]:] = np.repeat(p, 360)[:N1 - ix[0]]; J, r, _ = jumps(c, 15); ret = np.r_[np.diff(c) / c[:-1], 0]
        for H, kd in C_:
            cut = np.ones(N1)
            for i in J:
                if pos[i] > 0 and r[i] < 0 and (kd == "always" or c[i] < 1.1 * c[i - 43200]): cut[i + 5:i + 5 + 60 * H] = .5
            w = pos * cut; k = w.sum() / pos.sum(); X[H, kd][s], Yb[H, kd][s] = D_(pos * ret - tr(pos)) * k, D_(w * ret - tr(w))
    for q in C_:
        a, b = pd.DataFrame(X[q]).mean(axis=1), pd.DataFrame(Yb[q]).mean(axis=1); g = np.random.default_rng(4); n = len(a); df = []
        for _ in range(2000): i = (g.integers(0, n - 91, n // 91)[:, None] + np.arange(91)).ravel(); df.append(es(b.values[i]) - es(a.values[i]))
        df = np.array(df); m = es(b) - es(a); t = test(b - a, 365); O[f"{q[0]} h, {q[1]}"] = dict(worst_2pct_days=[es(a), es(b)], better_by=m, p=float((df - df.mean() >= m).mean()), cost_per_year=36500 * t["mean"], cost_se=36500 * t["se"], worst_fall=[100 * float(F.maxdd(x.values[None])[0]) for x in (a, b)], per_year=[36500 * a.mean(), 36500 * b.mean()])
    if stage == "practice": k = max(range(len(C_)), key=lambda j: list(O.values())[j]["cost_per_year"] if list(O.values())[j]["better_by"] > .05 else -99); json.dump(dict(choice=C_[k]), open(F_, "w")); O["chosen"] = list(C_[k])
    save(f"fast_risk2_{stage}", O)
if __name__ == "__main__": globals()[sys.argv[1]](sys.argv[2])
