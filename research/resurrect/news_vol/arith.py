"""Shown only: what a better volatility forecast can add to sizing, risk kept on target under MINT's own rules, a fixed risk budget, execution hour. usage: arith.py"""
from nv import *
CAP = .85; P = books(); O = {}
def run(on, sd, r, cost, tgt, band, lag=0, cap=CAP):
    """Daily book: size target/sd, traded only on a change of signal or a gap above band; r is the return after the decision (lag sessions later). Returns daily net result and holding."""
    w = np.nan_to_num(on * np.minimum(tgt / sd, cap)); h = np.zeros(len(w)); c = np.zeros(len(w)); x = 0.; was = 0.
    for i in range(len(w)):
        if abs(w[i] - x) > band or on[i] != was: c[i] = cost * abs(w[i] - x); x = w[i]
        was = on[i]; h[i] = x
    if lag: h = np.r_[np.zeros(lag), h[:-lag]]
    return np.nan_to_num(h * r) - c, h
KEEP = []
def month_miss(h, rv, tgt, ix, mn=10):
    q = pd.Series(h ** 2 * rv, ix)[h > 0]; g = q.groupby(q.index.to_period("M")); m = np.log(g.mean() ** .5 / tgt)[g.count() >= mn]; KEEP.append(m.abs()); return float(m.abs().mean()), float(np.exp((m ** 2).mean() ** .5)), len(m)
for s, tgt, ppy, cost, lag, a in (("BTC", .4 / 365 ** .5, 365, .001, 0, "2020-01-01"), ("GOLD", .12 / 252 ** .5, 252, .0005, 1, "2012-01-01")):
    d, F = forecasts(s); F = F.copy(); F["HAR+option"] = F["HAR+option"].fillna(F.HAR); F["perfect, next day"] = d.rv.shift(-lag); F["perfect, next 5 days"] = d.rv.rolling(5).mean().shift(-4 - lag); F["fixed size"] = F.today[:a].median() if s == "BTC" else F.today[a:].median(); on = (P.on if s == "BTC" else pd.Series(P.gold_on, P.index)).reindex(d.index).fillna(0).astype(float).values
    if s == "GOLD":
        g = pd.read_csv(f"{OUTN}/gld.csv", index_col=0, parse_dates=True).adj; c = g.reindex(pd.date_range(g.index[0], g.index[-1])).ffill(); on = (c.rolling(50).mean() > c.rolling(200).mean()).reindex(d.index).astype(float).values
    k = (d.index >= a) & d.ret.notna(); r = np.expm1(d.ret.values); T = {}
    for band in (.2, 0.):
        for cp in ((CAP, 9.) if band == 0 else (CAP,)):
            B = {}
            for n in F: x, h = run(on, F[n].values ** .5, r, cost, tgt, band, lag, cp); B[n] = x[k]; mm = month_miss(h[k], d.rv.values[k], tgt, d.index[k]); T[f"{n} | band {band} cap {cp}"] = dict(per_year=100 * ppy * x[k].mean(), risk=100 * ppy ** .5 * x[k].std(), sharpe=sharpe(x[k], ppy), worst_fall=100 * drawdown(x[k]), worst_month=100 * float(pd.Series(x[k], d.index[k]).resample("ME").sum().min()), month_miss=mm[0], months=mm[2], turnover=float(np.abs(np.diff(h[k])).sum() / k.sum() * ppy), at_cap=float((h[k] >= cp - 1e-9)[h[k] > 0].mean()))
            mk = dict(zip(F, KEEP[-len(F.columns):]))
            for n in F:
                if n != "today": z = (mk["today"] - mk[n]).dropna(); w = mean_test(z.values, 1, 3); T[f"{n} | band {band} cap {cp}"].update(miss_smaller_by=w["mean"] / 100, miss_se=w["se"] / 100); yy = d.index[k].year; T[f"{n} | band {band} cap {cp}"]["gain_by_year"] = {int(a_): round(gain(B["today"][yy == a_], B[n][yy == a_], ppy, 30, 2)["gain"], 1) for a_ in np.unique(yy) if B["today"][yy == a_].std() > 0 and B[n][yy == a_].std() > 0}
                if n != "today": q = gain(B["today"], B[n], ppy); T[f"{n} | band {band} cap {cp}"].update(gain=q["gain"], se=q["se"], range90=q["range90"])
    e = {n: float((np.log(d.rv.shift(-lag) / F[n]) / 2)[k & (on > 0)].std()) for n in ("today", "HAR", "HAR+option")}; base = T["today | band 0.0 cap 9.0"]["per_year"]; T["formula"] = {n: dict(s=v, reward_lost_pct=100 * (1 - np.exp(-v * v / 2)), points_a_year_in_the_book=base * (np.exp((e["today"] ** 2 - v * v) / 2) - 1)) for n, v in e.items()}; T["formula"]["perfect"] = dict(points_a_year_in_the_book=base * (np.exp(e["today"] ** 2 / 2) - 1)); O[s] = T
save(HERE, "sizing", O); print()
for s in O: print(pd.DataFrame({k: v for k, v in O[s].items() if k != "formula"}).T.drop(columns=["range90", "gain_by_year"]).astype(float).round(3).to_string(), "\n", O[s]["formula"])
# fixed risk budget over the sleeves
x = best("2016-01-01", "2025-06-29"); (db, fb), (dg, fg) = forecasts("BTC"), forecasts("GOLD"); ms = pd.date_range("2016-02-01", "2025-06-01", freq="MS"); A = {}
vol = {"past 60 days of the sleeve": lambda t: x[["btc", "gold"]][t - 60 * D:t - D].std().values, "perfect, next month": lambda t: x[["btc", "gold"]][t:t + 29 * D].std().values, "holding times today's forecast": lambda t: hold(t, "today"), "holding times HAR": lambda t: hold(t, "HAR")}
def hold(t, k): b = P.btc.asof(t) * fb[k].asof(t) ** .5; g = P.gold.asof(t) * fg[k].asof(t - D) ** .5 * (252 / 365) ** .5; return np.array([b, g])
base = .5 * (x.btc + x.gold); tot = base["2016-02-01":].std()
for n, f in vol.items():
    W = pd.DataFrame(index=ms, columns=["b", "g"], dtype=float)
    for t in ms: v = np.maximum(np.nan_to_num(f(t)), [.004, .002]); w = 1 / v; W.loc[t] = np.minimum(w / w.sum() * 1.0, 1.)
    q = W.reindex(x.index).ffill().dropna(); y = q.b * x.btc[q.index] + q.g * x.gold[q.index] - .001 * q.diff().abs().sum(axis=1).fillna(0) * .5; b0 = base[q.index]; g0 = gain(b0.values, y.values); m = lambda z: float((z.groupby(z.index.to_period("M")).std() / z.std()).pipe(np.log).abs().replace(np.inf, np.nan).mean()); A[n] = dict(bitcoin_share=float(q.b.mean()), gain=g0["gain"], se=g0["se"], worst_fall_equal_risk=[100 * drawdown(b0), 100 * drawdown(y * b0.std() / y.std())], month_risk_uneven=[m(b0), m(y)])
A["carry"] = dict(per_year=36500 * x.carry.mean(), risk=100 * 365 ** .5 * x.carry.std(), bitcoin_book_risk=100 * 365 ** .5 * x.btc.std(), risk_share_of_account_pct=100 * float((.25 * x.carry.var()) / (.25 * (x.btc.var() + x.gold.var() + x.carry.var()))), inverse_risk_weight_of_carry=float((1 / x.carry.std()) / (1 / x[["btc", "gold", "carry"]].std()).sum())); save(HERE, "budget", A)
# execution hour
c = hours("BTC")["2020-01-01":]; v = (np.log(c.c).diff() ** 2).groupby((c.index - pd.Timedelta(hours=1)).hour).mean() ** .5; tv = float(P.btc["2020":].diff().abs().sum() / 5.5); sd = .035; rel = v / (v ** 2).mean() ** .5; half = .5
save(HERE, "hour", dict(calmest_hours={int(k): float(z) for k, z in rel.nsmallest(3).items()}, wildest_hours={int(k): float(z) for k, z in rel.nlargest(3).items()}, turnover_a_year=tv, volatility_part_of_cost_points_a_year_account=100 * half * tv * .02 * sd, saving_calmest_hour_points=100 * half * tv * .02 * sd * float(rel[[0, 6, 12, 18]].mean() - rel.min()), saving_if_that_cost_vanished=100 * half * tv * .02 * sd))
