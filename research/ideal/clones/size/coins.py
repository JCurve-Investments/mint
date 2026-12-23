"""COINS-1: the frozen spike lesson on other coins, scored once. See PREREG_COINS.md."""
import json, math, sys
import numpy as np, pandas as pd
import size as S
RULE = np.r_[S.OLD[:4], 1.8, 0.0, S.OLD[6:]]; ann = 365 ** .5; sharpe = lambda x: x.mean() / x.std() * ann
def book(rule, D, W, cm=1.0):
    N = {}
    for s, g in D:
        ix = pd.date_range(g.date.iloc[0], g.date.iloc[-1]); c = g.set_index("date").c.reindex(ix).ffill().values
        if len(c) < 200: continue
        Q = S.prep("btc", c, c, c, np.r_[False, np.ones(len(c) - 1, bool)], np.full(len(c), .03 / 365)); Q["c"][0] = .0015; N[s] = pd.Series(S.go(Q, S.sizes(Q, rule), cm=cm)[1], ix)
    N = pd.DataFrame(N).reindex(W.index).fillna(0); w = W.reindex(columns=N.columns).fillna(0); return (N * w).sum(axis=1), N
if __name__ == "__main__":
    A = pd.read_parquet(f"{sys.argv[1]}/coins.parquet"); assert A.date.max() <= pd.Timestamp("2025-06-30"); A = A.sort_values(["s", "date"]); k = (A.groupby("s").date.diff().dt.days >= 3).groupby(A.s).cumsum(); A["s"] = A.s + k.map(lambda i: f"#{i}" if i else ""); D = list(A.groupby("s"))
    V = A.pivot(index="date", columns="s", values="qv"); med = V.rolling(90, min_periods=90).median(); age = V.notna().cumsum(); days = pd.date_range("2018-01-01", "2025-06-30"); W = pd.DataFrame(0.0, days, V.columns)
    for m in pd.date_range("2018-01-01", "2025-06-01", freq="MS"):      # picked with volume known the day before the month starts
        p = m - pd.Timedelta(days=1); v = med.loc[p].where((age.loc[p] >= 200) & V.loc[p].notna()).dropna().nlargest(30); W.loc[(days >= m) & (days < m + pd.offsets.MonthBegin(1)), v.index] = 1 / max(len(v), 1)
    if "universe" in sys.argv: print((W > 0).sum(axis=1).groupby(W.index.year).mean(), (W > 0).any().sum(), "coins used"); sys.exit()
    o, No = book(S.OLD, D, W); n, Nn = book(RULE, D, W); o2, n2 = book(S.OLD, D, W, 2.0)[0], book(RULE, D, W, 2.0)[0]; x, y = o.values, n.values; g = lambda a, b: 100 * (sharpe(b) - sharpe(a)) * a.std() * ann
    yr = days.year.values; Y = {int(k): round(g(x[yr == k], y[yr == k]), 2) for k in np.unique(yr)}; G = g(x, y); best = max(Y, key=Y.get); wo = g(x[yr != best], y[yr != best])
    rng = np.random.default_rng(78); L, T = 91, len(x); st = rng.integers(0, T - L, (10000, T // L + 1)); b = np.array([g(x[j], y[j]) for j in ((s[:, None] + np.arange(L)).ravel()[:T] for s in st)]); p = float((b - b.mean() >= G).mean())
    q = y * x.std() / y.std(); dd = lambda a: round(-100 * float(S.F.maxdd(a[None])[0]), 1); U = [(g(No[s][W[s] > 0].values, Nn[s][W[s] > 0].values)) for s in W.columns if (W[s] > 0).sum() > 180 and s in No and No[s][W[s] > 0].std() > 0 and Nn[s][W[s] > 0].std() > 0]
    R = dict(gain=round(G, 2), se=round(float(b.std()), 2), smallest_reliable_gain=round(2.5 * float(b.std()), 2), p=round(p, 4), by_year=Y, years_better=f"{sum(v > 0 for v in Y.values())}/{len(Y)}", gain_without_best_year=round(wo, 2), sharpe=[round(sharpe(x), 2), round(sharpe(y), 2)],
             yearly_return=[round(100 * float(np.prod(1 + a) ** (365 / T) - 1), 2) for a in (x, y, q)], worst_fall=[dd(x), dd(y), dd(q)], vol=[round(100 * a.std() * ann, 1) for a in (x, y)], gain_double_costs=round(g(o2.values, n2.values), 2), coins_better=f"{sum(u > 0 for u in U)}/{len(U)}", coins_used=int((W > 0).any().sum()))
    R["pass"] = bool(G > 0 and p < .05 and sum(v > 0 for v in Y.values()) >= 5 and wo > 0); json.dump(R, open(f"{S.HERE}/out/coins.json", "w"), indent=1); print(json.dumps(R, indent=1))
