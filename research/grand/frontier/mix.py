"""GRAND-1: F1 (yearly re-chosen mix, confirmatory), F3 (chances over 5.5 and 10 years), why funding income shrank, and what an exchange failure does to it."""
import sys, json; sys.path.insert(0, "/home/user/w/dd/research/dd"); from dd import *; from dd import _book; sys.path.insert(0, "/home/user/w/r/research/p226"); import bench as b
S = pd.read_parquet("series.parquet"); M = real(.03); c = rf(M); mt = mint(M); a = account(M, mt, parts=True); O = {}; tb = c
# parts above T-bills, on their own money
f3 = pd.Series(np.full(M.n, .75 * .03 / 365 - .01 / 365), M.days)[c.index]; X = {}
X["btc_trend"] = (a.btc + a.btc_cost + a.funding) * 2 - tb; X["gold_trend"] = 2 * (a.gold + a.gold_cost) - a.wg * tb
e = pd.read_csv(f"{RAW}/mind/etf22.csv", index_col=0, parse_dates=True); e = e[e.index < END]; Y = {}
for k, z in e.items(): z = z.dropna(); sg, sz = panel_base(z.values, 252, "fund"); w = _book(z.values, np.nan_to_num(sg * sz), .2, .85, .15, .5); H = pd.Series(np.r_[0, 0, w[:-2]], z.index); Y[k] = (pd.Series(panel_ret(z.values, sg * sz, "fund"), z.index)).reindex(c.index).fillna(0) - H.reindex(c.index).ffill().fillna(0) * tb
print("funds", list(e.columns)); X["shares_trend"] = Y["SPY"]; X["bond_trend"] = (Y["IEF"] + Y["TLT"]) / 2 if "IEF" in Y else Y["TLT"]; X["fund_mix_trend"] = pd.DataFrame(Y).drop(columns=[k for k in ("GLD", "SPY", "IEF", "TLT") if k in Y]).mean(axis=1); X["income_book"] = (S.inc - tb).loc["2020":]
X = pd.DataFrame(X); m = S.mint; ex = m - tb; O["parts"] = {k: dict(sharpe=float(v.mean() / v.std() * 365 ** .5), since2020=float(v["2020":].mean() / v["2020":].std() * 365 ** .5), since2022=float(v["2022":].mean() / v["2022":].std() * 365 ** .5), link_mint=float(v.corr(ex))) for k, v in ((k, X[k].dropna()) for k in X)}
def walk(cols):
    out = []; ws = {}
    for y in range(2019, 2026):
        P = X[cols][:str(y - 1)]; n = P.notna().sum(); P = P[[k for k in cols if n[k] >= 330]]; sh = (P.mean() / P.std() * 365 ** .5); q = np.maximum(.5 * sh + .5 * sh.mean(), 0).clip(upper=2.); w = q / P.std(); past = (P.fillna(0) * w).sum(axis=1); w = w * ex[:str(y - 1)].std() / past.std(); ws[y] = {k: round(float(q[k]), 2) for k in q.index}; w = w.where(w.index != "income_book", np.minimum(w, .4)); ws[y]["_money"] = {k: round(float(v), 2) for k, v in w.items()}; out.append((X.loc[str(y)][list(w.index)].fillna(0) * w).sum(axis=1))
    return pd.concat(out), ws
for nm, cols in (("all", list(X)), ("without_income_book", [k for k in X if k != "income_book"]), ("mint_parts_only", ["btc_trend", "gold_trend"])):
    n, ws = walk(cols); bb = ex[n.index]; O["F1_" + nm] = b.gain(bb.values, n.values, B=5000) | dict(weights=ws, sharpe_new=float(n.mean() / n.std() * 365 ** .5), sharpe_mint=float(bb.mean() / bb.std() * 365 ** .5), years={int(y): round(100 * float((g * bb.std() / n.std() - bb[g.index]).sum()), 1) for y, g in n.groupby(n.index.year)}, since2022=b.gain(bb["2022":].values, n["2022":].values, B=3000))
# reserve candidate: 60% MINT + 40% income book against 60% MINT + 40% T-bills
d = .4 * (S.inc - tb); O["reserve40"] = {k: b.raw_gain(np.zeros(len(z)), z.values, B=5000) for k, z in (("2020", d["2020":]), ("2022", d["2022":]), ("without2021", d["2020":][d["2020":].index.year != 2021]))}
# F3 chances
def chances(x, cc, T, plan=None):
    x, cc = x.values, cc.values; k = int(T * 365) // 91 + 1; j = np.random.default_rng(31).integers(0, len(x) - 91, (4000, k)); j = (j[..., None] + np.arange(91)).reshape(4000, -1)[:, :int(T * 365)]; x = x - (0 if plan is None else np.log1p(x).mean() - np.log1p(plan) / 365); X_ = x[j]; r, f = cagr(X_), mdd(X_)
    return {f"{int(100*R)}% & <{100*L:g}%": float(((r >= R) & (f < L)).mean()) for R, L in ((.3, .01), (.3, .03), (.3, .05), (.25, .05), (.25, .10), (.30, 1.))} | dict(median_ret=100 * float(np.median(r)), median_fall=100 * float(np.median(f)))
W = S["2020":]; long_ = S; cand = {"MINT, from Oct 2015": (long_.mint, long_.cash, .14), "60% MINT + 40% income, from 2020": (.6 * W.mint + .4 * W.inc, W.cash, None), "same, from 2022": ((.6 * W.mint + .4 * W.inc)["2022":], W.cash["2022":], None)}
O["chances"] = {n: {str(T): chances(x, cc, T) for T in (5.5, 10)} | ({"plan14_10": chances(x, cc, 10, p)} if p else {}) for n, (x, cc, p) in cand.items()}
# why funding shrank
sys.path.insert(0, "/home/user/w/r/research/grand/frontier"); import income as inc_; Fu, P, V, Sp, t = inc_.load(); rk = V.rolling(30, min_periods=20).median().rank(axis=1, ascending=False); av = (Fu.where(rk <= 30).median(axis=1) * 365)["2020":]; mo = 100 * av.groupby(av.index.to_period("M")).mean(); bt = np.log(P["BTCUSDT"]); mom = (bt - bt.shift(30)).reindex(av.index); mm = mom.groupby(mom.index.to_period("M")).mean(); yy = mo.index.year; tt = np.arange(len(mo)) / 12; A = np.c_[np.ones(len(mo)), mm.values, tt]; co, *_ = np.linalg.lstsq(A, mo.values, rcond=None); res = mo.values - A @ co; se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * res.var() * len(res) / (len(res) - 3)) * 1.8
O["funding"] = dict(avg_top30_by_year={int(y): float(mo[yy == y].mean()) for y in range(2020, 2026)}, rising_months={int(y): float(mo[(yy == y) & (mm.values > .05)].mean()) for y in range(2020, 2026)}, per_10pct_rise=float(co[1] / 10), per_year=float(co[2]), se=[float(se[1] / 10), float(se[2])], note="errors widened 1.8 times for month-to-month links")
x22 = (S.inc - tb)["2022":].mean() * 365; O["failure"] = {"extra_over_tbills_since2022": 100 * float(x22), "extra_2020_21": 100 * float((S.inc - tb)["2020":"2021"].mean() * 365), "yearly_chance_of_total_loss_that_wipes_out_the_extra": 100 * float(x22), "if_20pct_on_each_of_5_exchanges_same_yearly_chance_but_loss_is_20pct": True}
json.dump(clean(O), open("/home/user/w/r/research/grand/frontier/mix.json", "w"), indent=1); [print("##", k, json.dumps(clean(v))) for k, v in O.items()]
