"""Shown figures without p-values. usage: extra.py coins|exec|value"""
import sys; sys.path.insert(0, "/home/user/wt/res/research/resurrect/dips_income")
from panel import *
import importlib.util as iu; sp_ = iu.spec_from_file_location("common", "/home/user/wt/res/research/resurrect/common.py"); Cm = iu.module_from_spec(sp_); sp_.loader.exec_module(Cm); sys.modules["common"] = Cm   # an older common.py is on the path
HD = "/home/user/wt/res/research/resurrect/dips_income"
def coins():
    """Dips on coins with a perpetual, split by funding over the past 3 days and by its fall (longs being closed out)."""
    C, V, Fu, S, SQ = T.panel(); f3, f30 = Fu.rolling(3).mean() * 365, Fu.rolling(30, min_periods=20).mean() * 365; U = SQ.rolling(30, min_periods=20).median().rank(axis=1, ascending=False) <= 60; l = np.log(S); r = l.diff(); s = r.rolling(60, min_periods=40).std(); f = (l - l.shift(5)) / (s * 5 ** .5); up = S > S.rolling(200).mean(); g = up & (f < -1) & U; g = g & ~g.shift(1, fill_value=False); y = S.shift(-6) / S.shift(-1) - 1; b = ((f < -1) & U).sum(axis=1) / U.sum(axis=1); i, j = np.nonzero(g.values); X = pd.DataFrame(dict(d=g.index[i], y=y.values[i, j], fund=f3.values[i, j], change=(f3 - f30).values[i, j], together=b.values[i])).dropna(); X = X["2020" <= X.d.dt.year.astype(str)]; O = dict(dips=len(X), months=int(X.d.dt.to_period("M").nunique()), all=100 * X.y.mean(), any_uptrend=100 * float(y.where(up & U)["2020-03-01":].stack().mean()))
    for n, k in {"funding negative": X.fund < 0, "funding fell most (stress), bottom half": X.change < X.change.median(), "falling together, top half": X.together > X.together.median()}.items(): e = (X.y - np.where(k, X.y[k].mean(), X.y[~k].mean())) * (k / k.sum() - (~k) / (~k).sum()); O[n] = dict(with_it=100 * X.y[k].mean(), without=100 * X.y[~k].mean(), n=int(k.sum()), error=100 * float((e.groupby(X.d.dt.to_period("M")).sum() ** 2).sum() ** .5))
    Cm.save(HD, "coins", O)
def exec():
    """Patient orders at the real turnover of the best system, on its own decision minutes, Nov 2019 to June 2025: a limit order at the decision price for 30 minutes, then an immediate order. Filled only if the price trades 0.01% through (minute lows and highs; a first version used minute closes, which charges the overshoot below the limit as a cost, and gave -0.30 a year)."""
    p = px6(); _, S = btc_books(p); m = pd.read_parquet(f"{ME}/btc1m_hl.parquet"); m = m[m.t < int(END.value // 6e10)]; c0 = int(m.t.iloc[0]); px = np.full(int(m.t.iloc[-1]) - c0 + 1, np.nan); px[m.t.values - c0] = m.c.values; px = pd.Series(px).ffill().values; lo, hi = px.copy(), px.copy(); lo[m.t.values - c0] = m.l.values; hi[m.t.values - c0] = m.h.values; O = {}; R = []; tot = {}
    for h, q in S.items():
        d = q.diff().fillna(q).loc[lambda z: z.abs() > 1e-9]
        for t, v in d.items():
            i = int(t.value // 6e10) - c0 - 1
            if 0 <= i < len(px) - 40:
                g = np.sign(v); P = px[i]; w = px[i + 1:i + 31]; f = (lo[i + 1:i + 31].min() < P * .9999) if g > 0 else (hi[i + 1:i + 31].max() > P * 1.0001); R.append((t, h, abs(v) / 4 * .5, g, f, 0. if f else g * (w[-1] / P - 1), g * (w[-1] / P - 1)))
    X = pd.DataFrame(R, columns="t h size side filled miss drift".split()); yrs = (END - X.t.min()).days / 365.25; O["orders"] = len(X); O["orders_per_year"] = len(X) / yrs; O["turnover_of_account_per_year"] = X["size"].sum() / yrs; O["filled"] = float(np.average(X.filled, weights=X["size"])); O["cost_when_missed_pct"] = 100 * float(np.average(X.miss[~X.filled], weights=X["size"][~X.filled])); O["worst_miss_pct"] = 100 * float(X.miss.max())
    for n, (mk, tk) in {"Deribit 0.015/0.035": (.00015, .00035), "Kraken or Binance 0.02/0.05": (.0002, .0005)}.items():
        X["save"] = tk - np.where(X.filled, mk, tk + X.miss); z = X["save"] * X["size"]; mo = z.groupby(X.t.dt.to_period("M")).sum(); O[n] = dict(per_order_hundredths=1e4 * float(np.average(X["save"], weights=X["size"])), fee_part=1e4 * float(np.average(np.where(X.filled, tk - mk, 0), weights=X["size"])), points_a_year=100 * z.sum() / yrs, error=100 * float(mo.std() * len(mo) ** .5) / yrs, by_year={int(y): round(100 * float(v.sum()), 3) for y, v in z.groupby(X.t.dt.year)})
    G = gold_book(gold_px(), np.ones(len(gold_px())))[1]["2015":]; O["gold_turnover_of_account_per_year"] = float(G.diff().abs().sum() * .5 / (len(G) / 252)); O["gold_most_that_could_be_saved_points"] = 100 * O["gold_turnover_of_account_per_year"] * .0005; O["bitcoin_if_trading_were_free_points"] = 100 * O["turnover_of_account_per_year"] * .001
    Cm.save(HD, "exec", O)
def value():
    """What the spread-out dips would add, and how much an extra stream must earn."""
    import mix as M; O = {}; X = pd.read_parquet(f"{ME}/streams.parquet"); b = M.B
    for n in ("dips_new_shares", "dips_new_shares_breadth"): x = cal(pd.read_parquet(f"{ME}/{n}.parquet").iloc[:, 0]); x = x - TB.reindex(x.index).fillna(0) * .157; z = M.mixone(x["2005":]); O[n] = dict(sharpe_since_2015=Cm.sharpe(x["2015":]), sharpe_since_2018=Cm.sharpe(x["2018":]), link=float(b.corr(x.reindex(b.index).fillna(0)))) | {f"added_{int(100 * s)}%": {k: Cm.gain(b, M.add(z, s))[k] for k in ("gain", "se")} for s in (.1, .2)}
    r = .14; f = lambda a, s: 14.2 * (((a * a + s * s - 2 * r * a * s) / (1 - r * r)) ** .5 - a); O["most an extra stream can add at the best share, by its Sharpe (best system 1.83 / 1.2)"] = {s: [f(1.83, s), f(1.2, s)] for s in (.3, .5, .75, 1.)}; c = pd.read_parquet(f"{ME}/combination.parquet").iloc[:, 0]; O["combination"] = dict(per_year_at_equal_risk=36500 * (c * b.std() / c.std()).mean(), best=36500 * b.mean()); w = b.nsmallest(20).index; z = pd.read_parquet(f"{ME}/mix.parquet").mix; O["mix on the best system's 20 worst days, % at 10% risk"] = [100 * z[w].mean(), 100 * z.std() / 20 ** .5]; Cm.save(HD, "value", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
