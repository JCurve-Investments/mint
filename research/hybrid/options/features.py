"""HYB-2 options: dealer-gamma features from Deribit option trades (PREREG_HYB2_OPT.md section 2).

Input: per-day trade parquet files (dl_trades.py) in RAW/trades/YYYY-MM-DD.parquet.
Output: out/gex_daily.csv with, per UTC day d:
  gex      dealer gamma at 00:00 UTC of d (BTC delta per 1% move), instruments <= 35 d to expiry, window [T-W, T)
  gex_exp  dealer gamma at 07:00 UTC of d, only instruments expiring 08:00 UTC that day with |K/S-1| <= 5%
  s0, s7   index price at those moments; n0, n7 instruments used
Assumption A1: taker = customer, maker = dealer. Dealer position = -(signed taker amount over the window).
"""
import os, sys, math, datetime as dt
import numpy as np, pandas as pd

RAW = os.environ.get("HYB2_RAW", "/tmp/hyb2/raw")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
MON = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def parse(name):
    _, e, k, cp = name.split("-")
    d = int(e[:-5]); m = MON[e[-5:-2]]; y = 2000 + int(e[-2:])
    return dt.datetime(y, m, d, 8, tzinfo=dt.timezone.utc), float(k), cp


def gamma(S, K, tau, sig):
    if tau <= 0 or sig <= 0:
        return 0.0
    d1 = (math.log(S / K) + 0.5 * sig * sig * tau) / (sig * math.sqrt(tau))
    return math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) / (S * sig * math.sqrt(tau))


def load_days(d0, d1):
    out = {}
    d = d0
    while d <= d1:
        fn = os.path.join(RAW, "trades", f"{d}.parquet")
        if os.path.exists(fn):
            x = pd.read_parquet(fn, columns=["timestamp", "instrument_name", "direction", "amount", "iv", "index_price"])
            x["sgn"] = np.where(x.direction == "buy", 1.0, -1.0) * x.amount
            out[d] = x
        d += dt.timedelta(1)
    return out


def segment(days, a, b):
    """All trades with a <= timestamp < b (datetimes)."""
    ta, tb = int(a.timestamp() * 1000), int(b.timestamp() * 1000)
    parts = []
    d = a.date()
    while d <= b.date():
        x = days.get(d)
        if x is not None:
            parts.append(x[(x.timestamp >= ta) & (x.timestamp < tb)])
        d += dt.timedelta(1)
    return pd.concat(parts) if parts else pd.DataFrame(columns=["timestamp", "instrument_name", "sgn", "iv", "index_price"])


def gex_at(days, T, window_days, max_tte_days=35.0, only_expiry=None, band=None):
    win = segment(days, T - dt.timedelta(days=window_days), T)
    last24 = segment(days, T - dt.timedelta(days=1), T)
    if len(last24) == 0:
        return np.nan, np.nan, 0
    S = float(last24.sort_values("timestamp").index_price.iloc[-1])
    pos = win.groupby("instrument_name").sgn.sum()
    ivl = last24.sort_values("timestamp").groupby("instrument_name").iv.last() / 100.0
    meta = {n: parse(n) for n in pos.index}
    # nearest-strike same-expiry iv fallback
    by_exp = {}
    for n, v in ivl.items():
        e, k, _ = parse(n)
        by_exp.setdefault(e, []).append((k, v))
    g, used = 0.0, 0
    for n, cust in pos.items():
        e, k, cp = meta[n]
        tau = (e - T).total_seconds() / (365.0 * 86400)
        if tau <= 0 or tau > max_tte_days / 365.0:
            continue
        if only_expiry is not None and e != only_expiry:
            continue
        if band is not None and abs(k / S - 1) > band:
            continue
        sig = ivl.get(n)
        if sig is None or not np.isfinite(sig):
            c = by_exp.get(e)
            if not c:
                continue
            sig = min(c, key=lambda kv: abs(kv[0] - k))[1]
        g += -cust * gamma(S, k, tau, sig) * S * 0.01
        used += 1
    return g, S, used


def build(d0=dt.date(2024, 12, 19), d1=dt.date(2025, 6, 30), window=28, first=dt.date(2024, 11, 21)):
    days = load_days(first, d1)
    rows = []
    d = d0
    while d <= d1:
        T0 = dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc)
        T7 = T0 + dt.timedelta(hours=7)
        if (T0 - dt.timedelta(days=window)).date() < first:
            d += dt.timedelta(1); continue
        g0, s0, n0 = gex_at(days, T0, window)
        g7, s7, n7 = gex_at(days, T7, window, only_expiry=T0 + dt.timedelta(hours=8), band=0.05)
        rows.append(dict(date=str(d), gex=g0, s0=s0, n0=n0, gex_exp=g7, s7=s7, n7=n7))
        d += dt.timedelta(1)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for w in (28, 14, 56):
        f = build(window=w)
        f.to_csv(os.path.join(OUT, f"gex_daily_w{w}.csv"), index=False)
        print(w, len(f), f[["gex", "gex_exp"]].describe().round(2).to_string())
