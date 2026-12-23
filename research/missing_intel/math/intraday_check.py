"""Rebuild the reporting line of hybrid/quant/intraday.py:108 and replace (2p-1)*E|r| by pU-(1-p)Dn. Descriptive only.
Data: Binance Vision BTCUSDT 1h monthly zips in /tmp/mi1/math/bv (research used 1m bars; hourly closes are the same prints)."""
import glob, io, json, os, sys, zipfile
import numpy as np, pandas as pd
from lib import HERE, ROOT, sim, u3
BV = sys.argv[1] if len(sys.argv) > 1 else "/tmp/mi1/math/bv"; COST = .0018
fr = []
for f in sorted(glob.glob(BV + "/*.zip")):
    z = zipfile.ZipFile(f); d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), header=None)
    d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype({0: "int64", 4: float}); u = "us" if d[0].iloc[0] > 1e14 else "ms"
    fr.append(pd.Series(d[4].to_numpy(), index=pd.to_datetime(d[0], unit=u, utc=True)))
s = pd.concat(fr); grid = pd.date_range(s.index[0], pd.Timestamp("2025-06-30 23:00", tz="UTC"), freq="1h")
s = s[~s.index.duplicated()].reindex(grid); miss = s.isna().to_numpy(); px = s.ffill()
P = pd.read_csv(ROOT + "/research/hybrid/quant/out/h2_flow_btc_intraday.csv.gz", parse_dates=["time_utc"])
pub = json.load(open(ROOT + "/research/hybrid/quant/out/intraday_results.json"))["H2_btc"]
D = sim.Data("btc", start="2014-09-18"); out = {}
def boot(x, bl, n=2000, seed=7):
    r = np.random.default_rng(seed); k = max(1, len(x) // bl); b = r.integers(0, max(1, len(x) - bl), (n, k))
    m = np.asarray(x)[(b[:, :, None] + np.arange(bl)).reshape(n, -1)].mean(1); return [round(float(v), 2) for v in np.quantile(m, (.05, .95))]
for H in (4, 8, 12, 24):
    if H < 24:
        q = P[P.horizon_h == H]; hrs = pd.date_range("2018-12-01", "2025-06-30 23:00", freq=f"{H}h", tz="UTC")
        c0 = px.reindex(hrs - pd.Timedelta(hours=1)).to_numpy(); cb = px.reindex(hrs - pd.Timedelta(hours=1 + H)).to_numpy(); c1 = px.reindex(hrs + pd.Timedelta(hours=H - 1)).to_numpy()
        past, fut = c0 / cb - 1, c1 / c0 - 1; p = q.set_index("time_utc").p_up_flow.reindex(hrs).to_numpy()
        cm = np.r_[0, np.cumsum(miss)]; k = ((hrs - grid[0]) // pd.Timedelta(hours=1)).to_numpy()
        bad = (cm[np.clip(k + H, 0, len(grid))] - cm[np.clip(k - H, 0, None)]) > 0; fut[bad] = np.nan
    else:
        x = u3.read_forecasts("research/hybrid/quant/out/h2_flow_btc.csv", "H2_flow", D); hrs = pd.DatetimeIndex(D.days, tz="UTC")
        keep = hrs >= "2018-12-01"; hrs = hrs[keep]; p, past, fut = x["p_up_1"][keep], D.ret_known[keep], D.ret_exec[keep]
    e = pd.Series(np.abs(past)).shift(1).rolling(max(30, 720 // H), min_periods=20).mean().to_numpy()
    r = pd.Series(fut / e); exp = lambda v: v.expanding(200).mean().shift(1).to_numpy()   # outcome of row k-1 is known at row k
    U, Dn = exp(r.where(fut > 0)), exp(-r.where(fut < 0)); U = pd.Series(U).ffill().to_numpy(); Dn = pd.Series(Dn).ffill().to_numpy()
    ok = (hrs >= "2020-01-01") & np.isfinite(p) & np.isfinite(fut) & (fut != 0) & np.isfinite(e) & np.isfinite(U) & np.isfinite(Dn)
    old, new = (2 * p - 1) * e, (p * U - (1 - p) * Dn) * e; res = {}
    a, b = ok & (np.abs(old) > COST), ok & (np.abs(new) > COST)
    pnl = lambda E, t: (np.sign(E) * fut - COST)[t] * 1e4
    both = a & b
    res = dict(n=int(ok.sum()), published={k: pub[f"H2_{H}h" if H < 24 else "H2d"]["learning"][k] for k in ("n", "trades", "net_bp_per_trade")},
        U_in_eabs=round(float(np.nanmean(U[ok])), 3), Dn_in_eabs=round(float(np.nanmean(Dn[ok])), 3))
    for nm, E, t in (("shortcut", old, a), ("corrected", new, b)):
        z = pnl(E, t); res[nm] = dict(trades=int(t.sum()), net_bp_per_trade=round(float(z.mean()), 2), ci90=boot(z, 20), sum_pct=round(float(z.sum() / 100), 1))
    res["changed"] = dict(dropped=int((a & ~b).sum()), added=int((b & ~a).sum()), side_flipped=int((both & (np.sign(old) != np.sign(new))).sum()),
        dropped_net_bp=round(float(pnl(old, a & ~b).mean()), 2) if (a & ~b).any() else None, added_net_bp=round(float(pnl(new, b & ~a).mean()), 2) if (b & ~a).any() else None)
    out[f"{H}h"] = res
    pd.DataFrame(dict(time=hrs, old_edge=old, new_edge=new, p=p, fut=fut))[ok & (a != b)].round(6).to_csv(HERE + f"/out/intraday_changed_{H}h.csv", index=False)
json.dump(out, open(HERE + "/out/intraday.json", "w"), indent=1)
for k, v in out.items(): print(k, json.dumps(v))
