#!/usr/bin/env python3
"""MI-1 track D: runs D1-D6 of PREREG.md and writes results.json. Raw inputs from fetch.py and fetch_yahoo.py in $MI1_RAW."""
import json, math, datetime as dt
from common_mi import *
import shortvol as SV, sim, u3
R = {}; REP = {}
by = lambda d, r: {str(y): round(float(v), 4) for y, v in pd.Series(np.asarray(r), index=pd.to_datetime(d)).groupby(lambda t: t.year).sum().items()}

# ---------- existing rules (simple daily returns)
def base(asset, mult=1.0, vol=None):
    D = sim.Data(asset); assert D.days[-1] <= dt.date(2025, 6, 30)
    D.cfg = dict(D.cfg, **{k: D.cfg[k] * mult for k in ("fee", "slip", "vol_slip")})
    v = u3.ewma_vol(D) if vol is None else vol.reindex(pd.to_datetime(D.days)).values
    v = np.where(np.isfinite(v), v, u3.ewma_vol(D)); w = u3.base_signal(D) * np.nan_to_num(np.clip(u3.TARGET[asset] / np.where(v > 0, v, np.nan), 0, 1))
    r = sim.run(D, w, band=0.1); s = pd.Series(r["net"], index=pd.to_datetime(D.days)); s[~r["valid"]] = 0
    return s, pd.Series(r["held"], index=s.index)
BTC, BTCw = base("btc"); GOLD, GOLDw = base("gold")
Y = pd.read_pickle(f"{RAW}/yahoo.pkl"); Y = Y[Y.index <= END]; CL, AD = Y["close"], Y["adj"]
IRX = (CL["^IRX"].ffill() / 100).clip(lower=0)

def window_sum(s, a, b):
    """Sum of daily returns for decisions dated in [a, b). Index = decision day 00:00 UTC, earns that UTC day."""
    return float(s[(s.index >= a) & (s.index < b)].sum())

# ---------- D1 / D2
fund = SV.funding(); dv = pd.read_csv(f"{ROOT}/research/timemachine/data/store/d_btc_dvol_1d.csv.gz"); dv = dv[dv.t < "2025-07-01"]
dvol = pd.Series(dv.close.values / 100, index=dv.available_at.str[:10])
C1, sk, _ = SV.cycles("BTC", 1, fund=fund, dvol=dvol); C2, _, _ = SV.cycles("BTC", 2, fund=fund, dvol=dvol)
NH, _, _ = SV.cycles("BTC", 1, fund=fund, hedge=False, dvol=dvol); PPY = 12
C1["t0"] = pd.to_datetime(C1.entry) + pd.Timedelta(days=1); C1["t1"] = pd.to_datetime(C1.expiry)
def d1(C): return dict(boot(C.pnl.values, 3), **{"perf": perf(C.pnl.values, PPY)}, by_year=by(C.entry, C.pnl), hit=float((C.pnl > 0).mean()))
R["D1"] = d1(C1); R["D1"]["x2"] = d1(C2); R["D1"]["skipped"] = sk
C1["btc_base"] = [window_sum(BTC, a, b) for a, b in zip(C1.t0, C1.t1)]
def addto(x, b, w, ppy=PPY):
    k = np.isfinite(x) & np.isfinite(b); x, b = np.asarray(x)[k], np.asarray(b)[k]
    return dict(corr=float(np.corrcoef(x, b)[0, 1]), base=perf(b, ppy), combined=perf(b + w * x, ppy), weight=w)
R["D1"]["add_to_btc_base"] = addto(C1.pnl.values, C1.btc_base.values, 0.5)
R["D1"]["cost_mean"] = float(C1.cost.mean()); R["D1"]["iv_mean"] = float(C1.iv.mean()); R["D1"]["rv_mean"] = float(C1.rv_daily.mean())
R["D1"]["tail"] = dict(worst_cycles=C1.nsmallest(5, "pnl")[["entry", "pnl", "worst_mark", "iv", "rv_daily"]].round(4).to_dict("records"), worst_intracycle=C1.nsmallest(3, "worst_mark")[["entry", "worst_mark"]].round(4).to_dict("records"),
                      mean_max_loss=float(C1.maxloss.mean()), mar2020=C1[C1.entry == "2020-02-28"][["pnl", "worst_mark"]].round(4).to_dict("records"))
R["D1"]["unhedged"] = d1(NH); R["D1"]["halves"] = {n: dict(boot(C1.pnl[k].values, 3)) for n, k in (("2018-03..2021-02 (not in DVOL sample)", C1.entry < "2021-03"), ("2021-03..2025-06", C1.entry >= "2021-03"), ("2023-01..2025-06", C1.entry >= "2023"))}
try:
    E1, esk, _ = SV.cycles("ETH", 1, start="2019-06-28"); R["D1"]["ETH"] = dict(d1(E1), skipped=esk)
except Exception as e: R["D1"]["ETH"] = repr(e)
f = branch_csv("oy4oqu", "research/v3/vol/out/forecasts_btc.csv"); f = f[(f.model == "B2_range_har") & (f.date <= "2025-06-30")].set_index("date").vol_21d
C1["mint21"] = f.reindex(C1.entry).values; C2["mint21"] = C1.mint21.values; V = C1[C1.mint21.notna()]; veto = V.mint21 > V.iv
dif = np.where(veto, -V.pnl, 0.); R["D2"] = dict(boot(dif, 3), vetoed=int(veto.sum()), kept_mean=float(V.pnl[~veto].mean()), vetoed_mean=float(V.pnl[veto].mean()), gated=perf(np.where(veto, 0, V.pnl), PPY), always=perf(V.pnl, PPY),
     by_year=by(V.entry, dif), x2=boot(np.where(veto, -C2.pnl[V.index], 0.), 3), gated_x2=perf(np.where(veto, 0, C2.pnl[V.index]), PPY), rankcorr_gap_pnl=float((V.iv / V.mint21).corr(V.pnl, method="spearman")))
C1.round(5).to_csv(f"{HERE}/out_shortvol_cycles.csv", index=False)

# ---------- D3
rv = branch_csv("oy4oqu", "research/v3vol/data/btc_rv_daily.csv", parse_dates=["date"]).set_index("date").rv; rv = rv[rv.index <= END].asfreq("D")
o = pd.read_parquet(f"{RAW}/BTC_daily.parquet"); n = o.name.str.split("-", expand=True); o["K"] = n[2].astype(float); o["cp"] = n[3]
o["exp"] = pd.to_datetime(n[1], format="%d%b%y").dt.as_unit("ms").astype("int64") + 8 * SV.H; S = pd.read_parquet(f"{RAW}/BTC_1h.parquet").set_index("t").c; S = S[~S.index.duplicated()]
o["S"] = S.reindex(o.t).values; o["iv"] = iv(o.c * o.S, o.S, o.K, (o.exp - o.t - SV.H) / SV.YR, o.cp.values)
IV1 = o.groupby("key").apply(lambda x: wmed(x.iv.values, x.v.values), include_groups=False); IV1.index = pd.to_datetime(IV1.index); IV1 = IV1.dropna()
g = branch_csv("oy4oqu", "research/v3/vol/out/forecasts_btc.csv", parse_dates=["date"]); g = g[g.model == "B2_range_har"].set_index("date").vol_1d; g = g[g.index <= END]
T = pd.DataFrame(dict(y=np.log(rv))); L = np.log(rv); T["l1"] = L.shift(1); T["l5"] = np.log(rv.rolling(5).mean()).shift(1); T["l22"] = np.log(rv.rolling(22).mean()).shift(1)
T["har"] = np.log(g ** 2 / 365).reindex(T.index); T["iv"] = np.log(IV1 ** 2 / 365).reindex(T.index)
for k, nme in ((5, "sat"), (6, "sun"), (0, "mon")): T[nme] = (T.index.dayofweek == k) * 1.
cov = T.iv.notna().groupby(T.index.to_period("M")).mean(); st = next(m for m in cov.index if m >= pd.Period("2020-06") and cov[cov.index >= m][:3].min() >= .8)
T = T[T.index >= st.start_time].dropna(); REP["D3_cov"] = dict(start=str(st), rows=len(T), coverage=float(len(T) / ((T.index[-1] - T.index[0]).days + 1)))
X0 = ["l1", "l5", "l22", "har", "sat", "sun", "mon"]
def wf(cols, linear=False):
    Z = np.c_[np.ones(len(T)), T[cols].values]; y = T.y.values; h = np.full(len(T), np.nan)
    for i in range(250, len(T)):
        b = np.linalg.lstsq(Z[:i], y[:i], rcond=None)[0] if not linear else np.array([0, 1.]); fit = np.exp(Z[:i] @ b); h[i] = np.exp(Z[i] @ b) * np.exp(y[:i]).sum() / fit.sum()
    return h
Hh = {"M0": wf(X0), "M1": wf(X0 + ["iv"]), "rangeHAR": wf(["har"], True), "IVonly": wf(["iv"], True), "IVcal": wf(["iv"])}
y = np.exp(T.y.values); Q = {k: np.log(h) + y / h for k, h in Hh.items()}; ok = np.isfinite(Hh["M0"]); a = ok & (T.index <= "2024-11-20"); b2 = ok & (T.index > "2024-11-20")
bt = lambda A, B, k, bl=20: boot((Q[A] - Q[B])[k], bl)
R["D3"] = dict(bt("M0", "M1", a), qlike={k: float(q[a].mean()) for k, q in Q.items()}, rankcorr={k: float(pd.Series(h[a]).corr(pd.Series(y[a]), method="spearman")) for k, h in Hh.items()}, vs_rangeHAR=bt("rangeHAR", "M1", a), M0_vs_rangeHAR=bt("rangeHAR", "M0", a),
     IVonly_vs_rangeHAR=bt("rangeHAR", "IVonly", a), seen_window=bt("M0", "M1", b2), by_year={str(k): round(float(v), 4) for k, v in pd.Series((Q["M0"] - Q["M1"])[a], index=T.index[a]).groupby(lambda t: t.year).mean().items()}, wo_worst5=float(np.sort((Q["M0"] - Q["M1"])[a])[:-5].mean()))
vs = pd.Series(np.sqrt(Hh["M1"] * 365), index=T.index).dropna(); bb, _ = base("btc", vol=vs); k = (BTC.index >= vs.index[0]) & (BTC.index <= vs.index[-1]); 
R["D3"]["sizing"] = dict(ewma=perf(BTC[k], 365), iv=perf(bb[k], 365), diff_ann=boot((bb - BTC)[k].values * 365, 20))

# ---------- D4
gv = CL["^GVZ"].dropna(); gl = np.log(AD["GLD"].dropna()); ix = gl.index.intersection(gv.index); gl = gl[gl.index >= ix[0]]; gr = gl.diff()
def vrp(k, rvv, h): return (k * k - np.minimum(rvv, 2.5 * k) ** 2) / (2 * k) * 100 - h
rows = []; i = 0; dts = gl.index
while i + 21 < len(dts):
    k = gv.asof(dts[i]) / 100; w = gr.iloc[i + 1:i + 22]; rows.append((dts[i], dts[i + 21], k, math.sqrt((w ** 2).mean() * 252))); i += 21
G = pd.DataFrame(rows, columns=["entry", "exit", "iv", "rv"]); G["g1"], G["g2"], G["g0"] = (vrp(G.iv.values, G.rv.values, h) for h in (1, 2, 0)); VG = .0023
bdaily = lambda s, a, b: float(s[(s.index > a) & (s.index <= b)].sum())
G["btc"] = [bdaily(BTC, a, b) if a >= pd.Timestamp("2014-10-01") else np.nan for a, b in zip(G.entry, G.exit)]; G["gold"] = [bdaily(GOLD, a, b) if a >= pd.Timestamp("2015-01-01") else np.nan for a, b in zip(G.entry, G.exit)]
R["D4"] = dict(boot(G.g1.values, 3), iv=float(G.iv.mean()), rv=float(G.rv.mean()), gross=boot(G.g0.values, 3), x2=boot(G.g2.values, 3), perf_pct_notional=perf(G.g1.values * VG, 12), perf_x2=perf(G.g2.values * VG, 12), worst=G.nsmallest(5, "g1")[["entry", "iv", "rv", "g1"]].astype({"entry": str}).round(3).to_dict("records"),
     by_year_points=by(G.entry, G.g1), add_to_btc_base=addto(G.g1.values * VG, G.btc.values, 1.0), corr_gold_base=float(G.g1.corr(G.gold)), eras={n: boot(G.g1[k].values, 3) for n, k in (("2008-2018", G.entry < "2019"), ("2019-2025H1", G.entry >= "2019"))})
G.round(5).to_csv(f"{HERE}/out_gold_vrp.csv", index=False)

# ---------- D5
U = "SPY QQQ IWM EFA EEM EWJ VNQ TLT IEF LQD HYG TIP UUP FXE FXY FXB FXA FXC USO UNG DBE SLV DBA DBB".split()
P = AD[U][AD["SPY"].notna()].ffill(limit=3); rf = (IRX.reindex(P.index).ffill() / 252); ex = P.pct_change(fill_method=None).sub(rf, axis=0); cx = ex.fillna(0).cumsum().where(ex.notna())
sig = sum(np.sign(cx - cx.shift(k)) for k in (21, 63, 252)) / 3; vol = ex.rolling(60).std() * math.sqrt(252); w = (sig / vol); w = w.div(w.notna().sum(axis=1), axis=0).fillna(0)
wk = pd.Series(P.index.isocalendar().week.values, index=P.index); last = wk != wk.shift(-1)
def trend(mult, retpos=False):
    raw = (w.shift(1) * ex).sum(axis=1); sc = .10 / (raw.rolling(126).std() * math.sqrt(252)); W = w.mul(sc, axis=0); gr_ = W.abs().sum(axis=1); W = W.mul((3 / gr_).clip(upper=1), axis=0)
    W = W[last].reindex(P.index).ffill()                         # decided at the weekly close
    H_ = W.shift(2)                                              # filled at the next close, earns from the close after
    tc = H_.diff().abs().sum(axis=1) * .0005 * mult + H_.clip(upper=0).abs().sum(axis=1) * .01 / 252
    r = (H_ * ex).sum(axis=1) - tc; r = r[r.index >= "2008-06-01"]
    return (r, H_) if retpos else r
TR, TW = trend(1, True); TR2 = trend(2); bd = BTC.groupby(lambda t: P.index[min(P.index.searchsorted(t), len(P) - 1)]).sum(); bd = bd[bd.index >= "2015-01-01"]
j = TR.index.intersection(bd.index); mret = TR.groupby(TR.index.to_period("M")).sum()
R["D5"] = dict(boot(TR.values * 252, 20), perf=perf(TR, 252), x2=dict(boot(TR2.values * 252, 20), perf=perf(TR2, 252)), worst_month=[str(mret.idxmin()), float(mret.min())], by_year=by(TR.index, TR), add_to_btc_base=addto(TR[j].values, bd[j].values, 1.0, 252),
     corr_spy=float(TR.corr(ex.SPY[TR.index])), gross_lev=float(TW.abs().sum(axis=1)[TR.index].mean()), eras={n: perf(TR[k], 252) for n, k in (("2008-2013", TR.index < "2014"), ("2014-2019", (TR.index >= "2014") & (TR.index < "2020")), ("2020-2025H1", TR.index >= "2020"))})

# ---------- D6 (D1 cycles from 2020-07)
sl = branch_csv("ee9zkn", "research/hybrid/carry/out/sleeve_btc.csv", parse_dates=["date"]).set_index("date").b0_net; sl = sl[sl.index <= END]
Z = C1[C1.entry >= "2020-07-01"].copy(); q = []; gvd = gv
for a_, b_, e_ in zip(Z.t0, Z.t1, pd.to_datetime(Z.entry)):
    d0 = dts[dts.searchsorted(e_, side="right") - 1]; d1_ = dts[dts.searchsorted(b_, side="right") - 1]; ww = gr[(gr.index > d0) & (gr.index <= d1_)]
    q.append(dict(btc=window_sum(BTC, a_, b_), gold=window_sum(GOLD, a_, b_), carry=window_sum(sl, a_, b_), gvol=float(vrp(gvd.asof(d0) / 100, math.sqrt((ww ** 2).mean() * 252), 1)) * VG, gvol2=float(vrp(gvd.asof(d0) / 100, math.sqrt((ww ** 2).mean() * 252), 2)) * VG,
                  trend=float(TR[(TR.index > d0) & (TR.index <= d1_)].sum()), trend2=float(TR2[(TR2.index > d0) & (TR2.index <= d1_)].sum()), bill=float(IRX.asof(d0)) * (b_ - a_).days / 365,
                  expo=float(.3 * BTCw[(BTCw.index >= a_) & (BTCw.index < b_)].mean() + .2 * GOLDw[(GOLDw.index >= a_) & (GOLDw.index < b_)].mean())))
q = pd.DataFrame(q, index=Z.entry); q["bvol"] = Z.pnl.values; q["bvol2"] = C2.pnl[Z.index].values; idle = (1 - .3 - q.expo).clip(lower=0) * q.bill
core = .3 * q.btc + .2 * q.gold + .3 * q.carry + idle; baseo = .3 * q.btc + .2 * q.gold + (1 - q.expo) * q.bill; full = core + .15 * q.bvol + .2 * q.gvol + .3 * q.trend; full2 = core + .15 * q.bvol2 + .2 * q.gvol2 + .3 * q.trend2
xs = q.bill.values; sh = lambda A: (A[:, 0] - A[:, 2]).mean() / A[:, 0].std() * 3.4641 - (A[:, 1] - A[:, 2]).mean() / A[:, 1].std() * 3.4641
def sdiff(A, B): return boot(np.c_[A, B, xs], 3, sh)
pf = lambda s: dict(perf(s, 12), excess_sharpe=float((s - q.bill).mean() / s.std() * math.sqrt(12)), by_year=by(s.index, s))
R["D6"] = dict(sdiff(full, core), full=pf(full), core=pf(core), base_only=pf(baseo), full_x2=pf(full2), x2=sdiff(full2, core), full_vs_base=sdiff(full, baseo), core_vs_base=sdiff(core, baseo),
     drop={n: pf(full - v)["excess_sharpe"] for n, v in (("btc_vol", .15 * q.bvol), ("gold_vol", .2 * q.gvol), ("etf_trend", .3 * q.trend), ("carry", .3 * q.carry))}, contrib_ann={n: float(v.mean() * 12) for n, v in (("btc_trend", .3 * q.btc), ("gold_trend", .2 * q.gold), ("carry", .3 * q.carry), ("bill", idle), ("btc_vol", .15 * q.bvol), ("gold_vol", .2 * q.gvol), ("etf_trend", .3 * q.trend))},
     corr=q[["btc", "gold", "carry", "bvol", "gvol", "trend"]].corr().round(2).to_dict(), full_at_core_vol_ann=float(((full - q.bill).mean() * core.std() / full.std() + q.bill.mean()) * 12), full_at_base_vol_ann=float(((full - q.bill).mean() * baseo.std() / full.std() + q.bill.mean()) * 12))
json.dump(dict(tests=R, info=REP, prereg_commit="e8433cc", raw_p={k: max(R[k]["p"], 1 / 5001) for k in R}), open(f"{HERE}/results.json", "w"), indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v))
for k in R: print(k, {a: (round(R[k][a], 4) if isinstance(R[k][a], float) else R[k][a]) for a in ("n", "est", "ci90", "p", "mde80")})
