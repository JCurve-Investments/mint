"""After looking: attacks on our own leads. usage: checks.py strength|btc|tail"""
import sys; A = sys.argv[1:]; sys.argv = sys.argv[:1] + ["all"]
import income as X; from income import *
def strength_():
    P, C, G = sharepanel()
    def one(E, H, cm=1., n=252, skip=21): R = E.pct_change(fill_method=None).clip(-.5, .5); v = R.rolling(60, min_periods=40).std(); s = (np.log(E.shift(skip)) - np.log(E.shift(n))) / v; r = inrank(s, H); w, q = ((r > 2 / 3) / v).fillna(0), ((r <= 1 / 3) / v).fillna(0); Wt = monthly(.5 * w.div(w.sum(axis=1), axis=0).fillna(0) - .5 * q.div(q.sum(axis=1), axis=0).fillna(0)); z = lag2(Wt, R, .0005, cm) - Wt.shift(2).abs().sum(axis=1).fillna(0) / 2 * .005 / 252; z = z[z.ne(0).cumsum() > 0]; return z / z.expanding(250).std().shift(1) * .1 / 252 ** .5
    r = lambda z: (lambda q: {k: round(q[k], 3) for k in ("sr", "se")})(res.sr(cal(z.dropna()))); O = {"all": r(one(C, G)), "placebo: strength 36 to 24 months ago": r(one(C, G, n=756, skip=504)), "placebo: 24 to 12 months ago": r(one(C, G, n=504, skip=252))}; nu = [m for m in C if G[m] != "share_US"]; O["without the US list"] = r(one(C[nu], G[nu])); O["without the US list, cost .10% a side"] = r(one(C[nu], G[nu], 2.)); O["without the US list, from 2015"] = r(one(C[nu], G[nu]).dropna()["2015":]); O["without the US list, placebo 36 to 24"] = r(one(C[nu], G[nu], n=756, skip=504))
    for g in sorted(G.unique()): k = list(G.index[G == g]); O[g] = r(one(C[k], G[k])) if len(k) >= 5 else None
    y = pd.read_parquet(f"{b.RAW}/tech1/yahoo.parquet", columns=["date", "adj", "m", "kind"]); y = y[(y.kind == "share") & (y.date < END)]; U = bd(y.pivot_table(index="date", columns="m", values="adj")); U.index = U.index.astype("datetime64[ns]"); H = pd.Series("us", U.columns); O["261 US shares of the old file (used before)"] = r(one(U, H)); O["the same, from 2015"] = r(one(U, H).dropna()["2015":]); O["the same, placebo 36 to 24"] = r(one(U, H, n=756, skip=504)); dump("chk_strength", O); print(json.dumps(O, indent=0))
def btc_():
    c = pd.read_csv(f"{b.RAW}/income/cm_btc.csv", index_col=0, parse_dates=True).iloc[:, 0]; c = c["2011-01-01":"2015-07-19"].dropna(); r = c.pct_change().fillna(0); v = np.sqrt((r ** 2).ewm(alpha=.034, adjust=False).mean()); s = np.minimum(.4 / (v * 365 ** .5), .85); O = {}
    def run(f, cm=1.): w = (f * s).shift(1).fillna(0); return (w * (r - TB.reindex(c.index).values) - w.diff().abs().fillna(0) * .001 * cm)["2011-04-15":]
    h = run(1.)
    for n in (10, 20, 30, 45, 60, 90): x = run((c > c.shift(n)).astype(float)); j = joint({"a": sums(x, h), "b": sums(x, h)}, 365); O[n] = dict(value=j["value"], se=j["se"], sharpe=b.sharpe(x), hold=b.sharpe(h))
    j2 = joint({"a": sums(run((c > c.shift(30)).astype(float), 2.), run(1., 2.)), "b": sums(run((c > c.shift(30)).astype(float), 2.), run(1., 2.))}, 365); O["30, doubled costs"] = dict(value=j2["value"], se=j2["se"]); dump("chk_btc", O); print(json.dumps(b.clean(O)))
def tail_():
    M = b.mint(); O = {}
    for k in ("REV1-TRAIL", "SCALE1-TIME", "SCALE1-PROOF", "BEHIND-HALF", "TM-BTCOTH"):
        n = res.old_series(k); h = json.load(open(f"/home/user/mint/research/p226/teams/trend/entries/{k}.json"))["real"]["holding_against_mint"]; tw = b.multiply(**{dict(btc="mb", gold="mg")[a]: pd.Series(v, M.index) for a, v in h.items()})[0].reindex(n.index); L = 91; K = len(n) // L; a, t = n.values[:K * L].reshape(K, L), tw.values[:K * L].reshape(K, L); g = np.random.default_rng(3); D_ = []
        def st_(x): m = x.reshape(-1, 30)[: len(x) // 30] if len(x) % 30 == 0 else x[:len(x) // 30 * 30].reshape(-1, 30); s = np.sort(m.sum(1)); return -s[:max(1, round(.05 * len(s)))].mean(), -b.drawdown(x)
        for _ in range(2000): i = g.integers(0, K, K); x, y = st_(a[i].ravel()), st_(t[i].ravel()); D_.append((x[0] - y[0], x[1] - y[1]))
        D_ = np.array(D_); x, y = st_(n.values), st_(tw.values); O[k] = dict(tail=100 * x[0], twin_tail=100 * y[0], worst_fall=100 * x[1], twin_worst_fall=100 * y[1], p_tail=float((D_[:, 0] >= 0).mean()), p_fall=float((D_[:, 1] >= 0).mean()))
    dump("chk_tail", O); print(json.dumps(b.clean(O), indent=0))
{"strength": strength_, "btc": btc_, "tail": tail_}[A[0]]()
