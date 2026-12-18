"""Stage 3 shared helpers: price access, cost model, split, risk-adjusted metrics. READ-ONLY research (paper/backtest only)."""
import numpy as np, calendar, os
from datetime import datetime, timezone, timedelta
D = "/tmp/claude-0/s/829126457879/scratchpad/stage3/"
COST = 0.0018            # round trip: taker 0.05%x2 + slippage 3bp x2 + half-spread 1bp x2 (same as the paper engine)
FUND_H = 0.000006        # funding charged as a COST per hour held (abs. median hourly rate, conservative: always paid)
SPLIT = {"train": ("2024-01-01", "2025-07-01"), "val": ("2025-07-01", "2026-04-01"), "test": ("2026-04-01", "2027-01-01")}
_z = np.load(D + "m1.npz"); T0 = int(_z["t0"])
def _ffill(c, lim=5):
    c = c.copy(); idx = np.where(~np.isnan(c), np.arange(len(c)), 0); np.maximum.accumulate(idx, out=idx)
    gap = np.arange(len(c)) - idx; f = c[idx]; f[gap > lim] = np.nan; return f
_raw = {s: _z[s][3] for s in ("PF_XBTUSD", "PF_PAXGUSD")}
if os.path.exists(D + "m1_spot.npz"):   # gold: Kraken's 1-minute SPOT INDEX (the perp's own trade candles are 92% flat = stale)
    _raw["PF_PAXGUSD"] = np.load(D + "m1_spot.npz")["PF_PAXGUSD"][3][:len(_raw["PF_XBTUSD"])]
if os.environ.get("MINT_LONG") == "1":  # opt-in (stage 5): prepend 2022-2023 so stages 3-4 stay reproducible
    _o = np.load(D + "m1_2022.npz"); _os = np.load(D + "m1_spot_2022.npz"); T0 = int(_o["t0"])
    _raw = {"PF_XBTUSD": np.r_[_o["PF_XBTUSD"][3], _raw["PF_XBTUSD"]], "PF_PAXGUSD": np.r_[_os["PF_PAXGUSD"][3], _raw["PF_PAXGUSD"]]}
PX = {s: _ffill(v) for s, v in _raw.items()}       # close of minute i, short gaps filled
ASSET = {"Bitcoin": "PF_XBTUSD", "Gold": "PF_PAXGUSD"}
N = len(PX["PF_XBTUSD"])
def idx(dt):   # minute index whose CLOSE is the last price known at time dt
    return int((dt.timestamp() - T0) // 60) - 1
def ts(i): return datetime.fromtimestamp(T0 + (i + 1) * 60, timezone.utc)
def split_of(i):
    d = ts(i).strftime("%Y-%m-%d")
    for k, (a, b) in SPLIT.items():
        if a <= d < b: return k
def trade(s, i_entry, hold, side):
    """net log-return of a paper trade entered at close of minute i_entry, held `hold` minutes, side +1/-1."""
    p = PX[s]; j = i_entry + hold
    if j >= len(p) or np.isnan(p[i_entry]) or np.isnan(p[j]): return None
    return side * np.log(p[j] / p[i_entry]) - COST - FUND_H * hold / 60
def metrics(trades, seed=1):
    """trades: list of (minute_index, net_ret). Risk-adjusted: Sharpe from DAILY P&L over the calendar span (no-trade days = 0),
    max drawdown of cumulative (1x notional, non-compounded) P&L, day-block bootstrap 95% range of mean per trade."""
    if not trades: return {"n": 0}
    tr = sorted(trades); r = np.array([x for _, x in tr]); days = np.array([(T0 + i * 60) // 86400 for i, _ in tr])
    span = days.max() - days.min() + 1; daily = np.zeros(span); np.add.at(daily, days - days.min(), r)
    sharpe = daily.mean() / daily.std() * np.sqrt(365) if daily.std() > 0 else 0
    cum = np.cumsum(r); dd = (np.maximum.accumulate(np.r_[0, cum])[1:] - cum).max()
    ud = np.unique(days); g = {d: r[days == d] for d in ud}; rng = np.random.default_rng(seed); bs = []
    for _ in range(1000):
        pick = rng.choice(ud, len(ud)); x = np.concatenate([g[d] for d in pick]); bs.append(x.mean())
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"n": len(r), "per_yr": round(len(r) / span * 365, 1), "mean_bp": round(r.mean() * 1e4, 1), "ci_bp": (round(lo * 1e4, 1), round(hi * 1e4, 1)),
            "hit": round((r > 0).mean(), 3), "sharpe": round(sharpe, 2), "maxdd_pct": round(dd * 100, 2), "total_pct": round(r.sum() * 100, 2)}
