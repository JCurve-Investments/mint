"""Stage 3 data: Kraken Futures 1-minute TRADE candles, 2024-01-01 -> now, PF_XBTUSD and PF_PAXGUSD (free public API).
Output: m1_2022.npz with, per symbol, minute-index t0 (unix s) and float arrays o,h,l,c (NaN where no trade that minute)."""
import urllib.request, json, time, calendar, numpy as np, concurrent.futures as cf, sys
BASE = "https://futures.kraken.com/api/charts/v1/trade/{s}/1m?from={a}&to={b}"
T0 = calendar.timegm((2022, 1, 1, 0, 0, 0)); T1 = calendar.timegm((2024, 1, 1, 0, 0, 0)) - 60
def get(s, a, b):
    for k in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(BASE.format(s=s, a=a, b=b), headers={"User-Agent": "research"}), timeout=40)
            return json.load(r)["candles"]
        except Exception as e:
            time.sleep(2 * (k + 1))
    raise RuntimeError(f"failed {s} {a}")
out = {}
for s in ("PF_XBTUSD", "PF_PAXGUSD"):
    n = (T1 - T0) // 60 + 1; arr = np.full((4, n), np.nan, dtype=np.float64)
    chunks = [(a, min(a + 1999 * 60, T1)) for a in range(T0, T1, 2000 * 60)]
    with cf.ThreadPoolExecutor(6) as ex:
        for cs in ex.map(lambda ab: get(s, *ab), chunks):
            for c in cs:
                i = (c["time"] // 1000 - T0) // 60
                if 0 <= i < n: arr[:, i] = [float(c["open"]), float(c["high"]), float(c["low"]), float(c["close"])]
    print(s, n, "bars with trades:", int((~np.isnan(arr[3])).sum()), flush=True)
    out[s] = arr
np.savez_compressed("m1_2022.npz", t0=T0, **out)
