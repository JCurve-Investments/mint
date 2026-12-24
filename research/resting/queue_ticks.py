"""RESTING-1: queue position on real ticks (Binance BTCUSD coin-margined perpetual, best bid/ask with sizes, 24 days). A buy and a sell of 8 contracts (800 dollars) every 10 minutes joins the back of the queue 1 s after the decision.
rules: 0 only a trade beyond the price fills; 1 queue served by trades, nobody ahead cancels; 2 cancellations spread evenly over the queue."""
import glob, io, json, os, sys, zipfile
import numpy as np, pandas as pd, numba as nb
from concurrent.futures import ProcessPoolExecutor
R = os.environ.get("TICKS", "/tmp/w/bk"); HERE = os.path.dirname(os.path.abspath(__file__)); SIZE = 8.; WAIT = 1800000
@nb.njit
def fill(rule, g, t0, p, ahead, tt, tp, tq, ts, bt, bp, bq, end, size):
    """time of the fill in ms, 0 if none. g 1 buy, -1 sell. ts: 1 if the taker bought."""
    i = np.searchsorted(tt, t0); j = np.searchsorted(bt, t0); q = ahead; last = ahead; traded = 0.; seen = 0.
    while i < len(tt) and tt[i] <= end:
        if rule == 2:
            while j < len(bt) and bt[j] < tt[i]:
                if bp[j] == p:
                    drop = last - bq[j] - seen          # fall in size not explained by trades = cancellations
                    if drop > 0 and last - seen > 0: q -= drop * min(1., max(q, 0.) / (last - seen))
                    last = bq[j]; seen = 0.
                j += 1
        if g * (p - tp[i]) > 0: return tt[i]
        if rule and tp[i] == p and ts[i] == (0 if g > 0 else 1):
            q -= tq[i]; seen += tq[i]
            if q + size <= 0: return tt[i]
        i += 1
    return 0
def day(f):
    b = pd.read_csv(f, usecols=["best_bid_price", "best_bid_qty", "best_ask_price", "best_ask_qty", "transaction_time"], dtype=float); b = b.sort_values("transaction_time", kind="stable"); a = pd.read_csv(f.replace("bookTicker", "aggTrades")); a = a.sort_values("transact_time", kind="stable")
    bt = b.transaction_time.values.astype(np.int64); B, BQ, A, AQ = (b[c].values for c in ("best_bid_price", "best_bid_qty", "best_ask_price", "best_ask_qty")); mid = (A + B) / 2; tt = a.transact_time.values.astype(np.int64); tp = a.price.values.astype(float); tq = a.quantity.values.astype(float); m = a.is_buyer_maker; ts = (~(m if m.dtype == bool else m.astype(str).str.lower().eq("true"))).values.astype(np.int64); d0 = bt[0] // 86400000 * 86400000; O = []
    at = lambda t: max(np.searchsorted(bt, t, side="right") - 1, 0)
    for t in range(max(d0, bt[0]) + 600000, min(d0 + 86400000, bt[-1]) - WAIT - 400000, 600000):
        k = at(t); a0 = t + 1000; i = at(a0); e = at(a0 + WAIT); trend = np.sign(mid[k] - mid[at(max(t - 14400000, bt[0]))])
        for g in (1, -1):
            p = B[i] if g > 0 else A[i]; ah = BQ[i] if g > 0 else AQ[i]; now = A[i] if g > 0 else B[i]; row = dict(day=os.path.basename(f)[-14:-4], g=g, with_move=int(g == trend), ahead=ah, spread=1e4 * (A[i] / B[i] - 1))
            for r in (0, 1, 2):
                x = fill(r, g, a0, p, ah, tt, tp, tq, ts, bt, B if g > 0 else A, BQ if g > 0 else AQ, a0 + WAIT, SIZE); row[f"f{r}"] = int(x > 0); row[f"m{r}"] = (x - a0) / 60000 if x else np.nan; ex = p if x else (A[e] if g > 0 else B[e]); row[f"s{r}"] = 1e4 * g * (now - ex) / now
                for nm, dt in (("0.2s", 200), ("1s", 1000), ("60s", 60000), ("300s", 300000)): row[f"after{nm}_{r}"] = 1e4 * g * (mid[at(x + dt)] / p - 1) if x else np.nan
            y = row["m0"]; n = 0
            # minute rule used in the long samples: known only at the end of the minute in which a trade went beyond the price
            z = a0 + (int(y) + 1) * 60000 if y == y else 0; row["end_minute"] = 1e4 * g * (mid[at(z)] / p - 1) if z else np.nan
            O.append(row)
    return pd.DataFrame(O)
if __name__ == "__main__":
    F = [f for f in sorted(glob.glob(f"{R}/*bookTicker*.zip")) if os.path.exists(f.replace("bookTicker", "aggTrades"))]
    with ProcessPoolExecutor(3) as ex: X = pd.concat(ex.map(day, F))
    X.to_parquet("/tmp/w/queue.parquet")
    def ts(x, d): x, d = x[x.notna()], d[x.notna()]; m = x.groupby(d).agg(["sum", "size"]); v = x.mean(); return [round(float(v), 3), round(float(((m["sum"] - v * m["size"]) ** 2).sum() ** .5 / len(x)), 3)]
    O = dict(days=X.day.nunique(), orders=len(X), unit="hundredths of a percent; [value, error with days as units]", spread=ts(X.spread, X.day), queue_ahead_median_contracts=float(X.ahead.median()))
    for r, n in enumerate(("beyond the price only", "queue, nobody cancels", "queue, even cancellations")):
        for k, q in (("all", X), ("with the 4 h move", X[X.with_move == 1]), ("against it", X[X.with_move == 0])): O[f"{n} | {k}"] = dict(filled_30min=round(float(q[f"f{r}"].mean()), 4), filled_5min=round(float((q[f"m{r}"] <= 5).mean()), 4), median_minutes=round(float(q[f"m{r}"].median()), 2), saving_before_fees=ts(q[f"s{r}"], q.day), price_after_fill={h: ts(q[f"after{h}_{r}"], q.day) for h in ("0.2s", "1s", "60s", "300s")})
    O["price at the end of the fill minute"] = ts(X.end_minute, X.day); json.dump(O, open(f"{HERE}/out/queue_ticks.json", "w"), indent=1); print(json.dumps(O, indent=0))
