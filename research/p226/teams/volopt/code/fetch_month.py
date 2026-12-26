#!/usr/bin/env python3
"""Downloads for MI-1 track D. Everything is cut at 2025-06-30 at request time. argv[1] = raw folder.
Deribit's public chart endpoint returns hourly OHLC + volume of TRADED prices for expired options back to 2017 (free)."""
import sys, os, io, json, time, zipfile, urllib.request, datetime as dt
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
RAW = sys.argv[1]; UTC = dt.timezone.utc
CUT = dt.datetime(2025, 7, 1, tzinfo=UTC); CUTMS = int(CUT.timestamp() * 1000)
API = "https://www.deribit.com/api/v2/public/"
def get(u, tries=6):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        except Exception as e:
            if getattr(e, "code", 0) == 404: raise
            time.sleep(1.5 * 2 ** k)
    raise RuntimeError(u)
ms = lambda d: int(d.timestamp() * 1000)

def spot(cur):
    f = f"{RAW}/{cur}_1h.parquet"
    if not os.path.exists(f):
        L = []
        for p in pd.period_range("2017-08", "2025-06", freq="M"):
            z = zipfile.ZipFile(io.BytesIO(get(f"https://data.binance.vision/data/spot/monthly/klines/{cur}USDT/1h/{cur}USDT-1h-{p}.zip")))
            a = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4]); a.columns = ["t", "o", "h", "l", "c"]
            a.t = np.where(a.t > 1e14, a.t // 1000, a.t); L.append(a)
        a = pd.concat(L).drop_duplicates("t"); assert a.t.max() < CUTMS; a.to_parquet(f)
    return pd.read_parquet(f).set_index("t")

def delivery(cur):
    f = f"{RAW}/{cur}_delivery.csv"
    if os.path.exists(f): return
    off = (dt.date.today() - dt.date(2025, 6, 30)).days + 2     # skip the locked holdout: never requested
    L = []
    while True:
        r = json.loads(get(API + f"get_delivery_prices?index_name={cur.lower()}_usd&offset={off}&count=100"))["result"]["data"]
        L += r; off += len(r)
        if not r: break
    d = pd.DataFrame(L); assert d.date.max() < "2025-07-01", d.date.max(); d.sort_values("date").to_csv(f, index=False)
    print(cur, "delivery", d.date.min(), d.date.max(), len(d))

def instruments(cur):
    f = f"{RAW}/{cur}_inst.parquet"
    if not os.path.exists(f):
        r = json.loads(get(f"https://history.deribit.com/api/v2/public/get_instruments?currency={cur}&kind=option&expired=true&include_old=true&count=10000"))["result"]
        d = pd.DataFrame([(x["instrument_name"], x["expiration_timestamp"], x["creation_timestamp"], x["strike"], x["option_type"][0]) for x in r
                          if x["expiration_timestamp"] < CUTMS], columns=["name", "exp", "created", "K", "cp"]).drop_duplicates("name")
        d.to_parquet(f)
    return pd.read_parquet(f)

def candles(jobs, f):
    """jobs: list of (key, instrument, start_ms, end_ms). Keeps only hours that actually traded."""
    if os.path.exists(f): return
    def one(j):
        k, n, a, b = j; assert b <= CUTMS
        r = json.loads(get(API + f"get_tradingview_chart_data?instrument_name={n}&start_timestamp={a}&end_timestamp={b}&resolution=60"))["result"]
        return [(k, n, t, c, h, l, v) for t, c, h, l, v in zip(r["ticks"], r["close"], r["high"], r["low"], r["volume"]) if v > 0 and a <= t < b]
    with ThreadPoolExecutor(5) as ex: L = [x for r in ex.map(one, jobs) for x in r]
    pd.DataFrame(L, columns=["key", "name", "t", "c", "h", "l", "v"]).to_parquet(f); print(f, len(jobs), "requests", len(L), "traded hours", flush=True)

def last_fridays():
    L = []
    for p in pd.period_range("2017-08", "2025-06", freq="M"):
        d = p.end_time.date()
        while d.weekday() != 4: d -= dt.timedelta(days=1)
        L.append(dt.datetime(d.year, d.month, d.day, 8, tzinfo=UTC))
    return L

if __name__ == "__main__":
    for cur in ("BTC", "ETH"):
        S = spot(cur); delivery(cur); I = instruments(cur); I["e"] = I.exp
        F = last_fridays(); jobs = []
        for a, b in zip(F[:-1], F[1:]):                         # entry on expiry day a, option expiring b
            t0, t1 = ms(a + dt.timedelta(hours=1)), ms(a + dt.timedelta(hours=16)); s = S.c.get(t1 - 3600000)
            if s is None: continue
            q = I[(I.exp == ms(b)) & (I.K > .55 * s) & (I.K < 1.8 * s) & (I.created < t1)]
            jobs += [(f"{a:%Y-%m-%d}", n, t0, t1) for n in q.name]
        candles(jobs, f"{RAW}/{cur}_monthly.parquet")
        if cur == "ETH": continue
        jobs = []; g = {e: x for e, x in I.groupby("exp")}
        d = dt.datetime(2019, 6, 1, tzinfo=UTC)
        while d < dt.datetime(2025, 6, 30, tzinfo=UTC):         # value known at d 00:00; first expiry >= 30 h ahead, <= 80 h
            s = S.c.get(ms(d) - 3600000)
            e = next((ms(d + dt.timedelta(hours=8 + 24 * k)) for k in (1, 2, 3) if ms(d + dt.timedelta(hours=8 + 24 * k)) in g), None)
            if s and e:
                x = g[e]; x = x[x.created < ms(d)]; ks = sorted(x.K.unique(), key=lambda k: abs(np.log(k / s)))[:3]
                jobs += [(f"{d:%Y-%m-%d}", n, ms(d) - 6 * 3600000, ms(d)) for n in x[x.K.isin(ks)].name]
            d += dt.timedelta(days=1)
        candles(jobs, f"{RAW}/BTC_daily.parquet")
