"""E1 fund-only trend programme, E2 live professional funds, E3 factor funds, E5 rebalancing premium. Daily, dividends inside."""
from core import *
def px(t): p = f"{D_}/y/{t}.parquet"; s = pd.read_parquet(p).adj if os.path.exists(p) else None; assert s is None or s.index.max() < END; return s
def clean(s): m = s.rolling(5, center=True, min_periods=3).median(); s = s.where((s / m - 1).abs() < .25).ffill(); return s
tb = pd.read_csv(f"{b.RAW}/t3/dtb3.csv"); tb = pd.Series(pd.to_numeric(tb.iloc[:, 1], errors="coerce").values, pd.to_datetime(tb.iloc[:, 0])).ffill() / 100; tb = tb[tb.index < END]
def panel(T): X = pd.DataFrame({t: clean(px(t)) for t in T if px(t) is not None}); ix = px("SPY").index; X = X.reindex(ix); R = X.pct_change(fill_method=None).clip(-.35, .35); rf = tb.reindex(ix, method="ffill").shift(1) * ix.to_series().diff().dt.days / 365; return X, R.sub(rf, axis=0), rf
def cal(x): return x.reindex(pd.date_range(x.index[0], END - pd.Timedelta(days=1))).fillna(0)
def money(net, net2=None, gross=None, share=.2): net, net2, gross = cal(net), cal(net if net2 is None else net2), cal(net if gross is None else gross); r = res.judge(gross, net, net2, late=net.shift(1).fillna(0), share=share); a = r.pop("account"); return r, a
O = {}; S = {}
def acct(n, a): a.to_frame("r").to_parquet(f"{D_}/{n}.parquet")
keep = ("eq_pp", "se", "lo", "hi", "p", "x2cost_pp", "late_pp", "link_with_mint", "capital_share", "worst_fall_mint", "worst_fall_new", "by_year")
# ---- E1
CL = dict(shares="SPY QQQ IWM EFA EEM EWJ VGK FXI EWZ VNQ RWX".split(), bonds="TLT IEF LQD HYG TIP EMB BWX".split(), raw="SLV PPLT PALL DBB DBA USO UNG DBC CORN WEAT CPER".split(), fx="UUP FXE FXY FXB FXA FXC FXF".split()); T = sum(CL.values(), []); X, R, rf = panel(T)
def trend(looks=(21, 63, 126, 252), balance=True, target=.10, cm=1., slow=False, long_only=False, cap=3.):
    E = R.fillna(0); eq = (1 + E).cumprod().where(X.notna()); sg = sum(np.sign(eq / eq.shift(l) - 1) for l in looks) / len(looks); vol = R.rolling(60, min_periods=50).std() * 252 ** .5; w = (sg / vol)
    if long_only: w = w.clip(lower=0)
    if balance: w = pd.concat([w[c].div(w[c].notna().sum(axis=1).replace(0, np.nan) ** .5, axis=0) for c in CL.values()], axis=1)
    w = w.where((w.notna().sum(axis=1) >= 15), np.nan); W = pd.DataFrame(index=R.index, columns=T, dtype=float); vals = R[T].fillna(0).values; wk = np.flatnonzero(R.index.to_series().dt.isocalendar().week.diff().fillna(1).values != 0) - 1
    for i in wk:
        if i < 260: continue
        x = w[T].iloc[i].fillna(0).values
        if not np.abs(x).sum(): continue
        if balance: V = np.cov(vals[i - 119:i + 1].T); s = (x @ V @ x * 252) ** .5
        else: s = np.abs(x).sum() / 6 * .3 / .10 * .10
        x = x * target / s; g = np.abs(x).sum(); W.iloc[i] = x * min(1, cap / g)
    W = W.ffill(); H = W.shift(2).fillna(0); g = (H * R[T].fillna(0)).sum(axis=1); c = H.diff().abs().sum(axis=1) * .0005 + H.clip(upper=0).abs().sum(axis=1) * .01 / 252 + (H.abs().sum(axis=1) - 1).clip(lower=0) * .005 / 252; k = H.abs().sum(axis=1).cumsum() > 0; return g[k], (g - cm * c)[k], H[k]
g, n, H = trend(); n2 = trend(cm=2.)[1]; S["E1"] = n; r, a = money(n, n2, g); acct("E1", a); O["E1"] = dict(periods=periods(n, 252), gross=sr(g, 252, 126), doubled=sr(n2, 252, 126), mint=r, turnover=float(H.diff().abs().sum(axis=1).mean() * 252), money_used=float(H.abs().sum(axis=1).mean()), first=str(n.index[0])[:10]); show("E1", O["E1"]["periods"]); print({k: r[k] for k in keep}, O["E1"]["turnover"], O["E1"]["money_used"], O["E1"]["first"]); O["E1"]["neighbours"] = {}
for k, q in {"single 252, no balance": dict(looks=(252,), balance=False), "single 252, balance": dict(looks=(252,)), "four speeds, no balance": dict(balance=False), "fast 21/63": dict(looks=(21, 63)), "slow 126/252": dict(looks=(126, 252)), "long only": dict(long_only=True)}.items(): x = trend(**q)[1]; O["E1"]["neighbours"][k] = periods(x, 252); S["E1 " + k] = x; show("  " + k, O["E1"]["neighbours"][k])
d = pd.concat([S["E1"], S["E1 single 252, no balance"]], axis=1).dropna(); O["E1"]["programme_against_single"] = diff(d.iloc[:, 0], d.iloc[:, 1], 252, 126); print(O["E1"]["programme_against_single"])
# ---- E2
GR = dict(trend="AQMIX AHLPX ABYIX ASFYX PQTIX RYMFX WTMF LOTIX CSAIX GMSSX EVOIX DBMF KMLM CTA".split(), multi="QSPIX QMNIX QLEIX BTAL ADAIX QAI".split()); O["E2"] = {}
_, RF, _ = panel(GR["trend"] + GR["multi"]); 
for t in RF: x = RF[t].dropna(); O["E2"][t] = dict(first=str(x.index[0])[:10], sr=sr(x, 252, 126), pct=float(x.mean() * 25200), from_2015=sr(x["2015":], 252, 126)); print("  ", t, O["E2"][t]["first"], f(O["E2"][t]["sr"]), round(O["E2"][t]["pct"], 1), end=";")
SPYx = panel(["SPY"])[1].SPY
for nm, L in GR.items():
    L = [t for t in L if t in RF]; Z = RF[L]; v = Z.rolling(120, min_periods=60).std().shift(2); w = (1 / v).where(Z.notna()); w = w.div(w.sum(axis=1), axis=0); m = np.arange(len(w)) % 21 == 0; w = w.where(np.repeat(m[:, None], w.shape[1], 1)).ffill(limit=21).fillna(0); x = (w * Z.fillna(0)).sum(axis=1); x = x - w.diff().abs().sum(axis=1).fillna(0) * .0005; x = x[w.sum(axis=1).cumsum() > 0]; S["E2 " + nm] = x; r, a = money(x); acct("E2_" + nm, a); be = np.cov(x, SPYx.reindex(x.index).fillna(0))[0, 1] / SPYx.reindex(x.index).var(); O["E2"][nm] = dict(first=str(x.index[0])[:10], periods=periods(x, 252), pct_a_year=float(x.mean() * 25200), vol=float(x.std() * 1587), mint=r, beta_spy=float(be), after_market=sr(x - be * SPYx.reindex(x.index).fillna(0), 252, 126)); print(); show("E2 " + nm, O["E2"][nm]["periods"]); print({k: r[k] for k in keep}, "beta", be, f(O["E2"][nm]["after_market"]), O["E2"][nm]["pct_a_year"], O["E2"][nm]["vol"])
z = pd.concat([S["E1"], S["E2 trend"], S["E1 single 252, no balance"]], axis=1).dropna(); wk = z.resample("W").sum(); O["E2"]["link_programme_with_live_trend_funds_weekly"] = float(wk.corr().iloc[0, 1]); O["E2"]["same_window_programme"] = sr(z.iloc[:, 0], 252, 126); O["E2"]["same_window_live"] = sr(z.iloc[:, 1], 252, 126); print("link E1 live", wk.corr().iloc[0].tolist(), f(O["E2"]["same_window_programme"]), f(O["E2"]["same_window_live"]))
# ---- E3
_, RE, _ = panel("VLUE QUAL USMV MTUM SPY".split()); FU = ["VLUE", "QUAL", "USMV", "MTUM"]; be = pd.DataFrame({t: RE[t].rolling(252, min_periods=120).cov(RE.SPY) for t in FU}).div(RE.SPY.rolling(252, min_periods=120).var(), axis=0).shift(2); Hh = RE[FU] - be.mul(RE.SPY, axis=0) - .005 / 252 - be.diff().abs() * .0003; O["E3"] = {t: dict(sr=sr(Hh[t].dropna(), 252, 126), pct=float(Hh[t].mean() * 25200)) for t in FU}; x = Hh.mean(axis=1, skipna=False).dropna(); S["E3"] = x; r, a = money(x, x - .005 / 252, x + .005 / 252); acct("E3", a); O["E3"]["all"] = dict(periods=periods(x, 252), pct=float(x.mean() * 25200), vol=float(x.std() * 1587), mint=r); print("E3", {t: (f(v.get("sr")), round(v["pct"], 2)) for t, v in O["E3"].items() if t != "all"}); show("E3", O["E3"]["all"]["periods"]); print({k: r[k] for k in keep}, O["E3"]["all"]["pct"], O["E3"]["all"]["vol"])
# ---- E5
E = "EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWU EWW".split(); X5, _, _ = panel(E); mth = X5.resample("ME").last().dropna(); r5 = mth.pct_change().dropna(); reb = r5.mean(axis=1) - .0005 * (r5.sub(r5.mean(axis=1), axis=0).abs().mean(axis=1)); dr = {}
for y0 in range(1996, 2025, 5): q = r5[str(y0):str(y0 + 4)]; w = (1 + q).cumprod().shift(1).fillna(1); dr[y0] = (w * q).sum(axis=1) / w.sum(axis=1)
hold = pd.concat(dr.values()); d = (np.log1p(reb) - np.log1p(hold)).reindex(hold.index); s = b._sums([d.values], 6, 4000, 1)[0]; O["E5"] = dict(rebalanced_less_left_alone_pct=float(d.mean() * 1200), se=float(s.std() * 1200), note="left alone for five years at a time", vol_reb=float(reb.std() * 12 ** .5), vol_hold=float(hold.std() * 12 ** .5), start=str(r5.index[0])[:7]); print("E5", O["E5"])
pd.DataFrame(S).to_parquet(f"{OUT}/funds.parquet"); save("funds", O)
