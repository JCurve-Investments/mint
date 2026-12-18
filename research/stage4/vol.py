"""Stage 4: volatility-based RISK MANAGEMENT as a complementary overlay (backtest only, paper research).
An overlay scales the exposure of ANY position (buy-and-hold or a directional signal); it never chooses direction.
Datasets: (H) Kraken hourly 2024-01..2026-12 from 1-minute data (BTC perp trades, gold spot index), perp funding charged;
          (D) Yahoo daily BTC-USD 2014-09.. and COMEX gold GC=F 2000-08.. (independent, long history; spot-like, no funding).
Overlays: VT  = vol targeting, w = min(1, target / forecast vol)  (no leverage, as in the paper engine)
          EV  = event de-risking (H only): half exposure 08:00-10:00 New York on weekdays and 14:00-16:00 on FOMC days
Positions: BH (always long), TSMOM (directional example: sign of trailing 30-day return, long/short), each raw and with overlays.
Fair benchmarks: every overlay is compared with the SAME position held at a CONSTANT exposure equal to the overlay's average
exposure in that period (exposure-matched) -> separates 'timing risk' from 'simply holding less'.
Selection: forecast half-life chosen on train by Sharpe; the overlay must beat its exposure-matched benchmark on validation;
then reported once on the untouched test. Costs: 0.09% per unit of exposure traded (0.18% round trip), rebalance only when
the target weight moves > 0.10; H: funding 5.3%/yr paid by longs (received by shorts), real hourly rates where known."""
import numpy as np, pickle, json, sys
from datetime import datetime, timezone, date
from zoneinfo import ZoneInfo
sys.path.insert(0, "/tmp/claude-0/s/829126457879/scratchpad/stage3")
NY = ZoneInfo("America/New_York"); HALF = 0.0009; BAND = 0.10
FOMC = {"2024-01-31","2024-03-20","2024-05-01","2024-06-12","2024-07-31","2024-09-18","2024-11-07","2024-12-18","2025-01-29","2025-03-19",
        "2025-05-07","2025-06-18","2025-07-30","2025-09-17","2025-10-29","2025-12-10","2026-01-28","2026-03-18","2026-04-29","2026-06-17",
        "2026-07-29","2026-09-16","2026-10-28","2026-12-09"}
def ewvol(r, hl):
    a = 1 - 0.5 ** (1 / hl); v = np.empty(len(r)); s = np.nanvar(r[:max(hl, 20)])
    for i, x in enumerate(r): v[i] = s; s = (1 - a) * s + a * x * x          # v[i] uses returns BEFORE i only
    return np.sqrt(v)
def sim(r, w, fund, ppy):
    """r[i]: return of period i; w[i]: target weight decided before period i. Band rebalancing, costs, funding."""
    held = np.zeros(len(r)); cur = 0.0; cost = np.zeros(len(r))
    for i in range(len(r)):
        if abs(w[i] - cur) > BAND or (w[i] == 0) != (cur == 0) or np.sign(w[i]) != np.sign(cur):
            cost[i] = abs(w[i] - cur) * HALF; cur = w[i]
        held[i] = cur
    net = held * r - cost - held * fund
    return net, held, cost
def stats(net, held, cost, ppy):
    eq = np.cumprod(1 + net); dd = (1 - eq / np.maximum.accumulate(eq)).max(); yrs = len(net) / ppy
    vol = net.std() * np.sqrt(ppy)
    return {"cagr_pct": round((eq[-1] ** (1 / yrs) - 1) * 100, 1), "vol_pct": round(vol * 100, 1),
            "sharpe": round(net.mean() * ppy / vol, 2) if vol else 0, "maxdd_pct": round(dd * 100, 1),
            "avg_exposure": round(np.abs(held).mean(), 2), "cost_pct_yr": round(cost.sum() / yrs * 100, 2)}
def evaluate(name, t, r, fund, ppy, splits, ev_mask=None, hls=(10, 20, 60)):
    out = {}; seg = {k: (t >= a) & (t < b) for k, (a, b) in splits.items()}
    lr = np.log1p(r); mom_n = int(30 * ppy / 365)
    mom = np.r_[np.zeros(mom_n + 1), np.sign(np.convolve(lr, np.ones(mom_n), "valid"))[:-1]][:len(r)]   # sign of trailing 30d, known before period
    pos = {"BH": np.ones(len(r)), "TSMOM": mom}
    target = {}
    for P, base in pos.items():
        variants = {}
        for hl in hls:
            sv = ewvol(r, hl) * np.sqrt(ppy); tgt = np.nanmedian(sv[seg["train"]])          # target = median TRAIN vol (no look-ahead into val/test)
            variants[hl] = base * np.minimum(1, tgt / np.maximum(sv, 1e-9))
        best_hl = max(hls, key=lambda h: stats(*sim(r[seg["train"]], variants[h][seg["train"]], fund[seg["train"]], ppy), ppy)["sharpe"])
        ws = {P: base, P + "+VT": variants[best_hl]}
        if ev_mask is not None:
            ws[P + "+EV"] = base * np.where(ev_mask, 0.5, 1); ws[P + "+VT+EV"] = variants[best_hl] * np.where(ev_mask, 0.5, 1)
        for k, w in ws.items():
            out[k] = {"half_life": best_hl if "VT" in k else None}
            for sp, m in seg.items():
                s = stats(*sim(r[m], w[m], fund[m], ppy), ppy)
                if k != P:     # exposure-matched benchmark: same position, constant exposure = overlay's average exposure
                    c = s["avg_exposure"] / max(np.abs(base[m]).mean(), 1e-9)
                    s["matched"] = stats(*sim(r[m], base[m] * c, fund[m], ppy), ppy)
                out[k][sp] = s
    return out
res = {}
# ---- (H) Kraken hourly from 1-minute closes
import common as C
for a, s in (("BTC", "PF_XBTUSD"), ("Gold", "PF_PAXGUSD")):
    p = C.PX[s][59::60]; ok = ~np.isnan(p); tt = np.array([C.T0 + (60 * k + 60) * 60 for k in range(len(p))])
    p, tt = p[ok], tt[ok]; r = np.r_[p[1:] / p[:-1] - 1]; t = tt[1:]
    dts = [datetime.fromtimestamp(x - 3600, NY) for x in t]                        # NY time at the START of each hour
    ev = np.array([(d.weekday() < 5 and d.hour in (8, 9)) or (d.strftime("%Y-%m-%d") in FOMC and d.hour in (14, 15)) for d in dts])
    fund = np.full(len(r), 6e-6)
    raw = pickle.load(open("/tmp/claude-0/s/829126457879/scratchpad/stage1/data.pkl", "rb"))[s]["funding"]
    fmap = {int(d.timestamp()) // 3600: v for d, v in raw}
    fund = np.array([fmap.get((x - 3600) // 3600, 6e-6) for x in t])
    sp = {k: (datetime.fromisoformat(a_ + "T00:00:00+00:00").timestamp(), datetime.fromisoformat(b_ + "T00:00:00+00:00").timestamp())
          for k, (a_, b_) in C.SPLIT.items()}
    res["H_" + a] = evaluate("H_" + a, t, r, fund, 24 * 365, sp, ev, hls=(24, 72, 168))
# ---- (D) Yahoo daily, long history
Y = pickle.load(open("daily.pkl", "rb"))
for a, s, ppy in (("BTC", "BTC-USD", 365), ("Gold", "GC=F", 252)):
    t = np.array([x for x, _ in Y[s]], float); p = np.array([v for _, v in Y[s]], float); r = p[1:] / p[:-1] - 1; t = t[1:]
    ts = lambda d: datetime.fromisoformat(d + "T00:00:00+00:00").timestamp()
    sp = {"train": (0, ts("2019-01-01")), "val": (ts("2019-01-01"), ts("2022-01-01")), "test": (ts("2022-01-01"), 4e9)}
    res["D_" + a] = evaluate("D_" + a, t, r, np.zeros(len(r)), ppy, sp, None, hls=(10, 20, 60))
json.dump(res, open("vol.json", "w"), indent=1)
for ds, v in res.items():
    for k, x in v.items():
        f = lambda sp: f"{x[sp]['sharpe']:5.2f}/{x[sp]['maxdd_pct']:5.1f}%/{x[sp]['cagr_pct']:6.1f}%" + (f" vs matched {x[sp]['matched']['sharpe']:5.2f}/{x[sp]['matched']['maxdd_pct']:5.1f}%" if 'matched' in x[sp] else "")
        print(f"{ds:7s} {k:13s} hl={x['half_life']} | VAL {f('val')} | TEST {f('test')} exp {x['test']['avg_exposure']} cost {x['test']['cost_pct_yr']}%/yr")
