#!/usr/bin/env python3
"""MI-1 Track C2 raw data for the coins in out/universe.csv (and BTC): 5-minute klines, 5-minute open interest (exists from
2021-12 for altcoins), funding. One parquet per coin. Nothing dated 2025-07-01 or later is requested."""
import os, io, sys
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import pandas as pd
import universe as U
WP, B, CUT = U.WP, U.B, U.CUT
def need(u):
    """months per coin: membership quarters plus two warm-up months (720 h of history) and one month after (last outcomes)"""
    N = {}
    for r in u.itertuples(): N.setdefault(r.s, set()).update(str(p) for p in pd.period_range(r.q0 - pd.DateOffset(months=2), r.q1, freq="M") if str(p) <= "2025-06")
    N["BTCUSDT"] = {str(p) for p in pd.period_range("2020-07", "2025-06", freq="M")}; return N
def fund(key):
    b = U.get(B + key)
    if b is None: return None
    d = pd.read_csv(io.BytesIO(U.unzip(b))); return pd.DataFrame({"t": pd.to_datetime(d.iloc[:, 0], unit="ms", utc=True), "f": d["last_funding_rate"].astype(float)})
def met(key):
    try: d = pd.read_csv(io.BytesIO(U.unzip(U.get(B + key))), usecols=["create_time", "sum_open_interest"])
    except Exception as e: print("bad metrics", key, e); return None
    return pd.DataFrame({"t": pd.to_datetime(d.create_time, utc=True), "oi": d.sum_open_interest.astype(float)})
def coin(a):
    s, M = a; o = {}
    if all(os.path.exists(f"{WP}/{k}_{s}.parquet") for k in "kmf"): return s, "cached"
    with ThreadPoolExecutor(12) as ex:
        ks = [k for k in U.upto(U.ls(f"data/futures/um/monthly/klines/{s}/5m/")) if k[-11:-4] in M]
        d = pd.concat(ex.map(U.kl, ks)).drop_duplicates("t").sort_values("t"); d = d[d.t < CUT]; d.to_parquet(f"{WP}/k_{s}.parquet", index=False)
        fs = [k for k in U.upto(U.ls(f"data/futures/um/monthly/fundingRate/{s}/")) if k[-11:-4] in M]
        F = [x for x in ex.map(fund, fs) if x is not None]; F = pd.concat(F).drop_duplicates("t").sort_values("t") if F else pd.DataFrame({"t": [], "f": []}); F.to_parquet(f"{WP}/f_{s}.parquet", index=False)
        P = f"data/futures/um/daily/metrics/{s}/{s}-metrics-"; ms = [k for k in U.upto(U.ls(P, start=P + "2020-06-01")) if k[-14:-7] in M]
        m = [x for x in ex.map(met, ms) if x is not None]; m = pd.concat(m).drop_duplicates("t").sort_values("t") if m else pd.DataFrame({"t": pd.Series([], dtype="datetime64[ns, UTC]"), "oi": []})
        m[m.t < CUT].to_parquet(f"{WP}/m_{s}.parquet", index=False)
    return s, len(ks), len(M), len(d), len(ms), len(F)
if __name__ == "__main__":
    N = need(pd.read_csv(f"{U.OUT}/universe.csv", parse_dates=["q0", "q1"])); print(len(N), "coins", sum(map(len, N.values())), "coin-months", flush=True)
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(coin, sorted(N.items())): print(*r, flush=True)
