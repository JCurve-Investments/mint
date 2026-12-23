"""EDGE-1 inv2 part C. usage: exam.py practice | exam | own | robust | planted"""
from clues import *
from sklearn.linear_model import Ridge
from sklearn.metrics import roc_auc_score as auc
CUT = dict(other=pd.Timestamp("2015-01-01"), coin=pd.Timestamp("2022-01-01")); COLS = dict(other=FC, coin=CC); PRICE = "vol vol_ratio r7 r30 r90 r200 above200 from_high group".split()
def target(y, how="A"): lo, hi = np.quantile(y, [.1, .9]); return (y >= hi) * 1. - (y <= lo) if how == "A" else np.clip(y, -4, 4)
def fit(tr, cols, pen=300., how="A"):
    X = tr[cols].astype(float); m, s = X.mean().fillna(0), X.std().fillna(1) + 1e-9; Z = lambda q: ((q[cols].astype(float) - m) / s).clip(-3, 3).fillna(0).values; r = Ridge(pen).fit(Z(tr), target(tr.y.values, how)); p = r.predict(Z(tr)); a, b = p.mean(), p.std() + 1e-12; return (lambda q: (r.predict(Z(q)) - a) / b), dict(zip(cols, r.coef_.round(4).tolist())), np.quantile((p - a) / b, [1 / 3, 2 / 3])
def cross(T, kind, cols=None, pen=300., how="A", E=None):
    """Two folds: practice on one half of the families before the cut, score the other half after it. E: trades with other clue values to score."""
    T = T[T.kind == kind]; E = T if E is None else E[E.kind == kind]; cols = cols or COLS[kind]; L, W = [], []
    for f in (0, 1):
        tr = T[(T.fold == f) & (T.t1 < CUT[kind])]; te = E[(E.fold != f) & (E.t0 >= CUT[kind])].copy(); g, w, q = fit(tr, cols, pen, how); te["s"] = g(te); te["third"] = np.where(te.s < q[0], 0, np.where(te.s > q[1], 2, 1)); L.append(te); W.append(dict(practice=len(tr), weights=w))
    te = pd.concat(L); lo, hi = np.quantile(te.y, [.1, .9]); te["big"] = (te.y >= hi) * 1; te["bad"] = (te.y <= lo) * 1; return te, W
def blocks(te): return ((te.t0 - te.t0.min()).dt.days // 91).values
def aucx(te, s="s", B=2000, seed=1):
    """Top tenth against bottom tenth, whole 91-day blocks resampled (weighted ranks)."""
    q = te[(te.big + te.bad) > 0]; x, b, k = q[s].values, q.big.values, blocks(q); u, k = np.unique(k, return_inverse=True); o = np.argsort(x, kind="stable"); x, b, k = x[o], b[o], k[o]; _, tie = np.unique(x, return_inverse=True)
    def f(w): ww = w[k]; lose = np.bincount(tie, ww * (1 - b)); win = np.bincount(tie, ww * b); c = np.cumsum(lose) - lose / 2; return (win * c).sum() / (win.sum() * lose.sum())
    v = f(np.ones(len(u))); g = np.random.default_rng(seed); S = np.array([f(w) for w in g.multinomial(len(u), np.ones(len(u)) / len(u), B)]); return dict(auc=float(v), se=float(S.std()), p=float((S - S.mean() + .5 >= v).mean()), n=len(q), blocks=len(u), visible=.5 + 2.49 * float(S.std()))
def money(te, size, B=4000, seed=2):
    """Monthly sums of net results by entry month: change in yearly reward per risk, sized against equal."""
    m = te.t0.dt.to_period("M"); a = te.y.groupby(m).sum(); b = (te.y * size).groupby(m).sum(); ix = pd.period_range(a.index[0], a.index[-1], freq="M"); a, b = a.reindex(ix).fillna(0).values, b.reindex(ix).fillna(0).values; f = lambda a, b: (b.mean(-1) / b.std(-1) - a.mean(-1) / a.std(-1)) * 12 ** .5; v = float(f(a, b)); n = len(a); g = np.random.default_rng(seed); i = (g.integers(0, n - 2, (B, n // 3))[:, :, None] + np.arange(3)).reshape(B, -1); S = f(a[i], b[i]); top = te.y.values >= np.quantile(te.y, .9); return dict(gain=v, se=float(S.std()), p=float((S - S.mean() >= v).mean()), before=float(a.mean() / a.std() * 12 ** .5), big_profit_kept=float((te.y.values * size)[top].sum() / size.mean() / te.y.values[top].sum()), mean_size=float(size.mean()), per_trade=[float(te.y.mean()), float((te.y * size).sum() / size.sum())])
SZ = lambda s: np.clip(1 + .5 * s, 0, 2)
def thirds(te):
    O = []; top = te.y >= te.y.quantile(.9)
    for i in range(3): q = te[te.third == i]; O.append(dict(trades=len(q), big=float(q.big.mean()), bad=float(q.bad.mean()), upside=float(q.y.clip(lower=0).mean()), downside=float(-q.y.clip(upper=0).mean()), lasts_30_days=float((q.days > 30).mean()), net=float(q.y.mean()), net_pct=100 * float(q.net.mean()), share_of_big_profit=float(q.y[top.reindex(q.index)].sum() / te.y[top].sum())) if len(q) else dict(trades=0))
    return dict(low_mid_high=O, kept_if_lowest_third_skipped=float(te.y[top & (te.third > 0)].sum() / te.y[top].sum()), trades_kept=float((te.third > 0).mean()))
def load(late=False): return pd.read_parquet(f"{I2}/trades{'_late' if late else ''}.parquet")
def singles(T, kind, part):
    """Each clue alone, turned so that the expected sign is up."""
    g = T[(T.kind == kind) & ((T.t1 < CUT[kind]) if part == "practice" else (T.t0 >= CUT[kind]))].copy(); lo, hi = np.quantile(g.y, [.1, .9]); g["big"] = (g.y >= hi) * 1; g["bad"] = (g.y <= lo) * 1; O = {}
    for c in COLS[kind]:
        q = g[g[c].notna()].copy(); q["s"] = SIGN[c] * q[c]; r = aucx(q, B=500); size = aucx(q.assign(big=(q.big + q.bad), bad=1 - q.big - q.bad), B=200); O[c] = dict(n=len(q), auc=r["auc"], se=r["se"], link_with_result=float(st.spearmanr(q.s, q.y)[0]), big_move_either_way_auc=size["auc"])
    return O
def practice():
    T = load(); O = {k: singles(T, k, "practice") for k in CUT}
    for k in CUT: O[k]["models"] = [fit(T[(T.kind == k) & (T.fold == f) & (T.t1 < CUT[k])], COLS[k])[1] for f in (0, 1)]
    out("practice", O)
def exam():
    T = load(); O = {}
    for k, a, b in (("other", "W1", "W2"), ("coin", "W3", "W4")): te, w = cross(T, k); O[k] = {a: aucx(te), b: money(te, SZ(te.s.values)), "link_with_result": float(st.spearmanr(te.s, te.y)[0]), "either_big_move_auc": aucx(te.assign(big=te.big + te.bad, bad=1 - te.big - te.bad), B=200)["auc"], "thirds": thirds(te), "models": w, "singles": singles(T, k, "exam"), "trades": len(te)}; te.to_parquet(f"{I2}/scored_{k}.parquet")
    out("exam_many", O)
def ownbook(m, kind, y0, how="A", pen=300., late=0):
    """Sizes fixed at each entry of the simple book by a model refitted each January on closed trades of other markets."""
    T = load(); T = T[T.kind == kind]; B = Bench(m); on = B.on; e = np.flatnonzero(np.diff(np.r_[0, on]) == 1); x = np.r_[np.flatnonzero(np.diff(np.r_[on, 0]) == -1)]; X = pd.DataFrame(dict(m="BTCUSDT.0" if m == "btc" else "gold", kind=kind, t0=B.c.index[e], t1=B.c.index[np.minimum(x + 1, len(B.c) - 1)], i=e, j=np.minimum(x + 1, len(B.c) - 1), vol=np.log(B.v[e] * (1 if m == "btc" else (252 / 365) ** .5)))); X = attach(X, late); p = B.c.values; X["net"] = np.log(p[X.j] / p[X.i]) - (.002 if m == "btc" else .001); X["y"] = X.net / (np.exp(X.vol) * 30 ** .5); X = X[X.t0 >= f"{y0}-01-01"].reset_index(drop=True); X["s"] = 0.; X["third"] = 1; ws = {}
    for y in sorted(X.t0.dt.year.unique()):
        tr = T[T.t1 < pd.Timestamp(f"{y}-01-01")]; k = X.t0.dt.year == y; f, w, q = fit(tr, COLS[kind], pen, how); X.loc[k, "s"] = f(X[k]); X.loc[k, "third"] = np.where(X.s[k] < q[0], 0, np.where(X.s[k] > q[1], 2, 1)); ws[int(y)] = w
    M = np.ones(len(p)); N = np.ones(len(p))
    for r in X.itertuples(): M[r.i:r.j] = np.clip(1 + .5 * r.s, 0, 2); N[r.i:r.j] = 0. if r.third == 0 else 1.
    K_o = B.c.index >= f"{y0}-01-01"; g_ = lambda M: bk(B.r, (on * B.size * M)[None], on, B.cost, .1)[0]
    def cmp2(M): a, b = pd.Series(B.b, B.c.index)[K_o], pd.Series(g_(M), B.c.index)[K_o]; d = (b * a.std() / b.std() - a) * 100 * B.A; return dict(**test(d, B.A), reward_per_risk=[sh(a, B.A), sh(b, B.A)])
    top5 = X.nlargest(5, "y"); return X, dict(trades=len(X), sized=cmp2(M), skip_lowest_third=cmp2(N), link=float(st.spearmanr(X.s, X.y)[0]), big_profit_kept=dict(best_tenth=float((X.y * SZ(X.s))[X.y >= X.y.quantile(.9)].sum() / SZ(X.s).mean() / X.y[X.y >= X.y.quantile(.9)].sum()), best_five=[[str(a)[:10], round(100 * float(n), 1), round(float(s), 2), int(t)] for a, n, s, t in top5[["t0", "net", "s", "third"]].values], worst_five=[[str(a)[:10], round(100 * float(n), 1), round(float(s), 2), int(t)] for a, n, s, t in X.nsmallest(5, "y")[["t0", "net", "s", "third"]].values]), last_model=ws[max(ws)])
def own():
    O = {}
    for m, k, y0, w in (("btc", "coin", 2019, "W5"), ("gold", "other", 2008, "W6")): X, r = ownbook(m, k, y0); O[f"{w} {m}"] = r; X.to_parquet(f"{I2}/own_{m}.parquet")
    out("exam_own", O)
def robust():
    T = load(); O = {}
    def one(nm, k, te): m = money(te, SZ(te.s.values), 1000); O.setdefault(k, {})[nm] = dict(auc=aucx(te, B=500)["auc"], gain=m["gain"], kept=m["big_profit_kept"], link=float(st.spearmanr(te.s, te.y)[0]))
    for k in CUT:
        te, _ = cross(T, k); one("as registered", k, te); one("penalty 30", k, cross(T, k, pen=30.)[0]); one("penalty 3000", k, cross(T, k, pen=3000.)[0]); one("target plain result", k, cross(T, k, how="y")[0]); one("clues one day older", k, cross(T, k, E=load(True))[0]); one("price clues only", k, cross(T, k, cols=PRICE)[0]); one("new and price clues", k, cross(T, k, cols=COLS[k] + PRICE)[0]); X = te[PRICE].apply(lambda v: (v - v.mean()) / v.std()).clip(-3, 3).fillna(0).values; X = np.c_[np.ones(len(X)), X, X ** 2]; u = te.copy(); u["s"] = te.s - X @ np.linalg.lstsq(X, te.s, rcond=None)[0]; u["s"] /= u.s.std(); one("price and volatility removed", k, u); Y = {}
        for y, g in te.groupby(te.t0.dt.year): Y[int(y)] = float(auc(g.big[(g.big + g.bad) > 0], g.s[(g.big + g.bad) > 0]))
        O[k]["auc by year"] = Y; best = max(Y, key=lambda y: Y[y]); one("without best year", k, te[te.t0.dt.year != best])
        for cl, fs in (CLS.items() if k == "other" else ()): one(cl, k, te[te.m.map(FAMILY).isin(fs)])
        if k == "coin": one("coins with own network data", k, te[te.own_mvrv.notna()])
    for m, k, y0 in (("btc", "coin", 2019), ("gold", "other", 2008)):
        for nm, kw in (("penalty 30", dict(pen=30.)), ("penalty 3000", dict(pen=3000.)), ("target plain result", dict(how="y")), ("clues one day older", dict(late=1))): r = ownbook(m, k, y0, **kw)[1]; O.setdefault(m, {})[nm] = dict(gain=r["sized"]["mean"], link=r["link"], kept=r["big_profit_kept"]["best_tenth"])
    out("robust", O)
def planted():
    """Real clues, results re-dealt so that one hidden mix of the clues has a true rank link a with the result."""
    T = load(); g = np.random.default_rng(0); O = {}
    for k in CUT:
        for a in (0., .05, .1):
            L = []
            for rep in range(5):
                U = T[T.kind == k].copy(); Z = ((U[COLS[k]] - U[COLS[k]].mean()) / U[COLS[k]].std()).clip(-3, 3).fillna(0).values; z = Z @ g.standard_normal(Z.shape[1]); z = st.rankdata(z) / len(z) - .5; s = a * z * 12 ** .5 + (1 - a * a) ** .5 * g.standard_normal(len(z)); U["y"] = np.sort(U.y.values)[np.argsort(np.argsort(s))]; te, _ = cross(U, k); r = aucx(te, B=300); L.append((r["auc"], r["p"]))
            O[f"{k}, true link {a}"] = dict(auc=[round(x[0], 3) for x in L], p=[round(x[1], 3) for x in L])
    out("planted", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
