"""The 200-day rule on Bitcoin (exploratory): why, map, years left out, recovery and four fixes, equal holding, costs, crashes; and old coins by year."""
from c1 import *; import cands as C; from cands import books
M = real(); c = rf(M); b = account(M, mint(M)); O = {}
def rule(n=200, low=.5, fix=None): return lambda M: dict(wb=books(M, lambda p, s: state(p, s, n, low, fix, 30)), wg=gold_hold(M))
def brief(x, base=b, B=2000): f = fair(x, base, c, B=B); m = metrics(x, c); return dict(cagr=m["cagr"], fall=m["maxdd"], sharpe=m["sharpe"], under=m["longest_underwater_days"], rpf_gain=f["rpf_gain"], p=f["p"], equal_return_fall=f["at_equal_return_fall"] and f["at_equal_return_fall"][0], pts=f["equal_vol_gain_pts"], se=f["equal_vol_se"], typical=f["typical_fall_equal_vol"][0])
d0 = rule()(M); a = account(M, d0); O["rule"] = brief(a); O["rule_2020"] = metrics(a["2020":"2025-06-26"], c["2020":"2025-06-26"]); O["mint_2020"] = metrics(b["2020":"2025-06-26"], c["2020":"2025-06-26"]); print(clean(O["rule"]))
# --- why: difference by year, by state, by episode
ta, tb = account(M, d0, parts=True), account(M, mint(M), parts=True); df = (a - b) * 100; O["by_year"] = df.groupby(df.index.year).sum().to_dict(); print("diff by year", clean(O["by_year"]))
p = M.p6[:-1]; day = pd.Series(np.stack([(p[h::4] < avg(p[h::4], 200)) for h in range(4)]).mean(0) > .5, M.days)[START:]; k = (day != day.shift()).cumsum(); ep = pd.DataFrame(dict(d=df, below=day, k=k, t=df.index)).groupby("k").agg(d=("d", "sum"), below=("below", "first"), t=("t", "first"), n=("d", "size")); e = ep[ep.below].sort_values("d"); O["episodes_below"] = dict(n=len(e), gain=float(e.d[e.d > 0].sum()), loss=float(e.d[e.d < 0].sum()), top=[(str(r.t)[:10], int(r.n), round(r.d, 2)) for r in e[::-1][:6].itertuples()], worst=[(str(r.t)[:10], int(r.n), round(r.d, 2)) for r in e[:6].itertuples()], above=float(ep.d[~ep.below].sum())); print(O["episodes_below"])
sig = btc_sig(M).reshape(-1, 4).max(1) > 0; rb = pd.Series(tb.btc.values * 100, tb.index); s_ = pd.Series(day.values, day.index).shift(1).fillna(False).astype(bool); O["mint_btc_points_a_year"] = {n: dict(days=int(z.sum()), points=float(rb[z].sum()), per_100_held_days=float(rb[z].sum() / max((tb.wb[z] > 0).sum(), 1) * 100)) for n, z in (("below average", s_), ("above average", ~s_))}; print(O["mint_btc_points_a_year"])
# --- years left out
O["left_out"] = {}
for y in [[y] for y in range(2015, 2026)] + [[2018, 2022]]: i = ~a.index.year.isin(y); f = fair(a[i], b[i], c[i], B=600); O["left_out"]["+".join(map(str, y))] = dict(rpf_gain=f["rpf_gain"], p=f["p"], pts=f["equal_vol_gain_pts"])
print("left out", clean(O["left_out"]))
# --- map
O["map"] = {}
for n in (50, 75, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400):
    for low in (0., .25, .5, .75): O["map"][f"{n}/{low}"] = brief(account(M, rule(n, low)(M)), B=400)
for q in ("rpf_gain", "cagr", "fall", "sharpe"): print(q); print(pd.DataFrame({low: {n: O["map"][f"{n}/{low}"][q] for n in (50, 75, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400)} for low in (0., .25, .5, .75)}).round(2).T.to_string())
# --- recovery
E = json.load(open(f"{HERE}/phase1/episodes.json"))["episodes"]; E = sorted(E, key=lambda x: -x["fall"])[:8]; V = {"MINT": b, "rule": a} | {f: account(M, rule(fix=f)(M)) for f in ("F1", "F2", "F3", "F4")}
def falls(x, k=8):
    e = np.cumprod(1 + x.values); pk = np.maximum.accumulate(np.r_[1, e])[1:]; u = e < pk; o = []; i = 0
    while i < len(e):
        if u[i]:
            j = i
            while j < len(e) and u[j]: j += 1
            t = i + np.argmin(e[i:j] / pk[i:j]); o.append((100 * (1 - e[t] / pk[t]), str(x.index[i])[:10], str(x.index[t])[:10], int(t - i), int(j - t), str(x.index[min(j, len(e) - 1)])[:10])); i = j
        i += 1
    return sorted(o, reverse=True)[:k]
for n, x in V.items(): r = brief(x); fl = falls(x); r["falls"] = fl; r["mean_days_to_recover_5"] = float(np.mean([z[4] for z in fl[:5]])); r["mean_days_whole_5"] = float(np.mean([z[3] + z[4] for z in fl[:5]])); u = (np.cumprod(1 + x.values) < np.maximum.accumulate(np.cumprod(1 + x.values))).mean(); r["share_of_days_under_peak"] = float(u); r["gain_60d_after_mint_bottom"] = [round(100 * float((1 + x[z["bottom"]:][:90]).prod() - 1), 1) for z in E[:5]]; O.setdefault("recovery", {})[n] = r; print(n, clean(r))
# --- equal holding, costs, late, no gold
k = d0["wb"].mean() / mint(M)["wb"].mean(); x = account(M, dict(wb=mint(M)["wb"] * k, wg=mint(M)["wg"])); O["same_holding"] = metrics(x, c); print("MINT with same average Bitcoin", O["same_holding"]["cagr"], O["same_holding"]["maxdd"])
O["costs"] = {}
for m in (1, 2, 3, 5): x, y = account(M, d0, mult=m), account(M, mint(M), mult=m); O["costs"][m] = brief(x, y, 400) | dict(mint_cagr=100 * float(cagr(y)), mint_fall=100 * float(mdd(y))); print("cost x", m, clean(O["costs"][m]))
for l in (1, 2, 4): O[f"late_{6*l}h"] = brief(account(M, d0, late=l), account(M, mint(M), late=l), 400); print("late", 6 * l, clean(O[f"late_{6*l}h"]))
mo = lambda x: x.groupby(x.index.to_period("Q")).apply(lambda z: 100 * ((1 + z).prod() - 1)); r6 = pd.Series(M.pg * 0 + p[::4], M.days); q = mo(r6.pct_change().fillna(0)[START:]); mm, aa = mo(b), mo(a); O["quarters"] = {n: dict(quarters=len(z), btc=float(q[z].mean()), mint=float(mm[z].mean()), rule=float(aa[z].mean())) for n, z in (("Bitcoin down 20% or more", q.index[q < -20]), ("Bitcoin within 10%", q.index[q.abs() < 10]), ("Bitcoin up 20% or more", q.index[q > 20]))}; print(clean(O["quarters"]))
# --- old coins by period
D = pd.read_parquet(f"{T3}/y/coins_old.parquet"); D = {k: D[k].dropna() for k in D}; D = {k: s for k, s in D.items() if len(s) >= 700}; Z = {}
for k, s in D.items(): run = market(s.values, 30, .62, 365, .0015, True); z = pd.DataFrame(dict(a=run(n=200), b=run()), s.index); z["a"] *= z.b.std() / z.a.std(); Z[k] = z
A = pd.DataFrame({k: z.a - z.b for k, z in Z.items()}); y = A.mean(axis=1); q = A.groupby([A.index.year, (A.index.month > 6) * 1 + 1]).sum().mean(axis=1) * 100; print("old coins, average points by half-year\n", q.round(1).to_dict()); O["old_coins_half_years"] = {f"{i[0]}H{i[1]}": v for i, v in q.items()}
json.dump(clean(O), open(f"{OUT}/btc200.json", "w"), indent=1)
