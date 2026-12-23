"""TECH-1 family B: does the setting tell which breakouts work? usage: context.py practice | exam. Models are fitted on practice only."""
from study import *
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import HistGradientBoostingRegressor as HR, HistGradientBoostingClassifier as HC
from scipy.stats import rankdata, spearmanr
SG = ["r1", "r5", "r20", "r60", "r250", "g60", "g250", "breadth", "prior", "dollar", "bonds"]; UN = ["vol_ratio", "vol_rank", "volume", "liquidity", "fear", "fear_change", "height", "length", "quality", "delay"]
def yser(s, P): y = pd.read_parquet(f"{R}/yahoo.parquet", filters=[("m", "==", s)]).set_index("date").sort_index(); x = y.adj; d = pd.DatetimeIndex(np.sort(P.date.unique())); return x, d
def market(P):
    """Group trend, breadth and outside markets, all known at that close (US closes are used one day later for coins, which close at 00:00 UTC before New York)."""
    k = P[P.liquid]; G = k.groupby(["grp", "date"]).agg(g60=("r60", "mean"), g250=("r250", "mean"), hi=("high55", "mean"), lo=("low55", "mean")).reset_index(); G["breadth"] = G.hi - G.lo; O = {}
    v = yser("^VIX", P)[0]; lv = np.log(v); O["fear"] = (lv - lv.rolling(250).mean()) / lv.rolling(250).std(); O["fear_change"] = lv.diff(5)
    for n, s in (("dollar", "DX-Y.NYB"), ("bonds", "TLT")): x = np.log(yser(s, P)[0]); O[n] = x.diff(20) / (x.diff().rolling(60).std() * 20 ** .5)
    O = pd.DataFrame(O).sort_index(); D = pd.date_range(O.index.min(), "2025-06-30"); O = O.reindex(D).ffill(limit=5); L = O.shift(1); L.index.name = O.index.name = "date"; return G[["grp", "date", "g60", "g250", "breadth"]], O.reset_index(), L.reset_index()   # everybody gets yesterday's value: safe for Asian closes too
def events(which):
    P = pd.read_parquet(f"{R}/panel.parquet"); B = trend_fit(P); G, _, L = market(P); P["vol_rank"] = P[P.liquid].groupby(["kind", "date"]).vol.rank(pct=True); P["liquidity"] = P[P.liquid].groupby(["kind", "date"]).turn50.rank(pct=True); P["r1"] = P.groupby(["m", "seg"]).c.diff() / P.vol
    P = P[split(P, which)].copy(); X = np.c_[np.ones(len(P)), P[FACTS].fillna(0).values]; o = np.full(len(P), np.nan); o2 = o.copy(); o3 = o.copy()
    for g in P.kind.unique(): j = (P.kind == g).values; o[j] = P.y10x.values[j] - X[j] @ B[g, "y10x"]; o2[j] = P.y5x.values[j] - X[j] @ B[g, "y5x"]; o3[j] = P.y60x.values[j] - X[j] @ B[g, "y60x"]
    P["y10a"], P["y5a"], P["y60a"] = o, o2, o3
    if which == "target": P[["y10a", "y5a", "y60a"]] -= P.groupby("m")[["y10a", "y5a", "y60a"]].transform("mean")
    P["cost"] = P.kind.map(COST); E = pd.read_parquet(f"{R}/events.parquet"); a = attach(P, E[(E["pat"] < 16) & (E.brk == 1)], 2).merge(G, on=["grp", "date"], how="left").merge(L, on="date", how="left").rename(columns={"vol_break": "volume", "since_last": "delay"})
    f = f"{R}/taker.parquet"
    if os.path.exists(f): t = pd.read_parquet(f).drop_duplicates(["m", "date"]).sort_values(["m", "date"]); g = t.groupby("m").buy; t["buying"] = ((g.transform(lambda x: x.rolling(3).mean()) - g.transform(lambda x: x.shift(3).rolling(60, min_periods=30).mean())) / g.transform(lambda x: x.shift(3).rolling(60, min_periods=30).std())).clip(-4, 4); a = a.merge(t[["m", "date", "buying"]], on=["m", "date"], how="left")
    a["win"] = a.dir * a.y10a; a["run"] = a.dir * a.y60a; a["mo"] = a.date.dt.strftime("%Y%m"); X = pd.DataFrame({c: (a[c] * a.dir) for c in SG} | {c: a[c].astype(float) for c in UN}); X["height"] = np.log(X.height); X["length"] = np.log(X.length); X = X.clip(-6, 12).fillna(X.median()); a = a.reset_index(drop=True); return a, X.reset_index(drop=True)
def dm(a, X):  # formation and group labels for the models
    Z = X.copy()
    for p in range(16): Z[f"p{p}"] = (a["pat"] == p) * 1.
    for g in ("other", "coin"): Z[f"k_{g}"] = (a.kind == g) * 1.
    return Z
def link(s, y, mo, B=4000, seed=5):
    """Rank link with whole months redrawn."""
    k = np.isfinite(s) & np.isfinite(y); s, y, u = rankdata(s[k]), rankdata(y[k]), pd.factorize(mo[k])[0]; s, y = (s - s.mean()) / s.std(), (y - y.mean()) / y.std(); M = np.stack([np.bincount(u, w) for w in (np.ones(len(s)), s, y, s * s, y * y, s * y)], 1); i = np.random.default_rng(seed).integers(0, len(M), (B, len(M))); Q = M[i].sum(1); n = Q[:, 0]; r = (Q[:, 5] / n - Q[:, 1] * Q[:, 2] / n ** 2) / np.sqrt((Q[:, 3] / n - (Q[:, 1] / n) ** 2) * (Q[:, 4] / n - (Q[:, 2] / n) ** 2)); v = float((s * y).mean()); return dict(n=len(s), link=v, se=float(r.std()), p=float((r - v >= v).mean()))
def aucd(p, b, grp, mo, p0=None, B=400, seed=5):
    """AUC inside group-years; with p0, the gain over it. Months redrawn."""
    g = pd.factorize(grp)[0]; u = pd.factorize(mo)[0]; I = [np.flatnonzero(u == j) for j in range(u.max() + 1)]
    def A(p, i):
        S = W = 0.
        for q in np.unique(g[i]):
            j = i[g[i] == q]; y = b[j]; n1 = y.sum(); n0 = len(y) - n1
            if n1 and n0: S += len(j) * (rankdata(p[j])[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0); W += len(j)
        return S / W
    f = (lambda i: A(p, i) - .5) if p0 is None else (lambda i: A(p, i) - A(p0, i)); al = np.arange(len(b)); v = f(al); h = np.random.default_rng(seed); s = np.array([f(np.concatenate([I[j] for j in h.integers(0, len(I), len(I))])) for _ in range(B)]); return dict(n=len(b), gain=float(v), se=float(s.std()), p=float((s - v >= v).mean()))
def money(a, s, cut):
    """Average result after costs of the breakouts a score likes best (top third of practice scores) and least."""
    r = 100 * (a.dir * a.raw10 - 2 * a.cost).values; mo = a.mo.values; return {n: boot(r[k], mo[k]) for n, k in (("liked", s >= cut[1]), ("middle", (s < cut[1]) & (s >= cut[0])), ("disliked", s < cut[0]))}
def fit_eval(tr, te):
    (a, X), (b, Z) = tr, te; Xa, Zb = dm(a, X), dm(b, Z); mu, sd = Xa.mean(), Xa.std() + 1e-9; f = lambda q: ((q - mu) / sd).clip(-5, 5).values; k = a.win.notna().values; y = a.win.clip(-3, 3).values; O = {}; bm = b.mo.values; yr = (b.kind + b.date.dt.year.astype(str)).values
    m1 = Ridge(alpha=2000).fit(f(Xa)[k], y[k]); m2 = HR(max_iter=120, learning_rate=.04, max_leaf_nodes=8, min_samples_leaf=300, l2_regularization=20, random_state=0).fit(Xa.values[k], y[k])
    s1, s2 = m1.predict(f(Zb)), m2.predict(Zb.values); O["B1 linear context"] = link(s1, b.win.values, bm); O["B2 trees"] = link(s2, b.win.values, bm)
    O["B1 money"] = money(b, s1, np.quantile(m1.predict(f(Xa)), [1 / 3, 2 / 3])); O["B2 money"] = money(b, s2, np.quantile(m2.predict(Xa.values), [1 / 3, 2 / 3])); O["linear weights"] = dict(sorted(zip(Xa.columns, m1.coef_.round(4).tolist()), key=lambda q: -abs(q[1]))[:12])
    V_ = ["vol_ratio", "vol_rank", "height", "r1"]; ka, kb = a.false_break.notna().values, b.false_break.notna().values; fb = a.false_break.values[ka].astype(int); c = HC(max_iter=120, learning_rate=.04, max_leaf_nodes=8, min_samples_leaf=300, l2_regularization=20, random_state=0)
    q = c.fit(Xa.values[ka], fb).predict_proba(Zb.values[kb])[:, 1]; c0 = HC(max_iter=120, learning_rate=.04, max_leaf_nodes=8, min_samples_leaf=300, l2_regularization=20, random_state=0).fit(Xa[V_].values[ka], fb); q0 = c0.predict_proba(Zb[V_].values[kb])[:, 1]; t = b.false_break.values[kb].astype(int)
    O["B3 false breakouts, AUC above .5"] = aucd(q, t, yr[kb], bm[kb]); O["B3 against volatility and size of the breakout day"] = aucd(q, t, yr[kb], bm[kb], q0); O["B3 money, breakouts judged"] = money(b[kb], -q, np.quantile(-c.predict_proba(Xa.values[ka])[:, 1], [1 / 3, 2 / 3])); O["B3 false share, liked third and disliked third"] = [float(t[q <= np.quantile(q, 1 / 3)].mean()), float(t[q >= np.quantile(q, 2 / 3)].mean())]
    O["B3 calibration"] = [[float(q[j].mean()), float(t[j].mean()), int(j.sum())] for j in [(q >= lo) & (q < hi) for lo, hi in ((0, .3), (.3, .4), (.4, .5), (.5, .6), (.6, 1))] if j.sum() > 50]
    hi, lo = a.run.quantile(.9), a.run.quantile(.1); j = (a.run >= hi) | (a.run <= lo); c5 = HC(max_iter=80, learning_rate=.04, max_leaf_nodes=6, min_samples_leaf=150, l2_regularization=20, random_state=0).fit(Xa.values[j], (a.run[j] >= hi).astype(int)); w = (b.run >= hi) | (b.run <= lo); w = w.values; O["B5 big winners against big losers"] = aucd(c5.predict_proba(Zb.values[w])[:, 1], (b.run.values[w] >= hi).astype(int), yr[w], bm[w])
    c6 = HC(max_iter=80, learning_rate=.04, max_leaf_nodes=6, min_samples_leaf=150, l2_regularization=20, random_state=0).fit(Xa.values, (a.run >= hi).astype(int)); O["big winners against all the rest"] = aucd(c6.predict_proba(Zb.values)[:, 1], (b.run.values >= hi).astype(int), yr, bm); return O
def single(a, X):
    """Each condition alone: rank link with the result, all formations; buying pressure for coins."""
    O = {c: link(X[c].values, a.win.values, a.mo.values, 1000) for c in X}
    if "buying" in a: O["buying (coins)"] = link((a.dir * a.buying).values, a.win.values, a.mo.values, 1000)
    return O
def by_pattern(a, X):
    O = {}
    for p in range(16):
        j = (a["pat"] == p).values
        if j.sum() > 200: O[NAMES[p]] = {c: (lambda r: [round(r["link"], 4), round(r["se"], 4)])(link(X[c].values[j], a.win.values[j], a.mo.values[j], 300)) for c in X}
    return O
def practice():
    a, X = events("practice"); cut = np.where(a.kind == "coin", np.datetime64("2020-07-01"), np.datetime64("2009-01-01")); e = a.date.values < cut - np.timedelta64(100, "D"); l = a.date.values >= cut; sub = lambda k: (a[k].reset_index(drop=True), X[k].reset_index(drop=True)); O = fit_eval(sub(e), sub(l)); O["single"] = single(a, X); O["by_pattern"] = by_pattern(a, X); save("context_practice", O); show(O)
def exam():
    tr = events("practice"); te = events("exam"); O = fit_eval(tr, te); O["single"] = single(*te); O["by_pattern"] = by_pattern(*te); save("context_exam", O); show(O)
def show(O):
    for k, v in O.items():
        if k == "by_pattern": continue
        if k == "single": print("single:", {c: (round(x["link"], 3), round(x["p"], 3)) for c, x in v.items()}); continue
        print(k, json.dumps(v, default=float)[:420])
if __name__ == "__main__": globals()[sys.argv[1]]()
