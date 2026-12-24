"""Why it worked in 17 of 17 groups, and why it weakened. SAME and SHORTABLE sets, before costs unless said."""
from core import *
R = jkp(); mk = market(); O = {}; g17 = pd.DataFrame({g: R[v].mean(axis=1) for g, v in SAME.items()}); x = g17["1996":]
# how alike are the countries
C = x.corr(min_periods=60); up = C.values[np.triu_indices(17, 1)]; w, _ = np.linalg.eigh(C.fillna(C.stack().mean()).values); w = np.clip(w, 0, None); O["average_link_between_groups"] = float(np.nanmean(up)); O["first_common_part"] = float(w[-1] / w.sum()); O["separate_bets"] = float(w.sum() ** 2 / (w ** 2).sum())
S = {g: boot_sr(x[g]) for g in x}; O["groups"] = {g: dict(sr=S[g]["sr"], se=S[g]["se"], from_2015=boot_sr(x[g]["2015":])["sr"], pct_a_year=float(x[g].mean() * 1200)) for g in x}
# chance of 17 of 17 above zero if every group had the same true strength
rng = np.random.default_rng(1); n = 354; L = np.linalg.cholesky(C.fillna(.2).values + 1e-6 * np.eye(17)); q = {}
for t in (0., .1, .2, .3, .4, .5, .6): m = t / 12 ** .5 + (rng.standard_normal((4000, 17)) @ L.T) / n ** .5; q[t] = float((m > 0).all(1).mean())
O["chance_of_17_of_17_by_true_strength"] = q
us = R.usa; wld = x.drop(columns="US").mean(axis=1); z = pd.concat([us, wld], axis=1).dropna(); O["us_against_rest_link"] = float(z.corr().iloc[0, 1])
res_g = {}
for g in x.columns.drop("US"): a = pd.concat([x[g], us], axis=1).dropna(); a.columns = ["y", "u"]; be = a.cov().iloc[0, 1] / a.u.var(); res_g[g] = boot_sr(a.y - be * a.u)["sr"]
O["above_zero_after_removing_us_strength"] = [int(sum(v > 0 for v in res_g.values())), 16]
# concentrated in few names? placebo from the data set: returns 60 to 12 months back should not continue
P = jkp("ret_60_12"); pl = -pd.DataFrame({g: P[[c for c in v if c in P]].mean(axis=1) for g, v in SAME.items()})["1996":]; O["old_strength_60_12_groups_above_zero"] = int((pl.mean() > 0).sum())
# weakening
sh = R[SHORTABLE]; b_ = book(sh)["1990":]; 
def change(s, d): a, c = s[:pd.Timestamp(d) - pd.Timedelta(days=1)], s[d:]; A, B = boot_sr(a), boot_sr(c); e = np.hypot(A["se"], B["se"]); return dict(before=A["sr"], after=B["sr"], change=B["sr"] - A["sr"], se=float(e), p_two_sided=float(2 * st.norm.sf(abs(B["sr"] - A["sr"]) / e)))
O["change"] = {d: change(b_, d) for d in ("2000-01", "2009-01", "2015-01", "2020-07")}
O["five_years"] = {f"{y}-{y + 4}": dict(sr=boot_sr(b_[str(y):str(y + 4)])["sr"], pct=float(sh[str(y):str(y + 4)].mean(axis=1).mean() * 1200)) for y in range(1990, 2025, 5)}
e = b_["2015":] * 100; O["worst_months_since_2015"] = {str(k)[:7]: float(v) for k, v in e.nsmallest(6).items()}; O["best_months_since_2015"] = {str(k)[:7]: float(v) for k, v in e.nlargest(6).items()}; r20 = b_["2020-07":]; O["jul2020_without_3_worst"] = boot_sr(r20.drop(r20.nsmallest(3).index))["sr"]; O["jul2020_without_3_best"] = boot_sr(r20.drop(r20.nlargest(3).index))["sr"]
O["start_dates"] = {str(d)[:7]: boot_sr(b_[d:], B=300)["sr"] for d in pd.date_range("2012-01-31", "2023-01-31", freq="6ME")}
L3 = {c: legs(c) for c in SHORTABLE}; lo = pd.DataFrame({c: L3[c][3.0] - mk[c].reindex(L3[c].index) for c in L3}); so = pd.DataFrame({c: mk[c].reindex(L3[c].index) - L3[c][1.0] for c in L3})
O["sides_pct_a_year"] = {p: dict(bought_less_market=float(lo[a:b].mean(axis=1).mean() * 1200), sold_less_market=float(so[a:b].mean(axis=1).mean() * 1200)) for p, a, b in (("1990-2014", "1990", "2014"), ("2015-Jun 2020", "2015", "2020-06"), ("Jul 2020-2025", "2020-07", "2025"))}
O["sides_sr"] = {k: {p: boot_sr(book(v)[a:b])["sr"] for p, a, b in (("1990-2014", "1990", "2014"), ("2015-2025", "2015", "2025"), ("Jul 2020-2025", "2020-07", "2025"))} for k, v in (("bought", lo), ("sold", so))}
wm = mk[SHORTABLE].mean(axis=1).reindex(sh.index); pr = (1 + wm).rolling(24).apply(np.prod, raw=True).shift(1) < 1; dd = ((1 + wm).cumprod() / (1 + wm).cumprod().rolling(12).max() - 1).shift(1) < -.08; m = sh.mean(axis=1); reb = dd & (wm > .03); k = m.index >= "1990"
O["states_pct_a_month"] = {n_: dict(mean=float(m[k & s.reindex(m.index).fillna(False).values].mean() * 100), months=int((k & s.reindex(m.index).fillna(False).values).sum()), since_jul_2020=int((s.reindex(m.index).fillna(False)["2020-07":]).sum()), since_2020_mean=float(m["2020-07":][s.reindex(m.index).fillna(False)["2020-07":].values].mean() * 100)) for n_, s in (("market jumps after a fall", reb), ("all other months", ~reb))}
pp = {c: L3[c] for c in L3}; spread = pd.DataFrame({c: (sh[c].rolling(12).std() * 12 ** .5) for c in SHORTABLE}).mean(axis=1); O["spread_of_strength_pct"] = {f"{y}-{y+4}": float(100 * spread[str(y):str(y + 4)].mean()) for y in range(1990, 2025, 5)}
# weighting of old test and stand-in effect: same groups, old share list, same months
O["compare_old_window_since_jul_2020"] = dict(same17=boot_sr(book(R[[c for c in R if c in USED]], SAME)["2020-07":]), without_groups_with_short_bans=boot_sr(book(R[[c for c in R if c in USED and c not in ("ind", "kor", "twn", "bra")]], None)["2020-07":]))
y24 = b_["2015":].groupby(b_["2015":].index.year).sum() * 100; O["by_year_at_10pct_risk"] = {int(k): float(v) for k, v in y24.items()}
save("why", O); print(json.dumps(clean(O), indent=0))
