"""INTEL-1 downloads: open interest and long/short ratios by day for ten coins (Binance Vision daily metrics). Ends 30 June 2025. usage: fetch.py <raw folder> <coin...>"""
import io, os, sys, time, urllib.error, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
RAW = sys.argv[1]; DAYS = [str(d.date()) for d in pd.date_range("2021-12-01", "2025-06-30")]
def one(a):
    s, d = a
    for k in range(4):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/daily/metrics/{s}USDT/{s}USDT-metrics-{d}.zip", timeout=40).read())); x = pd.read_csv(z.open(z.namelist()[0])); x = x[x.create_time < "2025-07-01"]
            return dict(s=s, d=d, oi_first=x.sum_open_interest.iloc[0], oi=x.sum_open_interest.iloc[-1], oi_low=x.sum_open_interest.min(), oi_high=x.sum_open_interest.max(), top=x.sum_toptrader_long_short_ratio.iloc[-1], crowd=x.count_long_short_ratio.iloc[-1], taker=x.sum_taker_long_short_vol_ratio.mean())
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: pass
        time.sleep(1 + k)
for s in sys.argv[2:]:
    with ThreadPoolExecutor(24) as ex: L = [r for r in ex.map(one, [(s, d) for d in DAYS]) if r]
    pd.DataFrame(L).to_csv(f"{RAW}/i1/metrics_{s}.csv", index=False); print(s, len(L), flush=True)
