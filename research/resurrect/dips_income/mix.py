"""The one combination rule and its judgement. usage: mix.py"""
import os, sys, json; sys.path.insert(0, "/home/user/wt/res/research/resurrect")
from common import *
H = os.path.dirname(os.path.abspath(__file__)); ME = f"{RAW}/dips_income"; ann = 365 ** .5
G = json.load(open(f"{ME}/group_map.json")) if os.path.exists(f"{ME}/group_map.json") else None; GX = json.load(open(f"{ME}/gross.json"))
rd = lambda n: pd.read_parquet(f"{ME}/{n}.parquet")
def lev(x, cap): v = x.rolling(365, min_periods=180).std().shift(2) * ann; return (.1 / v.clip(lower=1e-4)).clip(upper=cap)
def mix(X, how="rule", K=10., drop=()):
    """Returns the mix at about 10% risk and the money held in each stream (times its own unit)."""
    X = X.drop(columns=list(drop)); L = pd.DataFrame({s: lev(X[s].dropna(), 5).reindex(X.index) for s in X}); Y = X * L; W = pd.DataFrame(0., X.index, X.columns); S = {}
    for y in range(2005, 2026):
        k = X[:f"{y - 1}-12-30"]; T_ = k.count() / 365.25; ok = (T_ >= 1) & Y[f"{y}-01-01":f"{y}-12-31"].notna().any(); g = pd.Series({s: G[s] for s in X}); live = g[ok].value_counts(); m = 1 / g.map(live)
        if not ok.any(): continue
        if how == "rule": sh = (k.mean() / k.std() * ann)[ok]; T = T_[ok]; av = (sh * T).sum() / T.sum(); sc = (sh * T / (T + K) + av * K / (T + K)).clip(lower=0); w = sc * m[ok]
        elif how == "groups equal": w = m[ok]
        elif how == "streams equal": w = m[ok] * 0 + 1
        w = w / w.sum() if w.sum() > 0 else w; W.loc[f"{y}-01-01":f"{y}-12-31", w.index] = w.values; S[y] = w.round(3).to_dict()
    r = (Y * W).sum(axis=1); r = r[r.ne(0).cumsum() > 0]; q = lev(r, 3); q = q.where(q.notna(), 1.); return r * q, (W * L).reindex(r.index).mul(q, axis=0), S
B = best("2015-01-01").best; VB = B.std() * ann
def add(z, share=.2, b=B): z = z.reindex(b.index).fillna(0); return (1 - share) * b + share * z * (VB / .1)
def dbl(X2, M):
    """Mix with the weights of the plain run and the returns at doubled cost."""
    return (X2[M.columns].reindex(M.index) * M).sum(axis=1)
def yr(x): return {int(y): round(100 * float(v.sum()), 1) for y, v in x.groupby(x.index.year)}
def main():
    X, X2, XL = rd("streams"), rd("streams_x2"), rd("streams_late"); z, M, S = mix(X); a = "2006-01-01"; O = {}; b = B; bb = z.reindex(b.index).fillna(0); y = add(z)
    O["C1"] = gain(b, y) | dict(sharpe=[sharpe(b), sharpe(y)], worst_fall=[drawdown(b), drawdown(y * b.std() / y.std())], link=float(b.corr(bb)), link_monthly=float(b.resample("MS").sum().corr(bb.resample("MS").sum())))
    O["C1"]["power"] = {t: power(t, O["C1"]["se"]) for t in (.5, 1, 2, 3, 5, 10)}; O["C1"]["years_for_1"] = years_needed(1, O["C1"]["se"], 10.5); e = y * b.std() / y.std() - b; O["C1"]["by_year"] = yr(e); bst = max(O["C1"]["by_year"], key=O["C1"]["by_year"].get); k = b.index.year != bst; O["C1"]["without_best_year"] = {str(bst): gain(b[k], y[k])["gain"]}; O["C1"]["2015-19, 2020 on"] = [gain(b[s], y[s])["gain"] for s in (slice(None, "2019-12-31"), slice("2020-01-01", None))]
    z6 = z[a:]; O["C2"] = mean_test(z6) | dict(vol=100 * z6.std() * ann, worst_fall=drawdown(z6), by_year=yr(z6), halves=[sharpe(z6[:"2015"]), sharpe(z6["2016":])], since_2018=sharpe(z6["2018":]), sharpe_se=float(mean_test(z6)["se"] / (100 * z6.std() * ann))); O["C2"]["power_true_sharpe_.3_.5"] = [power(t, O["C2"]["sharpe_se"]) for t in (.3, .5)]
    V = {}; t = lambda zz, sh=.2: dict(added=gain(b, add(zz, sh))["gain"], se=gain(b, add(zz, sh))["se"], alone=sharpe(zz[a:]), alone_since_2015=sharpe(zz["2015":]))
    V["share 10%"], V["share 30%"] = t(z, .1), t(z, .3); V["costs doubled (mix only)"] = t(dbl(X2, M)); V["one day late"] = t(dbl(XL, M)); V["shrink 5"], V["shrink 20"] = t(mix(X, K=5.)[0]), t(mix(X, K=20.)[0]); V["groups equal"], V["streams equal"] = t(mix(X, "groups equal")[0]), t(mix(X, "streams equal")[0])
    for s in X: V[f"without {s}"] = t(mix(X, drop=[s])[0])
    for g in sorted(set(G.values())): V[f"without group {g}"] = t(mix(X, drop=[s for s in X if G[s] == g])[0])
    V["without funding and coin trend"] = t(mix(X, drop=["funding_coins", "trend_coins"])[0]); V["without anything in coins"] = t(mix(X, drop=[s for s in X if s in ("funding_coins", "trend_coins", "dips_btc", "dips_coins", "rel_coins", "rel_losers", "turn_btc")])[0]); V["without today's-shares streams"] = t(mix(X, drop=["dips_s72"])[0])
    if os.path.exists(f"{ME}/funding_filtered.parquet"): F_ = rd("funding_filtered"); Z = X.copy(); Z["funding_coins"] = F_.r.reindex(X.index); Z2 = X2.copy(); Z2["funding_coins"] = F_.r2.reindex(X.index); zz, MM, _ = mix(Z); V["coin funding with THREE-1's later same-coin filters"] = t(zz); V["the same, costs doubled"] = t(dbl(Z2, MM))
    V["coin funding left out, costs doubled"] = (lambda q: t(dbl(X2, q[1])))(mix(X, drop=["funding_coins"]))
    if os.path.exists(f"{ME}/funding_low.parquet"): Z = X.copy(); Z["funding_coins"] = rd("funding_low").r.reindex(X.index); V["funding at 35% of history"] = t(mix(Z)[0])
    O["variants"] = V; O["weights"] = {y: S[y] for y in (2006, 2010, 2015, 2020, 2025) if y in S}
    gx = pd.Series({s: (GX[s] if GX[s] == GX[s] else 2.) for s in M}); gr = (M * gx).sum(axis=1) * .2 * VB / .1; O["gross_of_account_added"] = dict(mean=float(gr["2015":].mean()), p95=float(gr["2015":].quantile(.95)), by_group={g: float((M[[s for s in M if G[s] == g]] * gx[[s for s in M if G[s] == g]]).sum(axis=1)["2015":].mean() * .2 * VB / .1) for g in set(G.values())})
    w = b.resample("MS").sum(); lo = w.nsmallest(round(len(w) * .2)).index; T = {}
    for s in list(X) + ["MIX"]:
        x = (z[a:] if s == "MIX" else X[s].dropna()); n = len(x); mb = x.reindex(b.index).resample("MS").sum(min_count=15); j = mb.notna(); u = (x * .1 / (x.std() * ann)).resample("MS").sum(); l2 = [q for q in lo if q in u.index]; v = x.std() * ann; d2 = (X2[s] if s != "MIX" else dbl(X2, M)).reindex(x.index); mt = mean_test(x); nb = b[b.index >= x.index[0]]; ad = add((z if s == "MIX" else mixone(X[s])), .1 if s != "MIX" else .2, nb)
        T[s] = dict(group=G.get(s, ""), first=str(x.index[0].date()), pa=100 * 365 * x.mean(), vol=100 * v, sharpe=sharpe(x), se=mt["se"] / (100 * v), p=mt["p"], half1=sharpe(x[:n // 2]), half2=sharpe(x[n // 2:]), before2018=sharpe(x[:"2017"]) if (x.index < "2018").sum() > 300 else None, since2018=sharpe(x["2018":]), cost2=sharpe(d2), link=float(mb[j].corr(w[j])), worst_months=100 * float(u[l2].mean()), n_worst=len(l2), other_months=100 * float(u[[q for q in u.index if q in w.index and q not in lo]].mean()), fall_at_10=100 * drawdown(x * .1 / v), marginal=gain(nb, ad)["gain"], marginal_se=gain(nb, ad)["se"], by_year=yr(x))
    O["streams"] = T; C = X["2020-09-01":].resample("W").sum().corr(); O["mean_link_between_streams_weekly_2020on"] = float((C.values.sum() - len(C)) / (len(C) * (len(C) - 1))); c = np.linalg.eigvalsh(C.fillna(0)); O["independent_streams"] = float(c.sum() ** 2 / (c ** 2).sum())
    save(H, "income", O); z.to_frame("mix").to_parquet(f"{ME}/mix.parquet"); y.to_frame("best_plus_mix").to_parquet(f"{ME}/combination.parquet")
    print(pd.DataFrame(T).T.drop(columns="by_year").to_string()); print(pd.DataFrame(V).T.to_string())
def mixone(x): x = x.dropna(); return (x * lev(x, 5)).fillna(0)
if __name__ == "__main__": main()
