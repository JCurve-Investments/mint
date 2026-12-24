"""C2, attack on the KuCoin or Hyperliquid result (after the main numbers): realistic costs, the legs' jumps, exits when a coin dies, year by year at doubled costs, how much money fits, random coins as placebo. usage: c2x.py kc hl"""
from c2 import *
for v in sys.argv[1:]:
    D = venue(v); R0, L0 = run(D); F, P, V = D; n1 = net(L0, .0015, 1.); med = V.rolling(30, min_periods=20).median().shift(1); o = {}
    L0 = L0.reset_index(drop=True); n1 = net(L0, .0015, 1.); size = np.array([med[c].get(t, np.nan) for c, t in zip(L0.c, L0.t)]); L0["usd"] = size
    # slippage by size: .02% a leg above $20m a day, .05% at $5 to 20m, .10% at $1 to 5m, .20% below; both legs, in and out
    sl = np.select([size >= 2e7, size >= 5e6, size >= 1e6], [.0002, .0005, .001], .002); real_ = L0.fund + L0.px - L0.bill - 2 * (.0011 + 2 * sl); o["costs by coin size"] = tq(real_, L0.t)
    for a, b in ((5e5, 1e6), (1e6, 5e6), (5e6, 2e7), (2e7, 1e12)): z = (size >= a) & (size < b); o[f"usd {a:.0e} to {b:.0e}"] = tq(real_[z], L0.t[z]) if z.sum() > 30 else None
    y = L0.t.dt.year; o["by_year_by_size_costs"] = {int(q): [100 * float(real_[y == q].mean()), int((y == q).sum())] for q in sorted(y.unique())}; o["since 2022"] = tq(real_[y >= 2022], L0.t[y >= 2022]); o["last 12 months"] = tq(real_[L0.t >= "2024-07-01"], L0.t[L0.t >= "2024-07-01"])
    q = R0[R0.on > 0]; o["days the clip of 20% was hit"] = int((q.px.abs() >= .1999).sum()); o["worst single day %"] = 100 * float((q.px + q.fund).min()); o["single-leg day moves above 40% while in"] = int(sum((P[c].pct_change(fill_method=None).reindex(g.index).abs() > .4).sum() for c, g in q.groupby("c")))
    o["positions open at the coin's last day"] = int(sum(g.on.iloc[-1] > 0 and g.index[-1] < pd.Timestamp("2025-06-25") for _, g in R0.groupby("c")))
    o["share of trades on the side: sell Binance"] = float((q.groupby(["c", "e"]).p.first() > 0).mean()); o["median trade"] = 100 * float(real_.median()); o["share of trades above 0"] = float((real_ > 0).mean()); o["days until 2x leverage pays both legs"] = None
    best = real_.groupby(L0.c).sum().nlargest(3).index; z = ~L0.c.isin(best); o["without best three"] = tq(real_[z], L0.t[z])
    # book at size-based costs: at most 20% a pair, the 100% bill
    X = R0.copy(); X["d"] = X.index; m2 = med.stack(); k = pd.MultiIndex.from_arrays([X.d, X.c]); u = m2.reindex(k).fillna(0).values; s2 = np.select([u >= 2e7, u >= 5e6, u >= 1e6], [.0002, .0005, .001], .002); X["y"] = X.fund + X.px - X.bill - X.tr * (.0011 + 2 * s2); d = X.groupby(level=0).y.sum(); n = X.on.groupby(level=0).sum(); x = (d * np.minimum(.2, 1 / n.clip(lower=1)))[L0.t.min():"2025-06-26"]; m = B0.reindex(x.index).dropna(); x = x[m.index]; f = fair(m + .2 * x, m, c0.reindex(x.index), B=1000)
    o["book"] = dict(pct_a_year=float(36500 * x.mean()), sharpe=float(x.mean() / x.std() * 365 ** .5), worst_fall=100 * float(mdd(x)), link=float(x.corr(m)), added_at_20pct=float(.2 * 36500 * x.mean()), gain=f["equal_vol_gain_pts"], se=f["equal_vol_se"], by_year={int(a): 100 * float(b) for a, b in x.groupby(x.index.year).sum().items()}); x.to_csv(f"{OUT}/xfund_{v}_sizecosts.csv", header=["r"])
    print(v); [print("  ", a, json.dumps(clean({"v": b}))[6:-1]) for a, b in o.items()]; json.dump(clean(o), open(f"{OUT}/c2x_{v}.json", "w"), indent=1)
