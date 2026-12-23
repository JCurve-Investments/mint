"""V2 family 1, volatility. usage: vol.py practice | exam. Worlds are resampled from real days; see PREREG_V2.md."""
from v2 import *
MK = "ZWF ZCF ZSF CTF SBF KCF LEF CLF NGF HOF SIF HGF GCF 6EF 6JF 6BF 6AF ZNF ZBF ESF NQF".split(); T = 6 * 252; W0 = 300; NM = 4
def pool():
    """Aligned daily returns in units of each market's own long-run volatility (so markets can share worlds)."""
    P = {s: yh(s).close for s in MK}; P["BTC"] = partd.T.btcdays(); R = {}
    for s, c in P.items(): c = c[c > 0]; r = c.pct_change().clip(-.4, .4); R[s] = r / r.std()
    d = pd.DataFrame(R)["2000-06-01":END - D]; return d[d.ESF.notna()]
def resample(R, kind, n, seed):
    """(n worlds, 4 markets, days). Blocks take the same dates for all four markets."""
    g = np.random.default_rng([seed, KIND.index(kind)]); V = R.values; ok = np.isfinite(V); m, k = V.shape; L = 15 if kind == "short blocks" else 60; o = np.zeros((n, NM, T)); rv = pd.DataFrame(V).rolling(20, min_periods=10).std().values; wild = np.nan_to_num(rv) > np.nanquantile(rv, .7, axis=0)
    for i in range(n):
        ms = g.choice(k, NM, replace=False); t = 0; prev = None
        while t < T:
            b = 1 + g.geometric(1 / L); a = g.integers(30, m - 5); b = min(b, m - a, T - t); X = np.where(ok[a:a + b][:, ms], V[a:a + b][:, ms], 0.); s = np.ones(NM)
            if kind == "no direction": s = g.choice([-1., 1.], NM)
            if kind == "wild both ways": s = np.where(wild[a, ms], g.choice([-1., 1.], NM), 1.)
            o[i, :, t:t + b] = (X * s).T; t += b
            if kind == "reversals" and t < T and abs(X.sum(0)).max() > 1.5 * b ** .5: c = min(b, T - t); o[i, :, t:t + c] = -(X[::-1][:c]).T; t += c
    return o * .012
KIND = ["long blocks", "short blocks", "no direction", "reversals", "wild both ways", "thin"]
def forecast(r, g, err=.27):
    """Next 21 days' true volatility, blurred."""
    q = r ** 2; c = np.cumsum(q, -1); f = np.full_like(q, np.nan); f[..., :-21] = (c[..., 21:] - c[..., :-21]) / 21; f = np.sqrt(np.where(np.isfinite(f), f, np.nanmean(q, -1, keepdims=True)) + 1e-10); e = K.ew(g.standard_normal(r.shape), .95); return f * np.exp(err * e / e.std())
def size(th, r, f, on, tgt):
    """th = weight on forecast, use of strength, cut level, smoothing, own-record gate. r, f, on: (rows, days)."""
    a, b, cut, sm, gate = th; v = K.vol(r) + 1e-9; h = np.clip(np.sqrt(K.ew(f ** 2, .99) / (K.ew(v ** 2, .99) + 1e-12)), .5, 2); q = np.exp(a * np.log(f / h + 1e-9) + (1 - a) * np.log(v)); q = K.ew(q, sm); s = np.minimum(tgt / q, 1.)
    if b > 0: s = s * np.clip(1 + b * (np.abs(K.past_ret(r, 50)) / (v * 50 ** .5) - .8), .4, 1.6)
    s = np.where(f / h > cut * v, .5 * s, s)
    if gate > 0:                                                                   # how did the trend rule do so far when expected risk was high, or low?
        u = q / (K.ew(q, .995) + 1e-12) > 1.; e = np.zeros_like(r); e[:, 1:] = on[:, :-1] * r[:, 1:] / v[:, :-1]; lag = np.c_[np.zeros((len(u), 1), bool), u[:, :-1]]; ma = []
        for w in (lag, ~lag): c, n2 = K.acc(e * w, .998), K.acc(1. * w * (np.c_[np.zeros((len(on), 1)), on[:, :-1]] > 0), .998); ma.append(c / np.sqrt(n2 + 30))
        s = s * np.clip(1 + gate * np.where(u, ma[0], ma[1]), .5, 1.5)
    return np.nan_to_num(s)
TG = .15 / 252 ** .5
def score(th, S):
    """Per world type: mean gain (points a year, four-market book at the benchmark's risk) and share accepted."""
    out = {}
    for k, (r, f, on, cost, b) in S.items():
        c = bk(r, on, size(th, r, f, on, TG), cost); B, Cc = (x.reshape(-1, NM, T).mean(1)[:, W0:] for x in (b, c)); d = Cc * (B.std(1) / (Cc.std(1) + 1e-12))[:, None] - B; t = d.mean(1) / (d.std(1) + 1e-12) * d.shape[1] ** .5; out[k] = (25200 * d.mean(), (t > 1.64).mean(), 25200 * d.mean(1).std() / len(d) ** .5)
    return out
@njit(cache=True)
def _bk(r, on, s, cost):
    n, T = r.shape; o = np.zeros((n, T))
    for i in range(n):
        h = 0.; was = 0.
        for t in range(T):
            o[i, t] += h * r[i, t]; w = min(on[i, t] * s[i, t], .85)
            if abs(w - h) > .1 or on[i, t] != was: o[i, t] -= cost[i, t] * abs(w - h); h = w
            was = on[i, t]
    return o
def bk(r, on, s, cost): return _bk(r, on.astype(np.float64), s, cost)
def worlds(R, n, seed):
    S = {}
    for k in KIND:
        r = resample(R, k, n, seed).reshape(-1, T); g = np.random.default_rng(seed + 5); f = forecast(r, g); on = K.trend(r, 50); cost = np.full_like(r, .0005)
        if k == "thin": v = np.abs(r); cost = np.where(v > np.quantile(v, .95, axis=1, keepdims=True), .0025, .0005)
        S[k] = (r, f, on, cost, bk(r, on, np.nan_to_num(np.minimum(TG / (K.vol(r) + 1e-9), 1.)), cost))
    return S
total = lambda o: np.mean([v[0] for v in o.values()]) - 2 * max(0, -o["no direction"][0])
def stat(r): a = np.abs(r); z = a - a.mean(1, keepdims=True); ac = lambda L: float(np.median((z[:, L:] * z[:, :-L]).mean(1) / (z ** 2).mean(1))); on = K.trend(r, 50); b = on[:, :-1] * r[:, 1:]; q = (r - r.mean(1, keepdims=True)) / r.std(1, keepdims=True); return dict(kurtosis=float(np.median((q ** 4).mean(1))), cluster_1d=ac(1), cluster_20d=ac(20), trend_sharpe=float(np.nanmean(b.mean(1) / b.std(1)) * 252 ** .5))
def practice(seed0):
    R = pool(); g = np.random.default_rng(seed0); S = worlds(R, 60, 610000 + seed0); O = []
    draw = lambda: [g.uniform(0, 1), g.choice([0., g.uniform(0, 1)]), g.choice([9., g.uniform(1.2, 2.)]), g.choice([0., g.uniform(.3, .9)]), g.choice([0., g.uniform(.1, 1.)])]
    for _ in range(75): th = draw(); O.append((total(score(th, S)), th))
    O.sort(key=lambda x: -x[0]); S = worlds(R, 60, 611000 + seed0); P = []
    for _, th in O[:5]:
        for _ in range(20): q = [np.clip(th[0] + .15 * g.normal(), 0, 1), max(0., th[1] + .15 * g.normal()) if th[1] else 0., th[2] if th[2] == 9. else max(1.1, th[2] + .1 * g.normal()), np.clip(th[3] + .1 * g.normal(), 0, .95) if th[3] else 0., max(0., th[4] + .15 * g.normal()) if th[4] else 0.]; P.append((total(score(q, S)), q))
    P.sort(key=lambda x: -x[0]); save(f"vol_practice_{seed0}", dict(tried=175, best_first=O[:3], best=P[:5], median_score=float(np.median([p[0] for p in O]))))
def choose():
    """Best of the four teams on fresh practice worlds, plus what each part does alone."""
    R = pool(); S = worlds(R, 200, 612000); C = {f"team {i}": json.load(open(f"{OUT}/vol_practice_{i}.json"))["best"][0][1] for i in range(4)}; C |= {"option forecast only": [1, 0, 9., 0, 0], "half forecast": [.5, 0, 9., 0, 0], "trend strength only": [0, .5, 9., 0, 0], "warning cut only": [0, 0, 1.4, 0, 0], "own-record gate only": [0, 0, 9., 0, .5]}; O = {}
    for n, th in C.items(): o = score(th, S); O[n] = dict(settings=th, score=total(o), worlds={k: [round(float(x), 2) for x in v] for k, v in o.items()})
    b = max((n for n in C if n.startswith("team")), key=lambda n: O[n]["score"]); json.dump(dict(finalist=C[b], team=b), open("vol_finalist.json", "w")); real = R.fillna(0).values.T * .012; O["realism"] = dict(real=stat(real), **{k: stat(S[k][0]) for k in KIND}); save("vol_choice", O)
def final(): R = pool(); S = worlds(R, 500, 990000); save("vol_final_worlds", {n: {k: [round(float(x), 3) for x in v] for k, v in score(th, S).items()} for n, th in {"half forecast": [.5, 0., 9., 0., 0.], "option forecast only": [1., 0., 9., 0., 0.]}.items()})
EX = dict(EURO=("EVZCLS", "k5/y_EURUSDX"), SILVER=("VXSLVCLS", "k5/y_SLV"), MINERS=("VXGDXCLS", "b1/GDX"), ENERGY=("VXXLECLS", "k5/y_XLE"), EMERGING=("VXEEMCLS", "k5/y_EEM"), BRAZIL=("VXEWZCLS", "k5/y_EWZ"), CHINA=("VXFXICLS", "v2/y_FXI"), SMALL=("RVXCLS", "k5/y_IWM"), DOW=("VXDCLS", "v2/y_DIA"))
def iv_(iv):
    """FRED series; silver, miners and China continue on Yahoo from Feb 2022. Energy ends there."""
    rd = lambda f: pd.to_numeric(pd.read_csv(f, index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna(); a = rd(f"{RAW}/v2/iv_{iv}.csv"); y = f"v2/yiv_{iv[:5]}"
    if iv in ("VXSLVCLS", "VXGDXCLS", "VXFXICLS"): a = pd.concat([a, ybar(y).close]); a = a[~a.index.duplicated()]
    return a[a.index < END] / 100 / 252 ** .5
def exam():
    th = [.5, 0., 9., 0., 0.]; B, C1_, G, F_, M = {}, {}, {}, {}, {}
    for n, (iv, p) in EX.items():
        f = f"{RAW}/v2/iv_{iv}.csv"
        if not os.path.exists(f): continue
        a = iv_(iv); c = yh("GDX").adj if p.startswith("b1") else ybar(p).adj; c = c[a.index[0] - 420 * D:min(END, a.index[-1] + 30 * D)]; r = np.nan_to_num(c.pct_change().values)[None]; fo = a.reindex(c.index).ffill(limit=5); on = K.trend(r, 50); v = K.vol(r); fo = fo.fillna(pd.Series(v[0], c.index)).values[None]; cost = np.full_like(r, .0005); tg = TG; s0 = np.nan_to_num(np.minimum(tg / (v + 1e-9), 1.)); s1 = size(th, r, fo, on, tg); w = c.index >= a.index[0] + 90 * D
        b, x = bk(r, on, s0, cost)[0], bk(r, on, s1, cost)[0]; B[n] = pd.Series(b, c.index)[w]; C1_[n] = pd.Series(x, c.index)[w]; q = c.pct_change() ** 2; y = q.rolling(21).mean().shift(-21); h = pd.DataFrame(dict(a=np.log(q.rolling(5).mean() + 1e-8), b=np.log(q.rolling(21).mean()), c=np.log(q.rolling(63).mean()), i=np.log(pd.Series(fo[0], c.index)), y=np.log(y)))[w].dropna(); L = []
        for yr in range(h.index[0].year + 3, 2026):
            tr, te = h[h.index < pd.Timestamp(f"{yr}-01-01") - 35 * D], h[h.index.year == yr]
            if len(te) == 0: continue
            z = {}
            for nm, k in (("past", ["a", "b", "c"]), ("option", ["a", "b", "c", "i"])): X = np.c_[np.ones(len(tr)), tr[k]]; be = np.linalg.lstsq(X, tr.y, rcond=None)[0]; z[nm] = np.exp(np.c_[np.ones(len(te)), te[k]] @ be + (tr.y - X @ be).var() / 2)
            Y = np.exp(te.y.values); ql = lambda p_: Y / p_ - np.log(Y / p_) - 1; L.append(pd.Series(ql(z["past"]) - ql(z["option"]), te.index))
        F_[n] = pd.concat(L); m = lambda s: abs(np.log(pd.Series(s, c.index)[w].rolling(63).std() / (tg * .85))).replace(np.inf, np.nan).mean()
        M[n] = dict(gain=gain1(B[n], C1_[n]), sharpe=[sh(B[n]), sh(C1_[n])], forecast_gain=float(F_[n].mean()), risk_miss=[float(pd.Series(x_, c.index)[w][pd.Series(on[0], c.index)[w] > 0].rolling(63).std().std() / pd.Series(x_, c.index)[w][pd.Series(on[0], c.index)[w] > 0].rolling(63).std().mean()) for x_ in (b, x)])
    d = pd.DataFrame({n: scaled(B[n], C1_[n]) for n in B}).mean(axis=1); fo = pd.DataFrame(F_).mean(axis=1); rm = np.array([v["risk_miss"] for v in M.values()]); g = np.random.default_rng(5); diff = rm[:, 0] - rm[:, 1]; save("vol_exam", dict(E1_forecast=test(fo, 252), E2_trading=dict(gain=25200 * d.mean(), **test(d, 252)), E3_risk_steadiness=dict(today_and_clone=rm.mean(0).tolist(), better=f"{int((diff > 0).sum())}/{len(diff)}", p=float(st.wilcoxon(diff, alternative="greater").pvalue)), markets=M))
if __name__ == "__main__": a = sys.argv[1:]; practice(int(a[1])) if a[0] == "practice" else globals()[a[0]]()
