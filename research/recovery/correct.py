"""RECOVERY-1 step 2: the registered corrections (PREREG_RECOVERY1.md). usage: correct.py r1|r2|r3|r5|r6|r7|r8"""
import glob, os, sys, urllib.request, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "eight"))
import lib, run as R
from lib import *
HERE = os.path.dirname(os.path.abspath(__file__))
def save(n, r): json.dump(r, open(f"{HERE}/out/{n}.json", "w"), indent=1, default=lambda o: round(float(o), 5)); print("##", n, json.dumps(r, default=lambda o: round(float(o), 4)), flush=True)


def r1():
    from sklearn.linear_model import LogisticRegression
    _, A, _, B = scores(); X = pd.concat([A, B], axis=1); c = kl("spot").c; l = np.log(c); sd = l.diff().rolling(24 * 30).std() * 24 ** .5; E = []
    for d in (5, 10, 20):
        hi = l > l.shift(1).rolling(24 * d).max(); ev = np.flatnonzero(hi.values); last = -10 ** 9; end = -1; h = 12 * d
        for i in ev:
            if i - last >= h and i >= end and i + h < len(l) and l.index[i] >= pd.Timestamp("2019-06-01"): E.append((l.index[i], d, float(np.clip((l.iloc[i + h] - l.iloc[i]) / (sd.iloc[i] * (d / 2) ** .5), -5, 5)))); end = i + h
            last = i
    e = pd.DataFrame(E, columns=["t", "d", "y"]).dropna().sort_values("t").reset_index(drop=True); F_ = X.reindex(e.t).reset_index(drop=True); known = F_.notna().sum(axis=1); F_ = F_.fillna(0); a, b, q, x = F_["skew level"], F_["spot buying"], F_["open interest growth (-)"], F_["liquidations (-)"]; F_["p1"], F_["p2"], F_["p3"], F_["p4"] = a * b, b * q, x * q, F_["exchange inflow (-)"] * b
    e = e[known >= 3]; M = F_.loc[e.index].values; y = e.y.values; yr = e.t.dt.year.values; P = np.full(len(e), np.nan); s1 = M.std(0) + 1e-9
    for k in np.unique(yr):
        te = yr == k; lo, hi = e.t[te].min() - 20 * D, e.t[te].max() + 20 * D; tr = ~((e.t >= lo) & (e.t <= hi)).values; mu, sg = M[tr].mean(0), M[tr].std(0) + 1e-9; m = LogisticRegression(C=.1, max_iter=1000).fit((M[tr] - mu) / sg, y[tr] > 0); P[te] = m.decision_function((M[te] - mu) / sg) - np.mean(m.decision_function((M[tr] - mu) / sg))
    r = rank_stats(P, y, e.t.dt.strftime("%Y%m").values, e.t.values); r["by_window_n"] = e.d.value_counts().to_dict(); r["kept_going_pct"] = 100 * (y > 0).mean(); r["auc"] = float(st.mannwhitneyu(P[y > 0], P[y <= 0]).statistic / ((y > 0).sum() * (y <= 0).sum())); A0 = scores()[0]; z = A0.reindex(e.t).values; k = np.isfinite(z); r["eight1_poker_score_on_true_breakouts_rho"] = float(st.spearmanr(z[k], y[k])[0]); save("R1", r)


def coin1h(c):
    L = []
    for f in sorted(glob.glob(f"{RAW}/coins/{c}/*.zip")):
        z = zipfile.ZipFile(f); a = pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str, usecols=[0, 4]); L.append(a[a[0].str.isdigit()].astype(float))
    a = pd.concat(L); t = np.where(a[0] > 1e14, a[0] / 1000, a[0]); s = pd.Series(a[4].values, pd.to_datetime(t, unit="ms") + pd.Timedelta(hours=1)); s = s[~s.index.duplicated()].sort_index(); return s.reindex(pd.date_range(s.index[0], END, freq="h")).ffill(limit=6)
def r2():
    k = pd.read_csv(f"{RAW}/kraken_coins.csv"); k.t = pd.to_datetime(k.t, unit="s") + pd.Timedelta(hours=1); E = []
    for c in sorted(k.coin.unique()):
        l = np.log(coin1h(c)); r = l.diff(); sd = r.rolling(24 * 30).std() * 24 ** .5; m = (l - l.shift(24)) / sd.shift(24); fw = (l.shift(-24) - l) / sd.shift(24); q = k[k.coin == c].set_index("t").v.sort_index(); usd = q * np.exp(l.reindex(q.index)); L24 = np.log(usd.rolling("24h").sum() + 1); x = (L24 - L24.shift(24).rolling("30D").mean()).reindex(l.index); last = pd.Timestamp("2022-04-23")
        for t in l.index[(m.abs() > 2.5) & x.notna() & fw.notna()]:
            if t >= last: E.append((c, t, np.sign(m[t]), abs(m[t]), x[t], np.clip(np.sign(m[t]) * fw[t], -5, 5), np.sign(m[t]) * (l[t + D] - l[t]))); last = t + D
    e = pd.DataFrame(E, columns=["c", "t", "s", "m", "x", "y", "ret"]); e["x"] = e.groupby("c").x.transform(lambda v: (v - v.mean()) / v.std()); w = e.t.dt.to_period("W").astype(str).values; X = np.c_[np.ones(len(e)), e.x, e.m]; y = e.y.values
    def ols(i): return np.linalg.lstsq(X[i], y[i], rcond=None)[0][1]
    W = {v: np.flatnonzero(w == v) for v in set(w)}; K = sorted(W); g = np.random.default_rng(95); bs = np.array([ols(np.concatenate([W[K[j]] for j in g.integers(0, len(K), len(K))])) for _ in range(5000)]); b = ols(slice(None)); o = np.argsort(e.t.values); h = len(o) // 2; hi = (e.x > e.groupby("c").x.transform("median")).values; net = 100 * (np.exp(e.ret.values) - 1) - .3
    f = lambda i: [net[i].mean(), np.std([net[np.concatenate([np.intersect1d(W[K[j]], np.flatnonzero(i)) for j in g.integers(0, len(K), len(K))]).astype(int)].mean() for _ in range(500)])]
    save("R2", dict(n=len(e), weeks=len(K), slope=b, se=bs.std(), p=float((bs - bs.mean() >= b).mean()), smallest_visible=2.49 * bs.std(), halves=[ols(o[:h]), ols(o[h:])], follow_high_liq_net_pct_per_trade_and_se=f(hi), follow_low_liq=f(~hi), by_coin={c: ols(np.flatnonzero(e.c == c)) for c in e.c.unique()}, up_moves_slope=ols(np.flatnonzero(e.s > 0)), down_moves_slope=ols(np.flatnonzero(e.s < 0))))


def behind(px, on):
    """1 while the trend is on, 0.5 while price is below the close at which the trade began. px, on: [coins, days]."""
    o = np.zeros(px.shape); p0 = np.full(len(px), np.nan); was = np.zeros(len(px), bool)
    for i in range(px.shape[1]): new = on[:, i] & ~was; p0 = np.where(new, px[:, i], p0); o[:, i] = on[:, i] * np.where(px[:, i] < p0, .5, 1.); was = on[:, i]
    return o
def r3():
    A = pd.read_parquet(f"{RAW}/allcoins/coins.parquet"); assert A.date.max() < END; A = A.sort_values(["s", "date"]); k = (A.groupby("s").date.diff().dt.days >= 3).groupby(A.s).cumsum(); A["s"] = A.s + k.map(lambda i: f"#{i}" if i else ""); Q = A.pivot(index="date", columns="s", values="qv"); C = A.pivot(index="date", columns="s", values="c"); full = pd.date_range(C.index[0], "2025-06-30"); C, Q = C.reindex(full), Q.reindex(full); med = Q.rolling(90, min_periods=90).median(); age = Q.notna().cumsum(); days = pd.date_range("2018-01-01", "2025-06-30"); W = pd.DataFrame(0., days, C.columns)
    for m in pd.date_range("2018-01-01", "2025-06-01", freq="MS"): y = m - D; v = med.loc[y].where((age.loc[y] >= 200) & Q.loc[y].notna()).dropna().nlargest(30); W.loc[(days >= m) & (days < m + pd.offsets.MonthBegin(1)), v.index] = 1 / max(len(v), 1)
    u = W.columns[(W > 0).any()]; W = W[u]; C = C[u]; dec = C.notna().values.T; px = C.ffill().values.T; T = px.shape[1]; on = np.zeros(px.shape, bool); on[:, 30:] = px[:, 30:] > px[:, :-30]; f = behind(px, on); old = F.CFG["btc"]["fee"]; F.CFG["btc"]["fee"] = .0015
    def go(s, cm):
        V.signal = lambda rule, a, x: s
        try: N = V.leg("btc", px, dec, np.full(px.shape, .03 / 365), np.zeros(px.shape), "A0", cm, band=.2, cap=CAP, on_change=True)[1]
        finally: V.signal = BASE
        return pd.DataFrame(N.T, full, u)
    a, b, a2, b2 = go(on.astype(float), 1), go(f, 1), go(on.astype(float), 2), go(f, 2); F.CFG["btc"]["fee"] = old; P = lambda N: (N.reindex(days).fillna(0) * W).sum(axis=1)
    r = gain_stats(P(a), P(b), days, (P(a2), P(b2))); g = [P1.gain(a[s].reindex(days)[W[s] > 0].values, b[s].reindex(days)[W[s] > 0].values) for s in u if (W[s] > 0).sum() > 180]; r["coins"] = len(u); r["coins_better"] = f"{sum(v > 0 for v in g)}/{len(g)}"; save("R3", r)
    p = px6(); s = lambda h, q: behind(q.values[None], on_signal(q)[None])[0]; save("R3_bitcoin_report", money(p, s, "2015-10-01")[0]); G, dd_, q = R.gold_long(); o = BASE("A0", "gold", q.values[None]) > 0; w = pd.Series(behind(q.values[None], o)[0], q.index).reindex(dd_).ffill().values; x, y = G(None, 1)["2002-01-01":], G(w, 1)["2002-01-01":]; save("R3_gold_report", gain_stats(x, y, x.index))


def r5():
    c = coin1h("ETH"); S = c; L = []
    for ln in open(f"{RAW}/eth_atm.jsonl"):
        d, n, x = json.loads(ln); _, e, K, cp = n.split("-"); L += [(d, e, float(K), cp, t, a, v) for t, a, v in x]
    o = pd.DataFrame(L, columns=["d", "e", "K", "cp", "t", "c", "v"]); o["u"] = pd.to_datetime(o.t, unit="ms") + pd.Timedelta(hours=1); o["d"] = pd.to_datetime(o.d); assert (o.u <= o.d).all(); o["S"] = S.reindex(o.u).values; o["T"] = ((pd.to_datetime(o.e, format="%d%b%y") + pd.Timedelta(hours=8)) - o.u) / pd.Timedelta(days=365); o = o.dropna()
    m = o[o.cp == "C"].merge(o[o.cp == "P"], on=["d", "K", "u"]); m["b"] = m.K / (1 - (m.c_x - m.c_y)) / m.S_x; b = m.groupby("d").b.median(); b = b[(b > .95) & (b < 1.1)]; g = pd.date_range(o.d.min(), o.d.max()); b = b.reindex(g).fillna(b.reindex(g).rolling(5, min_periods=1).median()).fillna(1.); o["F"] = o.S * b.reindex(o.d).values; o["iv"] = biv((o.c * o.F).values, o.F.values, o.K.values, o["T"].values, o.cp.values); o = o.dropna()
    def wm(q): q = q.sort_values("iv"); w = q.v.cumsum().values; return q.iv.values[np.searchsorted(w, w[-1] / 2)]
    atm = o.groupby("d")[["iv", "v"]].apply(wm); r2 = np.log(c).diff() ** 2; rv = r2.groupby((r2.index - pd.Timedelta(seconds=1)).normalize() + D).sum(min_count=20); d = pd.DataFrame(dict(rv=rv)); lr = lambda k: np.log(d.rv.rolling(k).mean()); d["h1"], d["h5"], d["h22"] = lr(1), lr(5), lr(22); d["k3"] = np.log(atm.reindex(d.index).ffill(limit=3) / np.sqrt(d.rv.rolling(20).mean() * 365)); d["y"] = d.rv.rolling(5).mean().shift(-5); q = d["2019-06-01":].dropna(); H = ["h1", "h5", "h22"]
    B, N = (R.wf_ols(q[x].values, q.y.values, 500, 5, 0) for x in (H, H + ["k3"])); k = np.isfinite(B); r = loss_stats(R.QL(q.y.values[k], B[k]), R.QL(q.y.values[k], N[k])); r["improvement_pct"] = 100 * r["gain"] / r["base_loss"]; r["days_with_options"] = len(atm); r["period"] = f"{q.index[0].date()} to {q.index[-1].date()}"; dl = pd.Series(R.QL(q.y.values[k], B[k]) - R.QL(q.y.values[k], N[k]), q.index[k]); r["by_year"] = {int(a): v for a, v in dl.groupby(dl.index.year).mean().items()}; r["days_better_pct"] = 100 * (dl > 0).mean(); save("R5", r)


def r6():
    p = px6(); f0 = pd.Timestamp("2017-01-01"); K = []
    def f(h, q): o = R.plan_policy(q.values, 0, .0209, q.index, f0, prior=0., cash=.6 * .025 / 365); b = on_signal(q).astype(float); K.append((np.nanmean(o[b == 0]), np.nanmean(o[b == 1]))); return np.where(np.isnan(o), b, o)
    r, _, _ = money(p, f, "2017-01-01"); r["share_when_trend_off_on"] = np.mean(K, axis=0).tolist(); save("R6a", r)
    g, days, q = R.gold_long(); o = R.plan_policy(q.values, 1, .00756, q.index, pd.Timestamp("2005-01-01"), prior=0., cash=.8 * .025 / 252); full = pd.Series(o, q.index).reindex(days).ffill().values; a, b, a2, b2 = (g(x, c)["2005-01-01":] for c in (1, 2) for x in (None, full)); r = gain_stats(a, b, a.index, (a2, b2)); r["average_share"] = np.nanmean(full); save("R6b", r)


ETF = "SPY QQQ IWM EFA EEM EWJ VNQ TLT IEF LQD TIP SLV PPLT DBB USO UNG DBA CORN FXE FXY FXB FXA".split()      # BREADTH-1's list
def r7():
    f = f"{RAW}/etf22b.csv"
    if not os.path.exists(f):
        L = {}
        for s in ETF:
            q = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1136073600&period2={int(END.timestamp()) - 1}&interval=1d&events=div", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())["chart"]["result"][0]; L[s] = pd.Series(q["indicators"]["adjclose"][0]["adjclose"], pd.to_datetime(np.array(q["timestamp"]) + q["meta"]["gmtoffset"], unit="s").normalize())
        pd.DataFrame(L).to_csv(f)
    px = pd.read_csv(f, index_col=0, parse_dates=True).sort_index(); assert px.index.max() < END; px = px.ffill(limit=5); r = px.pct_change(); m50, m200 = px.rolling(50).mean(), px.rolling(200).mean(); ok = m200.notna(); on = (m50 > m200) & ok; sd = r.rolling(60).std(); iv = (1 / sd).where(ok); w0 = (iv.div(iv.sum(axis=1), axis=0) * on).fillna(0); s = ((m50 / m200 - 1) / (r.rolling(200).std() * 100 ** .5)).clip(0, 1).fillna(0); w1 = (iv * s).fillna(0); n = len(px); RR = r.fillna(0).values; w1v = w1.values.copy(); w0v = w0.values; level = []
    for i in range(260, n):
        S = np.cov(RR[i - 59:i + 1].T); v0 = np.sqrt(w0v[i] @ S @ w0v[i]); level.append(v0); tgt = np.mean(level); v1 = np.sqrt(w1v[i] @ S @ w1v[i]); w1v[i] *= 0 if v1 <= 0 else min(tgt / v1, 1.5 / w1v[i].sum())
    ir = P_ir(px.index); base = {}
    def ret(w, c): h = pd.DataFrame(w, px.index).shift(2).fillna(0).values; return pd.Series((h * RR).sum(1) - np.abs(np.diff(h, axis=0, prepend=h[:1])).sum(1) * c + (1 - h.sum(1)) * ir, px.index)["2008-01-01":], np.abs(np.diff(h[px.index >= "2008-01-01"], axis=0)).sum() / ((px.index >= "2008-01-01").sum() / 252)
    a, ta = ret(w0v, .001); b, tb = ret(w1v, .001); a2, b2 = ret(w0v, .002)[0], ret(w1v, .002)[0]; cal = pd.date_range(a.index[0], a.index[-1]); z = lambda x: x.reindex(cal).fillna(0).values; q = gain_stats(z(a), z(b), cal, (z(a2), z(b2))); q["traded_per_year"] = [ta, tb]; save("R7", q)
def P_ir(ix):
    import pit
    L = pd.Series({r["t"][:10]: float(r["close"]) for r in pit.series("y_irx") if r["close"] not in (None, "")}); L.index = pd.to_datetime(L.index); return L.sort_index().reindex(ix, method="ffill").shift(1).fillna(0).values / 100 / 252


def r8():
    d, K, _, f, q = R.haki(True); H = ["h1", "h5", "h22"] + K; X = np.c_[np.ones(len(q)), q[H].values]; y = q.rv5.values; ad = f(K).values; tr = np.arange(0, 496); b = np.linalg.lstsq(X[tr], np.log(y[tr]), rcond=None)[0]; fr = np.mean(y[tr] / np.exp(X[tr] @ b)) * np.exp(X @ b); fg = np.full(len(y), np.nan)
    for i in range(500, len(y)):
        if (i - 500) % 30 == 0: t = np.arange(0, i - 4); w = .5 ** ((i - t) / 365); s = np.sqrt(w)[:, None]; bb = np.linalg.lstsq(X[t] * s, np.log(y[t]) * s[:, 0], rcond=None)[0]; k0 = np.average(y[t] / np.exp(X[t] @ bb), weights=w)
        fg[i] = k0 * np.exp(X[i] @ bb)
    k = np.isfinite(ad); Q = R.QL; r = loss_stats(Q(y[k], fr[k]), Q(y[k], ad[k])); r["forgetting_vs_frozen_report"] = loss_stats(Q(y[k], fr[k]), Q(y[k], fg[k])); r["forgetting_vs_refitting_report"] = loss_stats(Q(y[k], ad[k]), Q(y[k], fg[k])); save("R8", r)


def risk_use():
    """Report only: what the rescued size forecast is good for. 5-day ranges meant to hold 90% of moves, scaled on past days only."""
    d, K, _, f, q = R.haki(True); vf = f(K); ew = q.rv.ewm(halflife=20, adjust=False).mean(); m = (d.l.shift(-5) - d.l).reindex(q.index); o = {}
    for nm, v in (("20-day average", ew.where(vf.notna())), ("new forecast", vf)):
        s = np.sqrt(v * 5); z = (m.abs() / s); k = z.rolling(5000, min_periods=250).quantile(.9).shift(5); w = k * s; g = w.notna(); hit = m.abs()[g] <= w[g]; pin = np.where(m.abs()[g] > w[g], .9 * (m.abs()[g] - w[g]), .1 * (w[g] - m.abs()[g])); o[nm] = dict(days=int(g.sum()), inside_pct=100 * hit.mean(), average_half_width_pct=100 * w[g].mean(), range_score=100 * pin.mean(), missed_on_widest_fifth_pct=100 * (1 - hit[w[g] >= w[g].quantile(.8)].mean()), missed_on_narrowest_fifth_pct=100 * (1 - hit[w[g] <= w[g].quantile(.2)].mean())); o[nm + "_pin"] = pin
    r = loss_stats(100 * o.pop("20-day average_pin"), 100 * o.pop("new forecast_pin")); o["range_score_gain"] = r; save("risk_use_report", o)
def holm():
    N = "R1 R2 R3 R5 R6a R6b R7 R8".split(); q = sorted((json.load(open(f"{HERE}/out/{n}.json"))["p"], n) for n in N); m = 0; r = {}
    for i, (p, n) in enumerate(q): m = max(m, min(1, p * (len(q) - i))); r[n] = dict(p=p, holm=m)
    save("holm", r)


if __name__ == "__main__": globals()[sys.argv[1]]()
