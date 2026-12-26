"""Minutes, chart shapes, shares and the slow-drift model. usage: micro.py jumps|orders|drift|patterns|frog"""
from tl import *
from tl import _sim, ewvol
from rules import replay
from events import money, keep, pooled, ohlc, bc
MC = "ETH XRP BNB LTC ADA SOL DOGE LINK".split(); M0 = int(pd.Timestamp("2017-09-01").value // 60e9); NM = int((END - pd.Timestamp("2017-09-01")).total_seconds() // 60)
def mins(s):
    """Minute highs, lows, closes on a full grid from 1 Sept 2017; the bar at index i covers minute i, its close is known at i+1. Returns also the first index with a price."""
    d = pd.read_parquet(f"{TR}/m_{s}USDT.parquet"); i = d.t.values - M0; k = (i >= 0) & (i < NM); O = []
    for f in "hlc": x = np.full(NM, np.nan); x[i[k]] = d[f].values[k]; O.append(x)
    c = pd.Series(O[2]).ffill().values; bad = np.isnan(O[0]); O[0][bad] = c[bad]; O[1][bad] = c[bad]; return O[0], O[1], c, int(i[k].min())
def jumpz(c):
    l = np.log(c); r = np.full(NM, np.nan); r[15:] = l[15:] - l[:-15]; s = np.sqrt((pd.Series(r[15::15]) ** 2).rolling(672, min_periods=300).mean()).shift(1).values; sd = np.full(NM, np.nan); a = np.repeat(s, 15)[:NM - 15]; sd[15:15 + len(a)] = a; return r / sd
def firsts(z, th, sign=0, gap=1440):
    """First minute of each move beyond th usual sizes; the next one counts only after the holding time."""
    c = np.flatnonzero(np.abs(z) > th if sign == 0 else sign * z > th); o = []; free = 0
    for j in c:
        if j >= free: o.append(j); free = j + gap
    return np.array(o, int)
days_m = pd.date_range("2017-09-01", END - D)
def byday(x): return pd.Series(x.reshape(-1, 1440).sum(1), days_m)
def dvol(c): q = c[1439::1440]; v = ewvol(q); return np.repeat(np.r_[np.nan, v[:-1]], 1440)          # known from the day before
def jstream(c, z, th=5, lag=5, up=False, cost=1., hold=1440, rate=.001):
    J = firsts(z, th, 1 if up else 0, hold); p = np.zeros(NM); v = dvol(c); T = []
    for j in J:
        a = j + 1 + lag                                                    # the close of minute j is known at j+1
        if a + hold >= NM or not np.isfinite(v[j]): continue
        s = np.sign(z[j]); p[a:a + hold] = s * .10 / 365 ** .5 / max(v[j], .01); T.append((j, s, s * np.log(c[a + hold - 1] / c[a - 1]), v[j]))
    r = np.r_[0., np.diff(c) / c[:-1]]; r[~np.isfinite(r)] = 0; return byday(np.nan_to_num(p * r) - np.abs(np.diff(p, prepend=0)) * rate * cost), np.array(T)
def mbase():
    """MINT's average Bitcoin holding, minute by minute (four books, decided at 00, 06, 12, 18 h)."""
    p, _ = data(); H = {}
    for h in HOURS: q = p[p.index.hour == h]; x = q.values; v = ewvol(x); s = np.where(np.isfinite(v), np.minimum(.4 / (np.nan_to_num(v, nan=1.) * ann), 1.), 0.); a, _ = _sim(np.r_[0., x[1:] / x[:-1] - 1], on_btc(q).astype(float), s, np.nan_to_num(v, nan=.04), 0, 1, .0008, .02, True); H[h] = pd.Series(a, q.index), pd.Series(np.nan_to_num(v, nan=.04), q.index)
    return H
def grid(H): h = pd.DataFrame({k: v[0] for k, v in H.items()}).sort_index().ffill().fillna(0).mean(axis=1); t = np.arange(NM) // 360; g = h.reindex(pd.date_range("2017-09-01", periods=NM // 360, freq="6h"), method="ffill").values; return g[t]
def monthse(v, t): g = pd.DataFrame(dict(v=v, m=pd.DatetimeIndex(t).to_period("M"))).groupby("m").v.agg(["sum", "count"]); i = np.random.default_rng(3).integers(0, len(g), (4000, len(g))); return float(np.std(g["sum"].values[i].sum(1) / g["count"].values[i].sum(1)))
def jumps():
    h_, l_, c, _ = mins("BTC"); z = jumpz(c); M = b.mint(); S = lambda **k: jstream(c, z, **k); s, T = S(); n, w = b.add_stream(s); r = b.evaluate(n, x2=b.add_stream(S(cost=2.)[0])[0], late=b.add_stream(S(lag=1445)[0])[0], capital=w); r["stream_alone"] = dict(sharpe=b.sharpe(s)); r["neighbours"] = {f"threshold {t}": eq(b.add_stream(S(th=t)[0])[0]) for t in (4, 6)} | {"30 minutes late": eq(b.add_stream(S(lag=30)[0])[0]), "at once": eq(b.add_stream(S(lag=0)[0])[0]), "rises only": eq(b.add_stream(S(up=True)[0])[0]), "costs of .05% a side (futures)": eq(b.add_stream(S(cost=.5)[0])[0]), "no costs": eq(b.add_stream(S(cost=0.)[0])[0])}
    tm = days_m[0] + pd.to_timedelta(T[:, 0], unit="min"); r["poker"] = {k: b.expected_value(T[m, 2] - .002) for k, m in (("all", T[:, 1] != 0), ("rises", T[:, 1] > 0), ("falls", T[:, 1] < 0))}; P = []; y = T[:, 2] / T[:, 3]
    for nm, k in (("Bitcoin Sept 2017 to Sept 2019 (not in the old study)", tm < "2019-10-01"), ("Bitcoin Oct 2019 to June 2025", tm >= "2019-10-01")): P.append(dict(name=nm, value=float(y[k].mean()), se=monthse(y[k], tm[k]), n=int(k.sum())))
    J2 = {}; held = grid(mbase()); JC = {}
    for s_ in MC:
        _, _, c2, a = mins(s_); z2 = jumpz(c2); _, t = jstream(c2, z2); y = t[:, 2] / t[:, 3]; u = days_m[0] + pd.to_timedelta(t[:, 0], unit="min"); P.append(dict(name=s_, value=float(y.mean()), se=monthse(y, u), n=len(y), up=float(y[t[:, 1] > 0].mean()), down=float(y[t[:, 1] < 0].mean()))); J2[s_] = pd.Series(y, u)
        q = c2[1439::1440]; on = np.r_[np.zeros(31, bool), q[30:-1] > q[:-31]]; v = np.r_[np.nan, ewvol(q)[:-1]]; j = firsts(z2, 5, -1); j = j[(j + 1446 < NM)]; dj = j // 1440; k = on[dj] & np.isfinite(v[dj]); j, dj = j[k], dj[k]; a1 = np.log(c2[j + 1445] / c2[j + 5]) / v[dj]; al = np.r_[np.nan, np.diff(np.log(q))] / v; al = al[on & np.isfinite(al)]; JC[s_] = dict(name=s_, value=float(al.mean() - a1.mean()), se=float(np.hypot(monthse(a1, days_m[dj]), al.std() / len(al) ** .5)), n=len(a1))
    X = pd.concat(J2.values()); se = monthse(X.values, X.index); m0, s0, _ = pooled(P[:2]); wt = np.array([1 / s0 ** 2, 1 / se ** 2]); m = float((wt * [m0, X.mean()]).sum() / wt.sum()); se = float(wt.sum() ** -.5); act = float((np.abs(np.sign(S()[0])) > 0).mean())
    keep("JUMPS", r, n, dict(measure="result of 24 h in the direction of the jump, before costs, in daily volatilities; Bitcoin and eight coins pooled, coins in the same month kept together (Bitcoin and coins still move together, so the error is somewhat too small)", improvement=m, se=se, p=float(b.st.norm.sf(m / se)), n=len(X) + len(T), periods=P), b.lab_clue("direction", "btc", 1, 1, active=max(act, .05), link_measured=float(m0 * act ** .5)))
    # V2-JUMPCUT
    ret = np.r_[0., np.diff(c) / c[:-1]]; ret[~np.isfinite(ret)] = 0; held = np.r_[0., held[:-1]]
    def cut(th=5, hrs=24, lag=5, cost=1.):
        k = np.ones(NM); nn = 0; ev = []
        for j in firsts(z, th, -1, 60):
            if held[j] > 0: k[j + 1 + lag:j + 1 + lag + hrs * 60] = .5; ev.append(j)
        w = held * (k - 1); d = byday(w * ret) - byday(np.abs(np.diff(w, prepend=0)) * .001 * cost); return d, w, ev
    ac = lambda d: M.best["2017-09-01":] + .5 * d.reindex(M.index).fillna(0)["2017-09-01":]; d, w, ev = cut(); n = ac(d); kk = w.sum() / held.sum(); tw = ac(byday(held * kk * ret)); r = b.evaluate(n, tw, x2=ac(cut(cost=2.)[0]), late=ac(cut(lag=1445)[0]), capital=0.); r["alarms"] = len(ev); r["holding_against_mint"] = float(1 + kk); r["neighbours"] = {"6 h": eq(ac(cut(hrs=6)[0])), "threshold 4": eq(ac(cut(4)[0])), "threshold 6": eq(ac(cut(6)[0])), "no costs": eq(ac(cut(cost=0.)[0]))}; e = np.array([np.log(c[min(j + 1445, NM - 1)] / c[j + 5]) for j in firsts(z, 5, -1) if held[j] > 0]); r["poker"] = dict(b.expected_value(e), note="Bitcoin's next 24 h after the alarm while MINT held it, before costs"); q = c[1439::1440]; v = np.r_[np.nan, ewvol(q)[:-1]]; j = np.array([j for j in firsts(z, 5, -1) if held[j] > 0 and j + 1446 < NM]); a1 = np.log(c[j + 1445] / c[j + 5]) / v[j // 1440]; hd = held[720::1440] > 0; al = (np.r_[np.nan, np.diff(np.log(q))] / v)[hd]; al = al[np.isfinite(al)]; P = [dict(name="Bitcoin (MINT's own holding)", value=float(al.mean() - a1.mean()), se=float(np.hypot(monthse(a1, days_m[j // 1440]), al.std() / len(al) ** .5)), n=len(a1))] + list(JC.values()); m, se, p = pooled(P); se = max(se, float(np.std([q["value"] for q in P]) / len(P) ** .5), P[0]["se"] / 2); keep("V2-JUMPCUT", r, n, dict(measure="how much worse the 24 h after a sudden fall are than an ordinary held day, in daily volatilities (above 0 = cutting is right); pooled, error not below half of Bitcoin's own because coins move together", improvement=m, se=se, p=float(b.st.norm.sf(m / se)), n=sum(q["n"] for q in P), periods=P), b.lab_clue("derisk", "btc", 1, 1, active=.08, link_measured=float(m * (.08 * .92) ** .5)), dict())
def orders():
    TH = .0001
    def run(h_, l_, c, H, wait=30, save=.0002, start=0, first=0):
        """Money against an order at once, as a share of the half's money, by order: (minute, amount, saved, filled, drift)."""
        O = []
        for h, (a, _) in H.items():
            d = a.diff().fillna(a.iloc[0]); d = d[d != 0]
            for t, x in d.items():
                i = int(t.value // 60e9) - M0
                if i - 1 < first or i + start + wait >= NM: continue
                p0 = c[i - 1]; pr = c[i - 1 + start]; g = np.sign(x); f = l_[i + start:i + start + wait].min() < pr * (1 - TH) if g > 0 else h_[i + start:i + start + wait].max() > pr * (1 + TH); e = pr if f else c[i + start + wait - 1]; O.append((i, abs(x), -g * (e / p0 - 1) + (save if f else 0.), f, -g * (c[i + start + wait - 1] / p0 - 1)))
        return pd.DataFrame(O, columns=["i", "x", "s", "f", "drift"])
    h_, l_, c, _ = mins("BTC"); H = mbase(); M = b.mint().best["2017-09-01":]; ac = lambda o: M + .5 * (o.x * o.s / 4).groupby(days_m[o.i.values // 1440]).sum().reindex(M.index).fillna(0); R_ = lambda *a, **k: run(h_, l_, c, H, *a, **k); o = R_(); n = ac(o); r = b.evaluate(n, x2=ac(R_(save=0.)), late=ac(R_(start=5)), capital=0., extra=dict(orders=len(o), orders_a_year=len(o) / 7.83, filled=float(o.f.mean()), saved_a_order_pct=100 * float(o.s.mean()), saved_a_order_se_pct=100 * float(o.s.std() / len(o) ** .5), note="x2cost here = no saving from resting; late = the order goes in 5 minutes later")); r["neighbours"] = {"5 minutes": eq(ac(R_(5))), "60 minutes": eq(ac(R_(60))), "saving .03% (Kraken)": eq(ac(R_(save=.0003)))}; r["poker"] = b.expected_value(o.s); P = [dict(name="Bitcoin, MINT's own orders", value=100 * float(o.s.mean()), se=100 * float(o.s.std() / len(o) ** .5), n=len(o), filled=float(o.f.mean()))]
    for s in MC:
        h2, l2, c2, a = mins(s); q = pd.Series(c2, pd.date_range("2017-09-01", periods=NM, freq="min") + pd.Timedelta(minutes=1)); q = q[q.index.minute == 0]; q = q[q.index.hour % 6 == 0].dropna(); K = {}
        for h in HOURS: u = q[q.index.hour == h]; K[h] = pd.Series(_sim(u.pct_change().fillna(0).values, on_btc(u).astype(float), np.minimum(.4 / (np.maximum(np.nan_to_num(ewvol(u.values), nan=1.), .01) * ann), 1.), np.nan_to_num(ewvol(u.values), nan=.04), 0, 1, .0008, .02, True)[0], u.index), None
        w = run(h2, l2, c2, K, first=a + 1440); P.append(dict(name=s, value=100 * float(w.s.mean()), se=100 * float(w.s.std() / len(w) ** .5), n=len(w), filled=float(w.f.mean())))
    m, se, p = pooled(P); g = np.random.default_rng(5); L = {}
    for nm, sg, dr in (("noise", .0008, 0.), ("wild", .0012, 0.), ("trending", .0008, .03), ("reverting", .0008, -.03)):
        e = g.standard_t(4, (8000, 1800)) / 2 ** .5 * sg / 60 ** .5; w = np.zeros(8000)       # one step a second; a minute grid made fills look too costly
        for k in range(1800): e[:, k] += dr / 60 * w; w += e[:, k]
        x = np.cumsum(e, 1); f = x.min(1) < -TH; sv = np.where(f, .0002, -x[:, -1]); L[nm] = dict(gain=round(100 * .5 * float(sv.mean()) * float(o.x.sum() / 4 / 7.83), 3), se=round(100 * .5 * float(sv.std() / 8000 ** .5) * float(o.x.sum() / 4 / 7.83), 3), worlds_better=round(float((sv > 0).mean()), 2))
    keep("ORDERS-PATIENT", r, n, dict(measure="saving of each order, % of its size, against buying or selling at once", improvement=m, se=se, p=p, n=sum(q["n"] for q in P), periods=P), dict(mode="orders", asset="btc", worlds=8000, seed=5, maker="8,000 made-up half hours, second by second, one buy order each; points a year at MINT's own turnover", results=L))
# ------------------------------------------------------------------ slow drift
def drift():
    from numba import njit as nj
    AG = [.8, .9, .95, .97, .98, .99, .995]; QG = [.0005, .001, .0025, .005, .01, .02, .05, .1]; GR = [(a, q) for a in AG for q in QG]
    def zof(c): r = np.log(c).diff(); v = np.sqrt((r ** 2).ewm(halflife=20, min_periods=30).mean()).shift(1); return (r / v).clip(-4, 4), v
    def kal(z, a, sg, m, s2):
        T_, N = z.shape; pv = sg * s2; R = (1 - sg) * s2; W = pv * (1 - a * a); d = np.zeros(N); P = np.full(N, pv); F_ = np.zeros((T_, N)); ll = np.zeros(T_)
        for t in range(T_):                                                 # F_[t] is the forecast for day t from days before t
            d = a * d; P = a * a * P + W; F_[t] = m + d; k = np.isfinite(z[t]); S = P + R; e = np.where(k, z[t] - m - d, 0.); ll[t] = -.5 * (np.log(S) + e * e / S)[k].sum(); K = np.where(k, P / S, 0); d = d + K * e; P = P * (1 - K)
        return F_, ll
    C_ = {s: pd.Series(mins(s)[2][1439::1440], days_m).dropna() for s in MC}; Z = pd.DataFrame({k: zof(c)[0] for k, c in C_.items()}).reindex(days_m); X = Z.values; Y0 = 2019; mu0 = np.nanmean(X[days_m < "2019-01-01"]); LL = {g: kal(X, *g, mu0, 1.)[1] for g in GR}; PR = {}
    for y in range(Y0, 2026): k = days_m < f"{y}-01-01"; a, sg = max(GR, key=lambda g: LL[g][k].sum()); PR[y] = dict(a=a, drift_share=sg, mean=float(np.nanmean(X[k])), var=float(np.nanvar(X[k])), coin_days=int(np.isfinite(X[k]).sum()))
    def fcst(q):
        z, v = zof(q); fc = np.full(len(q), np.nan); yr = q.index.year
        for y, p in PR.items(): a = p["a"]; F_ = kal(np.r_[z.values, np.nan][:, None], a, p["drift_share"], p["mean"], p["var"])[0][:, 0]; k = np.flatnonzero(yr == y); fc[k] = F_[k + 1]
        return fc, v.shift(-1).ffill().values
    def rule(q, h=0, tilt=False, on0=None):
        fc, vv = fcst(q); base = on_btc(q).astype(float) if on0 is None else on0; o = base.copy(); on = 0.; yr = q.index.year
        for i in range(len(q)):
            if np.isfinite(fc[i]): p = PR[yr[i]]; hz = min(1 / (1 - p["a"]), 30); tot = fc[i] * hz * vv[i]; on = 1. if tot > .002 else 0. if tot < 0 else on; o[i] = on if not tilt else base[i] * (1.25 if on else .75)
        return o
    r, n = judge(lambda q, h: rule(q), None, start="2019-01-01"); r["fitted"] = PR; t = account(lambda q, h: rule(q, tilt=True), None)[0]; r["neighbours"] = {"as a size tilt on the trend (.75 or 1.25)": eq(t, start="2019-01-01")}; r["poker"] = replay(lambda q, h: rule(q), None); q = pd.Series(np.exp(np.log1p(b.rets().btc.fillna(0)).cumsum())); P = []
    for nm, c in [("Bitcoin", q)] + list(C_.items()): fc, vv = fcst(c); y = np.log(c).diff().shift(-1).values / vv; k = np.isfinite(fc) & np.isfinite(y); e = b.link(fc[k], y[k]); P.append(dict(name=nm + " 2019-2025", value=e["link"], se=e["se"], n=e["n"]))
    m, se, p = pooled(P); se = max(se, P[0]["se"] / 2); L = lab(lambda c, on: rule(pd.Series(c.values, pd.DatetimeIndex([pd.Timestamp("2024-06-01")] * len(c))), on0=on.astype(float)), "btc", 40); keep("SLOW-DRIFT", r, n, dict(measure="rank link of the drift forecast with the next day; coins move together, so the error is not taken below half of Bitcoin's own", link=m, se=se, p=float(b.st.norm.sf(m / se)), n=sum(q["n"] for q in P), periods=P), L, {"position sizing": r["neighbours"]["as a size tilt on the trend (.75 or 1.25)"]["eq_pp"]})
# ------------------------------------------------------------------ chart shapes
sys.path.append("/home/user/wt/2rwvad/research/tech1/patterns")
def yahoo():
    y = pd.read_parquet(f"{b.RAW}/tech1/yahoo.parquet"); y = y[y.date < END]; f = y.adj / y.c
    for k in "ohlc": y[k] = y[k] * f
    return y
def shapes(d, crypto=False):
    """As TECH-1's panel: spikes that reverse removed, shapes and breaks from closes up to the day only."""
    from detect import detect
    d = d[d.c > 0].drop_duplicates("date").sort_values("date").reset_index(drop=True); lr = np.log(d.c).diff(); s = lr.rolling(60, min_periods=20).std().shift(1); bad = (lr.abs() > 8 * s) & (lr.shift(-1) * lr < 0) & (lr.shift(-1).abs() > .5 * lr.abs()) & (lr.abs() > .05); d = d[~bad].reset_index(drop=True); c = np.log(d.c.values); r = np.r_[np.nan, np.diff(c)]
    if len(d) < 300 or (np.abs(r) < 1e-9).mean() > .2: return None
    hi, lo = np.log(np.maximum(d.h.values, d.c.values)), np.log(np.where(d.l > 0, np.minimum(d.l.values, d.c.values), d.c.values)); hi, lo = np.fmax(hi, c), np.fmin(lo, c); far = hi - lo > .5; hi, lo = np.where(far, c, hi), np.where(far, c, lo); v = np.maximum(np.sqrt((pd.Series(r) ** 2).ewm(halflife=30, min_periods=30).mean()).values, 1e-3); return pd.Series(c, pd.DatetimeIndex(d.date).astype("datetime64[ns]")), pd.Series(v, pd.DatetimeIndex(d.date).astype("datetime64[ns]")), detect(hi, lo, c)
def patterns():
    y = yahoo(); y = y[y.kind.isin(["share", "other"])]; S, info = {}, {}
    for (m, k, ro), d in y.groupby(["m", "kind", "role"]):
        x = shapes(d)
        if x is not None: S[m] = x; info[m] = (k, ro)
    print("markets", len(S)); U = {}                                       # daily moves in volatility units, sizes known the day before
    for g in ("share", "other"): U[g] = pd.DataFrame({m: (S[m][0].diff() / S[m][1].shift(1)).clip(-8, 8) for m in S if info[m][0] == g}).sort_index()
    avg = {g: u.mean(axis=1) for g, u in U.items()}
    def build(H=10, hedge=True, cost=1., late=0, pats=(7,)):
        o = 0.; cs = 0.; T = []
        for m, (c, v, E) in S.items():
            e = E[np.isin(E[:, 0], pats) & (E[:, 4] == 1) & (E[:, 12] == 1)]
            if not len(e): continue
            t = e[:, 3].astype(int); dr = e[:, 1]; g = info[m][0]; fe = .0005 if g == "share" else fee(m); n = len(c); p = np.zeros(n); u = (c.diff() / v.shift(1)).clip(-8, 8).fillna(0).values; a = avg[g].reindex(c.index).values; cu, ca = np.cumsum(u), np.cumsum(np.nan_to_num(a))
            for q, s in zip(t, dr):
                x = q + 1 + late                                             # bought at this close
                if x + 1 >= n: continue
                z = min(x + H, n - 1); p[x + 1:z + 1] += s; k = s * (cu[z] - cu[x]) / H ** .5; k2 = s * (cu[z] - cu[x] - ca[z] + ca[x]) / H ** .5; T.append((m, c.index[q], k2, k, 2 * fe * (2 if hedge else 1) / (v.values[q] * H ** .5)))
            pf = p * (u - (np.nan_to_num(a) if hedge else 0)); ct = np.abs(np.diff(p, prepend=0)) * fe * (2 if hedge else 1) * cost / v.values; o = pd.Series(pf - ct, c.index).add(o, fill_value=0) if not np.isscalar(o) else pd.Series(pf - ct, c.index)
        return o.sort_index(), pd.DataFrame(T, columns=["m", "t", "hedged", "plain", "cost"])
    ix = b.mint().index; st_ = lambda x: x.reindex(pd.date_range("2014-01-01", END - D)).fillna(0) * .01; F_ = lambda **k: b.add_stream(st_(build(**k)[0]))
    s, T = build(); n, w = F_(); r = b.evaluate(n, x2=F_(cost=2.)[0], late=F_(late=1)[0], capital=w); r["stream_alone"] = dict(sharpe_2015_on=b.sharpe(s["2015-07-20":], 252), sharpe_before_2015=b.sharpe(s[:"2014-12-31"], 252)); r["neighbours"] = {"5 sessions": eq(F_(H=5)[0]), "20 sessions": eq(F_(H=20)[0]), "without the hedge": eq(F_(hedge=False)[0])}; T["ro"] = T.m.map(lambda m: info[m][1]); T["net"] = T.hedged - T.cost; r["poker"] = dict(b.expected_value(T.net.values / 100), note="one trade, in units of its 10-day volatility (shown as if % of 1), after costs and hedge"); P = []
    def sg(T, nm): k = T; return dict(name=nm, value=float(k.hedged.mean()), se=monthse(k.hedged.values, k.t), n=len(k), after_costs=float(k.net.mean()), unhedged=float(k.plain.mean()))
    e = T.t >= "2015"; P = [sg(T[(T.ro == "e") & ~e], "exam markets before 2015 (never scored before)"), sg(T[(T.ro == "p") & ~e], "practice markets before 2015"), sg(T[(T.ro == "p") & e], "practice markets 2015-2025 (never scored before)"), sg(T[(T.ro == "e") & e], "exam markets 2015-2025 (the old result)")]; hd = P[0]; print(json.dumps(b.clean(P))); act = .5
    r["all_16_shapes"] = sg(build(pats=tuple(range(16)))[1].assign(net=lambda d: d.hedged - d.cost), "all 16"); keep("PATTERNS-SINGLE", r, n, dict(measure="10 sessions after a falling wedge breaks upwards, minus the group average, in 10-day volatility units, before costs. Headline = exam markets before 2015, which no study had scored", improvement=hd["value"], se=hd["se"], p=float(b.st.norm.sf(hd["value"] / hd["se"])), n=hd["n"], periods=P), b.lab_clue("direction", "btc", 10, 5, active=.1, markets=12, link_measured=float(hd["value"] * .1 ** .5)))
    # TECH-ACCOUNT
    a = ohlc(); q = a.copy(); q.index = q.index - pd.Timedelta(hours=1); g = q.groupby(q.index.normalize()); B = pd.DataFrame(dict(date=g.c.last().index, h=g.h.max().values, l=g.l.min().values, c=g.c.last().values)); y = yahoo(); G = y[y.m == "GLD"]; W = {}
    for nm, d in (("btc", B), ("gold", G)): W[nm] = shapes(d)
    M = b.mint()
    def leg(nm, H=10, cost=1., late=0):
        c, v, E = W[nm]; e = E[(E[:, 0] < 16) & (E[:, 4] == 1) & (E[:, 12] == 1)]; w = np.zeros(len(c)); T_ = []
        for t, s in zip(e[:, 3].astype(int), e[:, 1]):
            w[t:t + H] += s; x = t + (0 if nm == "btc" else 1)
            if x + H < len(c) and c.index[t] >= pd.Timestamp("2015-07-20"): T_.append((c.index[t], s * (c.values[x + H] - c.values[x]), v.values[t] * H ** .5))
        tv, ppy, ct = (.4, 365, .001) if nm == "btc" else (.12, 252, .0005); w = pd.Series(.25 * np.clip(w, -2, 2) * np.minimum(tv / (v.values * ppy ** .5), 1.), c.index); lg = (1 if nm == "btc" else 2) + late; return (w.shift(lg).fillna(0) * np.expm1(c.diff()).fillna(0) - ct * cost * w.shift(lg - 1).diff().abs().fillna(0)).reindex(M.index).fillna(0), pd.DataFrame(T_, columns=["t", "r", "s"])
    ac = lambda **k: M.best + .5 * leg("btc", **k)[0] + .5 * leg("gold", **k)[0]; n = ac(); r = b.evaluate(n, x2=ac(cost=2.), late=ac(late=1), capital=.25); r["neighbours"] = {f"{H} sessions": eq(ac(H=H)) for H in (5, 20)}; r["by_half"] = dict(bitcoin=eq(M.best + .5 * leg("btc")[0]), gold=eq(M.best + .5 * leg("gold")[0])); r["poker"] = {k: b.expected_value(leg(k)[1].r.values - c) for k, c in (("btc", .002), ("gold", .001))}; P = []
    for k, nm in (("btc", "Bitcoin 2015-2025"), ("gold", "gold 2015-2025")): t = leg(k)[1]; z = (t.r / t.s).values; P.append(dict(name=nm, value=float(z.mean()), se=monthse(z, t.t), n=len(z)))
    A = build(pats=tuple(range(16)), hedge=False)[1]; A["ro"] = A.m.map(lambda m: info[m][1]); A["net"] = A.plain - A.cost
    for ro, w_ in (("p", "practice"), ("e", "exam")):
        for k, nm in ((A.t < "2015", "before 2015"), (A.t >= "2015", "2015-2025")): t = A[(A.ro == ro) & k]; P.append(dict(name=f"{w_} markets {nm}", value=float(t.plain.mean()), se=monthse(t.plain.values, t.t), n=len(t), after_costs=float(t.net.mean()), against_group=float(t.hedged.mean())))
    m, se, p = pooled(P[:2]); keep("TECH-ACCOUNT", r, n, dict(measure="10 sessions after any of 16 shapes breaks its line, in the direction of the break, in volatility units before costs; headline = Bitcoin and gold", improvement=m, se=se, p=p, n=P[0]["n"] + P[1]["n"], periods=P), b.lab_clue("direction", "btc", 10, 5, active=.3, link_measured=float(m * .3 ** .5)))
# ------------------------------------------------------------------ frog in the pan
def frog():
    y = yahoo(); y = y[y.kind == "share"]; C_ = y.pivot_table(index="date", columns="m", values="c").sort_index(); C_.index = C_.index.astype("datetime64[ns]"); R = C_.pct_change(fill_method=None).clip(-.5, .5); print("shares", C_.shape); me = pd.Series(C_.index, C_.index).groupby(C_.index.to_period("M")).last()
    up, dn = (R > 0).astype(float).where(R.notna()), (R < 0).astype(float).where(R.notna())
    def run(L=252, legs="both", cost=1., late=0, old=False):
        ret = C_.shift(21) / C_.shift(L) - 1; k = L - 21; ID = np.sign(ret) * ((dn.rolling(k).mean() - up.rolling(k).mean()).shift(21)); W = pd.DataFrame(np.nan, C_.index, C_.columns); IC = []
        for d in me.values:
            r, i = ret.loc[d].dropna(), ID.loc[d]; r = r[C_.loc[d].reindex(r.index).notna()]
            if len(r) < 60: continue
            t = r.rank(pct=True); w = pd.Series(0., C_.columns)
            if old: hi = t.index[t > 2 / 3]; lo = t.index[t <= 1 / 3]; m = i[r.index].median(); w[[x for x in hi if i[x] <= m]] = 1.; w[[x for x in lo if i[x] <= m]] = -1.
            else:
                for sgn, K in ((1, t.index[t > 2 / 3]), (-1, t.index[t <= 1 / 3])):
                    if legs == "winners" and sgn < 0: continue
                    q = i[K].rank(pct=True, method="first"); sm, ju = q.index[q <= 1 / 3], q.index[q > 2 / 3]; w[sm] += sgn; w[ju] -= sgn
            a, z = w[w > 0].sum(), -w[w < 0].sum(); w = w.where(w <= 0, w / a) if a > 0 else w; w = w.where(w >= 0, w / z) if z > 0 else w; W.loc[d] = w
        W = W.ffill().shift(1 + late).fillna(0)                              # traded at the next close
        s = (W.shift(1) * R).sum(axis=1) - W.diff().abs().sum(axis=1) * .0005 * cost; return s[W.abs().sum(axis=1) > 0]
    s = run(); ad = lambda x: b.add_stream(x.reindex(pd.date_range("2014-01-01", END - D)).fillna(0)); n, w = ad(s); r = b.evaluate(n, x2=ad(run(cost=2.))[0], late=ad(run(late=21))[0], capital=w); r["late_note"] = "late = one month later"; r["stream_alone"] = dict(sharpe_2015_on=b.sharpe(s["2015-07-20":], 252), sharpe_1987_2014=b.sharpe(s[:"2014-12-31"], 252), per_year_pct_2015_on=25200 * float(s["2015-07-20":].mean())); r["neighbours"] = {"6-month formation": eq(ad(run(126))[0]), "winners only": eq(ad(run(legs="winners"))[0]), "the old use (smooth winners against smooth losers)": eq(ad(run(old=True))[0])}; mo = s.resample("MS").sum(); r["poker"] = dict(b.expected_value(mo["2015-08":].values), note="months of the long-short basket"); P = []
    for a, z in (("1987", "1999"), ("2000", "2014"), ("2015", "2025")): x = mo[a:z]; P.append(dict(name=f"{a}-{z}", value=1200 * float(x.mean()), se=1200 * float(x.std() / len(x) ** .5), n=len(x), sharpe=float(x.mean() / x.std() * 12 ** .5)))
    m, se, p = pooled(P); sh = float(mo.mean() / mo.std() * 12 ** .5); keep("Q5-FROG", r, n, dict(measure="return of the long-short basket after costs, points a year at one dollar long and one short", improvement=m, se=se, p=p, n=len(mo), periods=P, sharpe=sh), b.lab_clue("direction", "gold", 21, 10, markets=1, link_measured=float(sh / 252 ** .5)))
if __name__ == "__main__": globals()[sys.argv[1]]()
