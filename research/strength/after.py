"""After the Devil's review: (1) all identifiable costs, (2) trading of the 'own strength' version measured, (3) the frozen file for the combined comparison."""
from core import *
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import main as M_
from turnover import frame
res, T, D, cal = M_.res, M_.T, M_.D, M_.cal; b = res.b; O = {}
EXTRA = 3.4 * .001 + .005      # resizing 3.4 units a year at .10%, plus .5% a year a broker keeps on margin and short-sale money (assumption)
def bk(level, extra=0., per_country=None): return cal(daily_book(D - pd.Series({c: (yearly_cost(c, level, T) + extra) / 252 for c in D}), D)[0])
f = bk("base", EXTRA); g = bk("none"); h = bk("heavy", EXTRA); j = res.judge(g, f, h, late=f.shift(1).fillna(0)); a = j.pop("account"); m = b.mint()["best"][a.index]; j["since_jul_2020"] = b.gain(m["2020-07":], a["2020-07":]); O["plain rule, all identifiable costs"] = j
print("all costs", {k: j[k] for k in ("eq_pp", "se", "lo", "hi", "p", "x2cost_pp", "capital_share", "sharpe_mint", "sharpe_new", "worst_fall_mint", "worst_fall_new", "raw_pp", "since_jul_2020", "by_year")})
# 'own strength': 36-month regression on market, size and value of the country, residual 12-1, its own trading
P, K = frame(); r = P.pct_change(fill_method=None).clip(-.5, .5); r.index = me(r.index); mk = market(); sz, vl = jkp("market_equity", minn=5), jkp("be_me", minn=5); loc = dict(GB="gbr", DE="deu", FR="fra", JP="jpn", AU="aus", CA="can", CH="che", US="usa", SE="swe", ES="esp"); U = {}
for g_, c in loc.items():
    cols = K.index[K == "share_" + g_]; X = pd.concat([mk[c], sz[c], vl[c]], axis=1).reindex(r.index); X.columns = list("msv"); S = pd.DataFrame(np.nan, r.index, cols)
    for t in range(36, len(r)):
        Y = r[cols].iloc[t - 35:t + 1]; Z = X.iloc[t - 35:t + 1]
        if Z.isna().any().any(): continue
        ok = Y.columns[Y.notna().all()]
        if len(ok) < 5: continue
        A = np.c_[np.ones(36), Z.values]; y = Y[ok].values; e = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]; q = e[24:35]; S.iloc[t, S.columns.get_indexer(ok)] = q.sum(0) / e.std(0)
    def tn(sig):
        k = sig.rank(axis=1, pct=True); tot = 0; rr = r[cols].fillna(0)
        for side in (k > 2 / 3, k <= 1 / 3): w = side.astype(float); w = w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0); q = w.shift(1) * (1 + rr); q = q.div(q.sum(axis=1).replace(0, np.nan), axis=0).fillna(0); tot = tot + (w - q).abs().sum(axis=1)
        return float(tot[S.dropna(how="all").index[2]:].mean() * 12)
    U[g_] = (tn(S), tn(np.log(P[cols].set_axis(r.index).shift(1) / P[cols].set_axis(r.index).shift(12))))
O["own_strength_trading"] = {k: v[0] for k, v in U.items()}; tv = float(np.median([v[0] for v in U.values()])); O["own_strength_trading_median"] = tv; print("trading own strength", tv, "plain on same groups", np.median([v[1] for v in U.values()]))
R = jkp("resff3_12_1").reindex(columns=SHORTABLE); mm = b.mint()["best"].resample("ME").sum(); mm.index = me(mm.index)
for lv, ex in (("none", 0), ("light", 0), ("base", 0), ("base", EXTRA), ("heavy", 0)):
    for nm, Q, tt in (("own strength", R, tv), ("plain", jkp().reindex(columns=SHORTABLE), T)):
        x = book(Q - pd.Series({c: (yearly_cost(c, lv, tt) + ex) / 12 for c in SHORTABLE})); v = book(Q); s = x["2015-09":]; z = mm.reindex(s.index); k = .2 * z.std() / s.std(); w = b.gain(z, z + k * s, ppy=12, L=6); O[f"monthly, {nm}, {lv}{' + extras' if ex else ''}"] = dict(w, own_2015=boot_sr(x["2015":]), own_to_2014=boot_sr(x["1990":"2014"])); print(f"monthly {nm} {lv} {ex:.4f}: beside MINT {w['gain']:+.2f} ({w['se']:.2f}); own 1990-2014 {boot_sr(x['1990':'2014'])['sr']:.2f}, 2015+ {boot_sr(x['2015':])['sr']:.2f} ({boot_sr(x['2015':])['se']:.2f})")
save("after_review", O)
F = "/mnt/project-files/final109"; os.makedirs(F, exist_ok=True); n, cap, c = res.stream(f); assert n.index.max() < END
pd.DataFrame({"date": n.index.strftime("%Y-%m-%d"), "book_return_after_costs": f.reindex(n.index).fillna(0).round(8).values, "mint": m.reindex(n.index).round(8).values, "mint_plus_book": n.round(8).values}).to_csv(f"{F}/fund_momentum.csv", index=False)
json.dump(clean(dict(code="FUND-MOMENTUM", status="research exhausted", meaning="positive but unproven; free history cannot settle it", version="plain 12-1 month rule, 18 countries where shares can be borrowed, monthly", gain_points_a_year_equal_risk=j["eq_pp"], error=j["se"], range90=[j["lo"], j["hi"]], p=j["p"], gain_without_resizing_and_financing=.82, gain_before_costs=1.63, gain_heavy_costs=j["x2cost_pp"], since_jul_2020=j["since_jul_2020"], risk_level="20% of MINT's risk, sized from past days (res.stream)", share_of_account=dict(bought=cap, sold=cap), window=j["window"], sharpe_mint=j["sharpe_mint"], sharpe_with_book=j["sharpe_new"], worst_fall_mint=j["worst_fall_mint"], worst_fall_with_book=j["worst_fall_new"], columns="book_return_after_costs is above T-bills for one unit bought and one sold, before sizing; mint_plus_book is raw (not rescaled to MINT's risk)")), open(f"{F}/fund_momentum.json", "w"), indent=1)
