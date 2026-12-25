"""Second reads of frozen rules: REV1-SIZE on reserve 4; the trend-day scores as a separate book (T1) on the reserve; ENGINE before costs and without the last-week book; digits for MI1-A-GOLD."""
import sys, io, contextlib
from lib import *; from lib import _s
from sklearn.linear_model import LogisticRegression, Ridge
O = {}; src = open("/home/user/mint/research/resolve153/teams/learn/code/exam3.py").read()
# --- REV1-SIZE, same code, reserve 4
i = src.index("P0 = pd.read_parquet"); j = src.index("for n, r in R.items(): print(\"REV1\""); ns = dict(globals()); ns["O"] = {}
k0, k1 = src.index("def evlink"), src.index("# ---------------------------------------------------------------- breakouts"); exec(src[k0:k1], ns)
for nm in ("new4", "coin"):
    NW = daily(nm); ns["NEW"] = NW if nm == "new4" else dict(NW, P=NW["P"].where(NW["liq"].rolling(30, min_periods=1).max() > 0).dropna(axis=1, thresh=400)); exec(src[i:j].replace("range(2005, 2026)", "range(2005 if %r == 'new4' else 2018, 2026)" % nm), ns); R = ns["R"]; O["REV1 " + nm] = R; print(nm, {k: (f"{v['best_minus_worst']:+.4f} ({v['se']:.4f}) p {v['p']:.4f} best {v['best']:+.3f} worst {v['worst']:+.3f} n{v['trades']}", sh(v["sized_minus_equal"])) for k, v in R.items() if "best_minus_worst" in v and v["trades"] > 300}, sl(R["link"]))
    N = ns["N"]; y = ((N.gross - .001) / N.sc).clip(-6, 6); mo = N.t0.dt.to_period("M").astype(str); T_ = {}
    for n, yy in (("inside each month", y - y.groupby(mo).transform("mean")), ("month averages only", y.groupby(mo).transform("mean"))):
        rk = N.rk.groupby(mo).rank(pct=True) if n[0] == "i" else N.rk; hi, lo = (rk > 2 / 3).values, (rk <= 1 / 3).values; yv = yy.values; v = yv[hi].mean() - yv[lo].mean(); inf = (yv - yv[hi].mean()) * hi / hi.sum() - (yv - yv[lo].mean()) * lo / lo.sum(); e = float(np.sqrt((pd.Series(inf).groupby(N.t0.dt.to_period("Q").astype(str).values).sum() ** 2).sum())); T_[n] = dict(value=float(v), se=e, p=float(st.norm.sf(v / e)))
    R["split"] = T_; R["share_of_score_spread_between_months"] = float(N.rk.groupby(mo).transform("mean").var() / N.rk.var()); print("   where it comes from", b.clean(T_), R["share_of_score_spread_between_months"])
    if nm == "new4": print("last weights", dict(zip(ns["PR"], ns["mod"].coef_.round(3))))
# --- trend-day scores as a separate book on the reserve
a0, a1 = src.index("def trend(nm"), src.index("f = full(\"2005-01-05\")"); exec("DV = daily('dev'); dev, new, coin = panel('dev'), panel('new'), panel('coin'); NEW, COIN = daily('new'), daily('coin')\n" + src[a0:a1], ns); f = ns["full"]("2005-01-05"); trend = ns["trend"]; G = groups() | {"reserve4": panel("new4")}
for g, nm, cr in (("all1", "new", 0), ("reserve4", "new4", 0), ("coins", "coin", 1)):
    p = G[g]; cols = np.isin(daily(nm)["P"].columns, p["m"]); t = np.where(p["live"], trend(nm, cr)[:, cols], np.nan); s, mm, ss = f(p); on = t > 0; z = pd.DataFrame(np.where(on, s, np.nan)); gaps = z.apply(lambda c: (lambda q: ((q - q.shift(1).rolling(104, min_periods=20).mean()) / q.shift(1).rolling(104, min_periods=20).std()).clip(-3, 3).reindex(c.index))(c.dropna())).values; Z = np.where(p["live"], np.nan_to_num(gaps), np.nan); s0 = max(T0("2005-01-05"), int(np.argmax(p["live"].sum(1) >= 5))); r = {n: alone(book(p, Z, c)[s0:]) for n, c in (("gross", 0.), ("net", 1.), ("doubled", 2.))}; r["link"] = link(np.where(on, s, np.nan), p["y"], start=s0); O["FULLMODEL T1 " + g] = r; print("FULLMODEL T1", g, {k: f"{r[k]['sr']:+.2f} ({r[k]['se']:.2f})" for k in ("gross", "net", "doubled")}, sl(r["link"]))
# --- success chance as a separate book, quarterly refits
cost4 = ns["cost4"] if "cost4" in ns else None
b0, b1 = src.index("cost4 = lambda"), src.index("for g, nm in ((\"all1\", \"new\"), (\"miners\", \"new\")):"); exec(src[b0:b1], ns); s5, marks, M_ = ns["s5"], ns["marks"], ns["M_"]; XQ = ns["XQ"]
for g, nm, cr in (("all1", "new", 0), ("reserve4", "new4", 0), ("coins", "coin", 1)):
    p = G[g]; cols = np.isin(daily(nm)["P"].columns, p["m"]); t = np.where(p["live"], trend(nm, cr)[:, cols], np.nan); on = t > 0; XX = np.nan_to_num(XQ(p)); PQ, PF = np.full(t.shape, np.nan), np.full(t.shape, np.nan)
    for q, a in enumerate(marks): e = marks[q + 1] if q + 1 < len(marks) else len(WED); x = XX[a:e].reshape(-1, XX.shape[2]); PQ[a:e] = M_[q][0].predict_proba(x)[:, 1].reshape(e - a, -1); PF[a:e] = M_[0][0].predict_proba(x)[:, 1].reshape(e - a, -1)
    zz = lambda S: np.where(p["live"], np.nan_to_num(pd.DataFrame(np.where(on, S, np.nan)).apply(lambda c: (lambda q: ((q - q.shift(1).rolling(104, min_periods=20).mean()) / q.shift(1).rolling(104, min_periods=20).std()).clip(-3, 3).reindex(c.index))(c.dropna())).values), np.nan); s0 = max(s5, int(np.argmax(p["live"].sum(1) >= 5))); a, z = zz(PQ), zz(PF); r = {n: alone(book(p, a, c)[s0:]) for n, c in (("gross", 0.), ("net", 1.), ("doubled", 2.))}; r["learned_minus_frozen"] = bothbooks(p, a, z, s0); O["U3 T1 " + g] = r; print("U3-LEARN T1", g, {k: f"{r[k]['sr']:+.2f} ({r[k]['se']:.2f})" for k in ("gross", "net", "doubled")}, "learned-frozen", sh(r["learned_minus_frozen"]))
# --- ENGINE again: before costs, and without the books that trade most
s4 = open("/home/user/mint/research/resolve153/teams/learn/code/exam4.py").read(); s4 = s4[s4.index("p = groups()[\"shares\"]; X ="):]; s4 = s4.replace("for cm in (1., 2.)}; f0", "for cm in (0., 1., 2.)}; f0").replace('save("daily", O)', "")
for tag, code in (("as registered", s4), ("without the last-week book", s4.replace("z(-X[\"w1\"]), z(-X[\"m1\"])", "z(-X[\"m1\"])").replace("s / 8", "s / 7").replace("min_count=8", "min_count=7"))): n2 = dict(globals()); n2["O"] = {}; exec(code, n2); m_ = n2["m_"]; c0 = compare(m_(0, 0.), m_(1, 0.)); O["ENGINE " + tag] = dict(net=n2["O"]["ENGINE"], gross=c0); print("ENGINE", tag, "before costs", sh(c0))
d = json.load(open(f"{W_}/out/trades.json")); save("second", O)
