#!/usr/bin/env python3
"""VOLOPT-1 checks and explanations. NOT pre-registered tests: nothing here can turn a fail into a pass.
Usage: diagnostics.py TRADES_DIR F_BTC.csv SNAPSHOT.json.gz [HYBRID_REPLAY.json]  -> out/diagnostics.json"""
import gzip, json, sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study as S

tr, fb, snap = sys.argv[1:4]; R = {}
d = pd.read_csv(S.OUT + "/trades_1d.csv", parse_dates=["day", "t", "exp"]); allday = d.day; d = d[d.skipped == 0].reset_index(drop=True)
w = pd.read_csv(S.OUT + "/trades_7d.csv", parse_dates=["day", "t", "exp"]); w = w[w.skipped == 0].reset_index(drop=True)
R["bounds"] = dict(min_straddle=float(d.ret.min()), min_fly=float(min(d.fly.min(), w.fly.min())), max_fly=float(max(d.fly.max(), w.fly.max())))
cal = pd.date_range(allday.min(), allday.max())


def sharpe(p, n):
    return float(p.mean() / p.std() * np.sqrt(n)) if p.std() else 0.0


def cal_port(r):  # every calendar day counts, untraded days = 0
    r = pd.Series(r.to_numpy(), d.day).reindex(cal).fillna(0) * .02; e = np.r_[1, (1 + r).cumprod()]
    return dict(sharpe=round(sharpe(r, 365), 2), total_pct=round(100 * (e[-1] - 1), 1), maxdd_pct=round(100 * (e / np.maximum.accumulate(e) - 1).min(), 1))


def week_port(r):  # 7-day trades overlap: average the entries of one expiry into one 2% weekly trade
    r = pd.Series(r.to_numpy(), w.exp).groupby(level=0).mean(); r = r.reindex(pd.date_range(w.exp.min(), w.exp.max(), freq="7D")).fillna(0) * .02
    e = np.r_[1, (1 + r).cumprod()]
    return dict(weeks=len(r), sharpe=round(sharpe(r, 52), 2), total_pct=round(100 * (e[-1] - 1), 1), maxdd_pct=round(100 * (e / np.maximum.accumulate(e) - 1).min(), 1))


g, gw = d.em_MINT > d.cost, w.em_MINT > w.cost; fl = (d.em_MINT < d.atm_net) & d.fly.notna()
R["port_1d"] = dict(always=cal_port(d.ret), MINT=cal_port(d.ret.where(g, 0)), EWMA=cal_port(d.ret.where(d.em_EWMA > d.cost, 0)), GARCH=cal_port(d.ret.where(d.em_GARCH > d.cost, 0)),
                    NEWS=cal_port(d.ret.where(d.em_NEWS > d.cost, 0)), MINT_hedged=cal_port(d.dh.where(g, 0)), MINT_two=cal_port(d.ret.where(g, d.fly.where(fl, 0))), fly_always=cal_port(d.fly.fillna(0)))
R["port_7d_weekly"] = dict(always=week_port(w.ret), MINT=week_port(w.ret.where(gw)), fly_always=week_port(w.fly))
fw = w.dropna(subset=["fly"]).groupby("exp").fly.mean(); R["fly_7d_by_week"] = dict(weeks=len(fw), mean=float(fw.mean()), sd=float(fw.std()), win=float((fw > 0).mean()), boot=S.boot(fw, 1))
R["trades_per_year"] = {"MINT_1d": round(g.sum() / len(cal) * 365), "MINT_7d": round(gw.sum() / len(cal) * 365), "MINT_two_1d": round((g | fl).sum() / len(cal) * 365)}
R["implied_vs_realised_1d"] = dict(implied=float(d.iv.mean()), realised_hourly=float(d.rv.mean()))
wk = d.day.dt.dayofweek.isin([4, 5, 6]); R["weekend"] = dict(buy_share_fri_sat_sun=float(g[wk].mean()), buy_share_mon_thu=float(g[~wk].mean()), iv_we=float(d.iv[wk].mean()), iv_wd=float(d.iv[~wk].mean()),
    rv_we=float(d.rv[wk].mean()), rv_wd=float(d.rv[~wk].mean()), mint_we=float(d.vol_MINT[wk].mean()), mint_wd=float(d.vol_MINT[~wk].mean()))
# the forecast is made at 00:00 and the option trades at ~09:00: compare with option prices printed at 00:00-01:00 instead
import glob
x = pd.concat([pd.read_parquet(f)[["timestamp", "iv", "instrument_name", "index_price"]] for f in sorted(glob.glob(tr + "/*.parquet"))]); x["t"] = pd.to_datetime(x.timestamp, unit="ms"); index = x.sort_values("t").set_index("t").index_price
e = x[x.t.dt.hour == 0]; p = e.instrument_name.str.extract(r"^BTC-(\d+[A-Z]+\d+)-(\d+)-"); e = e.assign(exp=pd.to_datetime(p[0], format="%d%b%y"), K=p[1].astype(float), day=e.t.dt.normalize())
e = e[((e.exp - e.day).dt.days == 1) & ((e.K / e.index_price - 1).abs() < .01)]; iv0 = e.groupby("day").iv.median() / 100
c = pd.DataFrame(dict(iv0=iv0)); f = pd.read_csv(fb, parse_dates=["date"]); 
for m, k in S.MODELS.items(): c[m] = f[f.model == k].set_index("date").vol_1d
h = index.resample("1h").last().ffill(); lr = np.log(h).diff(); c["rv24"] = np.sqrt((lr ** 2).resample("1D").sum() * 365); o = np.log(h.resample("1D").last()).diff().abs(); c["move"] = o
c = c[c.index.isin(cal)]; cc = c.dropna(subset=["iv0", "MINT", "rv24", "move"])
R["same_time_00utc"] = dict(n=len(cc), rank_corr_rv={m: round(float(cc[m].corr(cc.rv24, "spearman")), 3) for m in ("iv0", *S.MODELS)}, rank_corr_move={m: round(float(cc[m].corr(cc.move, "spearman")), 3) for m in ("iv0", *S.MODELS)})
L = np.log(cc[["iv0", "MINT", "rv24"]]); X = np.c_[np.ones(len(L)), L.iv0, L.MINT]; b = np.linalg.lstsq(X, L.rv24, rcond=None)[0]
bs = [np.linalg.lstsq(X[i], L.rv24.to_numpy()[i], rcond=None)[0] for i in ((S.RNG.integers(0, len(L), len(L) // 5 + 1)[:, None] + np.arange(5)).ravel() % len(L) for _ in range(2000))]
R["same_time_00utc"]["encompassing"] = dict(b_implied=float(b[1]), b_mint=float(b[2]), ci90_implied=list(np.percentile([q[1] for q in bs], [5, 95])), ci90_mint=list(np.percentile([q[2] for q in bs], [5, 95])))
# index level: does the forecast/implied gap sort outcomes, model by model?
for tag in ("P9", "P10"):
    z = pd.read_csv(f"{S.OUT}/index_{tag}.csv"); R[tag] = dict(short_vol_boot=S.boot(-z.pnl, 3), worst_for_seller=float(z.pnl.max()))
    for m in S.MODELS:
        u = z.dropna(subset=[m]); lo = u[m] <= u.iv
        R[tag][m] = dict(n=len(u), slope=S.boot(np.c_[np.log(u[m] / u.iv), np.log(u.rv / u.iv)], 3, S.slope), seller_when_forecast_below=float(-u.pnl[lo].mean()), n_below=int(lo.sum()), seller_when_above=float(-u.pnl[~lo].mean()) if (~lo).any() else None)
# spread sanity: live quoted spread of ATM short-dated options (quotes only, no outcome)
s = json.load(gzip.open(snap)); now = pd.Timestamp(s["collected_at"]).tz_localize(None); q = pd.DataFrame(s["data"]["options"]); p = q.instrument_name.str.extract(r"^BTC-(\d+[A-Z]+\d+)-(\d+)-([CP])$")
q["dte"] = (pd.to_datetime(p[0], format="%d%b%y") + S.H8 - now).dt.total_seconds() / 86400; q["K"] = p[1].astype(float); q = q[(q.K / q.underlying_price - 1).abs() < .015]
R["live_half_spread_pct_of_mark"] = {n: dict(n=int(len(z)), half=float(((z.ask_price - z.bid_price) / 2 / z.mark_price).median() * 100)) for n, z in (("dte<2", q[q.dte.between(.4, 2)]), ("5-11", q[q.dte.between(4, 11)]), ("20-45", q[q.dte.between(20, 45)]))}
x = x.join(p2 := x.instrument_name.str.extract(r"-(\d+)-[CP]$").astype(float).rename(columns={0: "K"})) if False else x
a = pd.concat([pd.read_parquet(f)[["direction", "price", "mark_price", "instrument_name", "index_price", "timestamp"]] for f in sorted(glob.glob(tr + "/*.parquet"))[::10]])
p = a.instrument_name.str.extract(r"^BTC-(\d+[A-Z]+\d+)-(\d+)-"); a["dte"] = (pd.to_datetime(p[0], format="%d%b%y") + S.H8 - pd.to_datetime(a.timestamp, unit="ms")).dt.total_seconds() / 86400; a = a[((p[1].astype(float) / a.index_price - 1).abs() < .01) & a.dte.between(.8, 1)]
R["print_vs_mark_pct"] = {k: float(((z.price / z.mark_price - 1) * 100).median()) for k, z in a.groupby("direction")}
R["settle_vs_tape"] = float((d.dlv / index.asof(d.exp).to_numpy() - 1).abs().median() * 1e4)
br = np.log(d.dlv / d.S); R["corr_with_btc"] = dict(straddle_ret=float(d.ret.corr(br)), fly_ret=float(d.fly.corr(br)), straddle_abs=float(d.ret.corr(br.abs())))
json.dump(R, open(S.OUT + "/diagnostics.json", "w"), indent=1, default=float)
print(json.dumps(json.loads(json.dumps(R, default=float), parse_float=lambda s: round(float(s), 3))).replace('}, "', '},\n "'))
