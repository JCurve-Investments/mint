#!/usr/bin/env python3
"""Unregistered checks on D1-D4 (labelled as such in the report). Writes robust.json. Imports study.py's data (reruns it)."""
import json, glob
from study import *
O = {}
# D1: independent check of implied vols against the raw tape, and against DVOL; does hedged P&L track implied minus realised?
tp = f"{RAW}/tape/trades"; chk = []
for _, r in C1[(C1.entry >= "2024-11-29") & (C1.entry <= "2025-05-30")].iterrows():
    try: d = pd.read_parquet(f"{tp}/{r.entry}.parquet")
    except FileNotFoundError: continue
    e = pd.Timestamp(r.expiry).strftime("%-d%b%y").upper(); x = d[d.instrument_name.isin([f"BTC-{e}-{r.K:.0f}-{c}" for c in "CP"])]
    if len(x): chk.append((r.entry, round(r.iv * 100, 1), round(float(x.iv.median()), 1), len(x)))
O["D1_tape_check_ours_vs_tape_iv"] = chk
C1["dvol"] = [dvol.get((pd.Timestamp(e) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"), np.nan) for e in C1.entry]; k = C1.dvol.notna()
O["D1_atm_vs_dvol"] = dict(n=int(k.sum()), atm=float(C1.iv[k].mean()), dvol=float(C1.dvol[k].mean()), realised=float(C1.rv_daily[k].mean()), corr_atm_dvol=float(C1.iv[k].corr(C1.dvol[k])))
O["D1_corr_pnl_with_iv_minus_rv"] = float(C1.pnl.corr(C1.iv - C1.rv_daily, method="spearman"))
O["D1_costs"] = {f"x{m}": {a: float(z.pnl[(z.entry >= b)].mean()) for a, b in (("all", "2018"), ("since2021-03", "2021-03"))} for m in (0, .25, .5, 1, 2) for z in [SV.cycles("BTC", m, fund=fund)[0]]}
O["D1_wing_width"] = {f"{x}x": {a: float(z.pnl[z.entry >= b].mean()) for a, b in (("all", "2018"), ("since2021-03", "2021-03"))} for x in (1.2, 2.0, 3.0) for z in [SV.cycles("BTC", 1, fund=fund, wing_x=x)[0]]}
z = C1[C1.entry >= "2021-03"]; O["D1_add_to_base_since_2021_03"] = addto(z.pnl.values, z.btc_base.values, .5)
# D2: which part is new; other vetoes; permutation of the veto labels (does the gap itself sort outcomes?)
A = V.copy(); A["veto"] = veto.values; rng = np.random.default_rng(SEED)
def sep(v, p): return float(p[~v].mean() - p[v].mean())
def perm(v, p):
    s = sep(v, p); return dict(kept_minus_vetoed=s, vetoed=int(v.sum()), n=len(v), p_perm=float(np.mean([sep(rng.permutation(v), p) >= s for _ in range(5000)])))
O["D2_all"] = perm(A.veto.values, A.pnl.values)
for n_, k_ in (("before_2021-03_new", A.entry < "2021-03"), ("2021-03_on_overlaps_lead", A.entry >= "2021-03")): O["D2_" + n_] = dict(perm(A.veto[k_].values, A.pnl[k_].values), gated_mean=float(np.where(A.veto[k_], 0, A.pnl[k_]).mean()), always_mean=float(A.pnl[k_].mean()))
ff = branch_csv("oy4oqu", "research/v3/vol/out/forecasts_btc.csv"); ff = ff[ff.date <= "2025-06-30"]
for mod in ("B0_ewma20", "B3_garch"):
    v_ = ff[ff.model == mod].set_index("date").vol_21d.reindex(A.entry).values; kk = np.isfinite(v_); O["D2_veto_" + mod] = perm((v_ > A.iv.values)[kk], A.pnl.values[kk])
O["D2_gated_by_year"] = by(A.entry, np.where(A.veto, 0, A.pnl))
O["D2_gated_return"] = boot(np.where(A.veto, 0, A.pnl), 3)
gk = np.where(A.veto, 0, A.pnl); O["D2_add_gated_to_btc_base"] = addto(gk, A.btc_base.values, .5)
# D3: r^2 target; DVOL instead of the one-day price; previous day's price
r2 = np.log(S.loc[:]).pipe(lambda x: x[x.index % (24 * SV.H) == 23 * SV.H]).diff(); r2.index = pd.to_datetime(r2.index, unit="ms").normalize(); r2 = (r2 ** 2).reindex(T.index).values
c0 = np.array([np.nansum(r2[:i]) / np.exp(T.y.values[:i]).sum() if i > 250 else np.nan for i in range(len(T))])
q2 = {n_: np.log(h * c0) + r2 / (h * c0) for n_, h in Hh.items()}; kk = a & np.isfinite(q2["M0"]) & np.isfinite(r2)
O["D3_r2_target"] = {"M0-M1": boot((q2["M0"] - q2["M1"])[kk], 20), "rangeHAR-M1": boot((q2["rangeHAR"] - q2["M1"])[kk], 20)}
ew = pd.Series(BTC.index, index=BTC.index); D_ = sim.Data("btc"); ev = pd.Series(u3.ewma_vol(D_), index=pd.to_datetime(D_.days)).reindex(T.index).values
T["ewm"] = np.log(ev ** 2 / 365); hE = wf(["ewm"], True); O["D3_vs_current_EWMA"] = boot(((np.log(hE) + y / hE) - Q["M1"])[a], 20)
T["ivl"] = T.iv.shift(1).bfill(); hL = wf(X0 + ["ivl"]); O["D3_previous_day_price"] = boot((Q["M0"] - (np.log(hL) + y / hL))[a], 20)
T["dv"] = np.log(dvol.reindex(T.index.strftime("%Y-%m-%d")).values ** 2 / 365); T0 = T; T = T.dropna(); 
import study; study.T = T; hh = {n_: wf(c_) for n_, c_ in (("m0", X0), ("dv", X0 + ["dv"]), ("iv", X0 + ["iv"]))}; yy = np.exp(T.y.values); qq = {n_: np.log(h) + yy / h for n_, h in hh.items()}; kk = np.isfinite(hh["m0"]) & (T.index <= "2024-11-20")
O["D3_DVOL_sample"] = {"M0-DVOL": boot((qq["m0"] - qq["dv"])[kk], 20), "M0-1day": boot((qq["m0"] - qq["iv"])[kk], 20), "DVOL-1day": boot((qq["dv"] - qq["iv"])[kk], 20)}
# D4: start-day sensitivity, and break-even replication cost
ph = []
for p0 in range(21):
    ii = np.arange(p0, len(dts) - 21, 21); kv = gv.reindex(dts).ffill().values[ii] / 100; r_ = np.array([math.sqrt((gr.values[i + 1:i + 22] ** 2).mean() * 252) for i in ii]); ph.append(vrp(kv, r_, 0).mean())
O["D4_gross_mean_by_start_day"] = dict(min=float(min(ph)), median=float(np.median(ph)), max=float(max(ph))); O["D4_since_2023"] = boot(G.g1[G.entry >= "2023"].values, 3)
O["D4_worst_year_pct_notional"] = {n_: round(v_ * .23, 2) for n_, v_ in R["D4"]["by_year_points"].items()}
json.dump(O, open(f"{HERE}/robust.json", "w"), indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v)); print(json.dumps(O, indent=None, default=float).replace('}, "', '},\n"'))
