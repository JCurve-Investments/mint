"""V2 family 2, dips. usage: dips.py table practice|exam ; dips.py choose ; dips.py exam ; dips.py worlds <seed>"""
from v2 import *
USED = [f"c1/y_{s}" for s in "EFA EWA EWG EWH EWJ EWU XLF XLK".split()] + [f"k5/y_{s}" for s in "EWC EWD EWI EWK EWL EWM EWN EWO EWP EWQ EWS EWT EWW EWY EWZ EEM IBB IWM IYR QQQ SMH XLB XLE XLI XLP XLU XLV XLY".split()] + ["v2/y_SPY"]
import re as _re; _s = open(os.path.join(H_, "fetch.py")).read(); _g = lambda k: _re.search(k + r' = "([^"]+)"', _s)[1].split()
NEWF, SHARE = [f"v2/y_{s}" for s in _g("FUNDS")], [f"v2/y_{s}" for s in _g("SHARES")]
OWN = "depth speed voljump above vol prev".split(); MKT = "breadth vix vixterm credit bonds".split(); SETS = {"own price": OWN, "market": MKT, "volume": ["volume"], "all": OWN + MKT + ["volume"]}
def one(p):
    """All dips of one market: buy at the next open when price is 1 usual 5-day move below 5 days ago, above its 200-day average; leave after the first close above the 5-day average, or after 10 sessions (not the same exit as CLONE-5's rule D0)."""
    a = ybar(p); a = a[a.open > 0]["1999-01-01":]; c = a.adj; o = (a.open * c / a.close); lr = np.log(c).diff(); s = lr.rolling(60).std(); ma = c.rolling(200).mean(); m5 = np.log(c / c.shift(5)); f = m5 / (s * 5 ** .5); sig = (f < -1) & (c > ma); lv = np.log(a.volume.where(a.volume > 0)); X = pd.DataFrame(dict(depth=f, speed=lr / s, voljump=lr.rolling(10).std() / s, above=np.log(c / ma) / (s * 200 ** .5), vol=np.log(s), volume=lv.rolling(5).mean() - lv.rolling(60).mean(), sig=sig), c.index); return a.index, c.values, o.values, sig.values, X, c.rolling(5).mean().values
@njit(cache=True)
def trades(c, o, sig, ma5):
    """entry index, exit index, result after cost. Exit: first close above the 5-day average, or 10 sessions; both next open."""
    E = []; t = 205; n = len(c)
    while t < n - 2:
        if not sig[t]: t += 1; continue
        e = t + 1; x = e
        while x < n - 2 and c[x] <= ma5[x] and x - e < 9: x += 1
        E.append((t, x + 1, o[x + 1] / o[e] - 1 - .0006)); t = x + 1
    return E
def table(L):
    R, S = [], {}
    for p in L:
        if not os.path.exists(f"{RAW}/{p}.json"): continue
        ix, c, o, sig, X, m = one(p); S[p] = X.sig.where(X.above.notna()); prev = 0.
        for t, x, g in trades(c, o, sig, m): r = X.iloc[t].to_dict(); sd = np.exp(r["vol"]); r |= dict(m=p, d=ix[t], end=ix[x], res=g, risk=sd * 10 ** .5, prev=prev); prev = np.clip(g / (sd * 3), -3, 3); R.append(r)
    d = pd.DataFrame(R); b = pd.DataFrame({p: S[p] for p in S}).astype(float); return d, b
def market():
    v, v3 = ybar("v2/y_VIX").close, ybar("v2/y_VIX3M").close; q = {k: ybar(f"v2/y_{k}").adj for k in ("HYG", "IEF", "TLT")}; n5 = lambda c: np.log(c / c.shift(5)) / (np.log(c).diff().rolling(60).std() * 5 ** .5); return pd.DataFrame(dict(vix=np.log(v), vixterm=np.log(v / v3), credit=n5(q["HYG"]), bonds=n5(q["TLT"])))
def full():
    A_, b = table(USED); N, _ = table(NEWF); H, _ = table(SHARE); br = b.mean(axis=1); M = market(); O = {}
    for k, d in dict(used=A_, funds=N, shares=H).items(): d["breadth"] = br.reindex(d.d).values; d = d.join(M, on="d"); d["y"] = d.res / d.risk; O[k] = d
    return O
def learner(tr, cols, pen=60.):
    """Ridge on completed dips. Clues ranked against the training dips; each training week counts once however many markets dipped in it."""
    X = tr[cols]; me, sd = X.mean(), X.std() + 1e-9; w = 1 / tr.groupby(pd.Grouper(key="d", freq="W")).d.transform("size"); z = lambda d: np.clip(((d[cols] - me) / sd).fillna(0), -3, 3).values; A_ = z(tr); y = np.clip(tr.y.values, -3, 3); mu = (w * y).sum() / w.sum(); W = w.values[:, None]; be = np.linalg.solve(A_.T @ (A_ * W) + pen * np.eye(len(cols)), A_.T @ (w.values * (y - mu))); return lambda d: mu + z(d) @ be, be
def walk(O, k, cols, y0=2008):
    """Prediction for each dip in table k by a learner that saw only used funds' dips completed before that year."""
    d = O[k]; P = pd.Series(np.nan, d.index); B = {}
    for y in range(y0, 2026): tr = O["used"][O["used"].end < pd.Timestamp(f"{y}-01-01")]; f, be = learner(tr, cols); i = d.d.dt.year == y; P[i] = f(d[i]) if i.any() else np.nan; B[y] = be
    return P, B
def weight(P, how):
    return (P > 0).astype(float) if how == "skip" else np.clip(1 + 4 * (P - P.expanding(60).mean().shift(1).fillna(P.mean() * 0 + .1)), 0, 2) if how == "size" else P * 0 + 1
def judge(d, w):
    """Weekly series of money made per dip slot, equal average money used."""
    ok = w.notna(); d, w = d[ok], w[ok]; w = w * (1 / w.mean()) if w.mean() > 0 else w; r0, r1 = d.res, d.res * w; raw = np.where(d.res < 0, -d.res * (1 - np.minimum(w * w.mean(), 1)), 0); G = lambda x: x.groupby(pd.Grouper(key="d", freq="W")).x.sum(); wk = lambda r: G(pd.DataFrame(dict(d=d.d, x=r))) / d.m.nunique(); x = wk(r1 - r0); u = (w > .5); return dict(dips=len(d), per_dip_all=100 * r0.mean(), per_dip_clone=100 * r1.mean(), gain_per_year=5200 * x.mean(), test=test(x, 52), corr=float(st.spearmanr(w, d.y)[0]) if w.std() > 0 else 0., losses_avoided=100 * float(-(d.res[~u & (d.res < 0)]).sum()) / len(d), profits_given_up=100 * float((d.res[~u & (d.res > 0)]).sum()) / len(d), share_taken=float(u.mean()))
def choose():
    O = full(); d = O["used"].sort_values("d"); O["used"] = d; d = d.reset_index(drop=True); O["used"] = d; R = {}
    R["counts"] = {k: [len(v), v.d.dt.to_period("W").nunique(), 100 * v.res.mean(), float((v.res > 0).mean())] for k, v in dict(used=d).items()}; R["clue_link_used"] = {c: [float(d[d.d >= "2008"].groupby(d.d.dt.year).apply(lambda q: st.spearmanr(q[c], q.y, nan_policy="omit")[0]).mean()), int((d[d.d >= "2008"].groupby(d.d.dt.year).apply(lambda q: st.spearmanr(q[c], q.y, nan_policy="omit")[0]) > 0).sum())] for c in SETS["all"]}
    for n, cols in SETS.items():
        P, B = walk(O, "used", cols)
        for how in ("skip", "size"): R[f"{n}, {how}"] = judge(d, weight(P, how).where(P.notna()))
    b = max((k for k in R if ", " in k), key=lambda k: R[k]["gain_per_year"]); json.dump(dict(finalist=b), open("dips_finalist.json", "w")); R["finalist"] = b; save("dips_practice", R)
def exam():
    n, how = json.load(open("dips_finalist.json"))["finalist"].split(", "); O = full(); O["used"] = O["used"].sort_values("d").reset_index(drop=True); R = {}
    for k in ("funds", "shares"): O[k] = O[k].sort_values("d").reset_index(drop=True); d = O[k]; P, _ = walk(O, k, SETS[n]); R[k] = judge(d, weight(P, how).where(P.notna())); R[k]["link_test"] = test(pd.Series((st.rankdata(P[P.notna()]) / P.notna().sum() - .5) * np.clip(d.y[P.notna()].values - d.y[P.notna()].mean(), -3, 3), d.d[P.notna()]).groupby(pd.Grouper(freq="W")).mean(), 52); y = d[P.notna()]; R[k]["dip_rule_itself"] = dict(per_dip=100 * y.res.mean(), since_2018=100 * y[y.d >= "2018"].res.mean())
    save("dips_exam", R)
TYPE = {"healthy correction": (.10, [1, 0, 0, 0]), "forced selling": (.35, [0, 1, 0, 0]), "liquidity drop": (.20, [0, 1, 1, 0]), "long bear market": (-.20, [-1, 0, 1, 0]), "worsening economy": (-.35, [-1, 0, 1, 1]), "crash then rebound": (.40, [0, 1.5, 1, 0]), "false recovery": (-.30, [0, -.5, 0, 1])}
def worlds(seed):
    """Dips of seven kinds; each leaves a noisy mark on four clues. Learner trained on the first 6 years, judged on the next 6. Noise 1 = clear marks, 3 = faint; 'none' = clues carry nothing; 'shift' = marks swap meaning half-way."""
    g = np.random.default_rng([seed, 62]); O = {}; mu = np.array([v[0] for v in TYPE.values()]); F_ = np.array([v[1] for v in TYPE.values()])
    for nm, noise in (("clear marks", 1.), ("faint marks", 3.), ("very faint marks", 6.), ("no marks", 0.), ("meaning changes", 1.)):
        L = []
        for _ in range(500):
            wk = 150; k = g.integers(0, 7, (2, wk)); X = [F_[k[h]] + max(noise, 1.) * g.standard_normal((wk, 4)) if noise else g.standard_normal((wk, 4)) for h in (0, 1)]
            if nm == "meaning changes": X[1] = -X[1]
            y = [mu[k[h]][:, None] + .8 * g.standard_normal((wk, 1)) + .6 * g.standard_normal((wk, 5)) for h in (0, 1)]; Y = y[0].mean(1); A_ = X[0]; be = np.linalg.solve(A_.T @ A_ + 12 * np.eye(4), A_.T @ (Y - Y.mean())); p = Y.mean() + X[1] @ be; w = (p > 0) * 1.; R_ = y[1].mean(1); a, b = R_.sum(), (R_ * w).sum(); q = (w / max(w.mean(), .01) - 1) * R_; L.append([a / wk, b / max(w.sum(), 1), -(R_[(w == 0) & (R_ < 0)]).sum() / wk, (R_[(w == 0) & (R_ > 0)]).sum() / wk, q.mean() / (q.std() + 1e-9) * wk ** .5 > 1.64])
        a = np.array(L, float); O[nm] = dict(zip(("all_dips", "chosen_dips", "loss_avoided", "profit_given_up", "accepted"), a.mean(0)))
    save(f"dips_worlds_{seed}", O)
if __name__ == "__main__": a = sys.argv[1:]; worlds(int(a[1])) if a[0] == "worlds" else globals()[a[0]]()
