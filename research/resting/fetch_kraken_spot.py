"""Kraken XBT/USD trades from 23:50 to 01:03 UTC on chosen days. usage: fetch_kraken_spot.py days.txt out.parquet. Public data, about one call a second.
Reading stops once a trade has gone more than .06% beyond the 00:01 price on BOTH sides, because every fill rule used is settled by then."""
import json, os, sys, time, urllib.request
import pandas as pd
END = 1751328000; O = []; days = [int(x) for x in open(sys.argv[1])]; bad = []
def g(u):
    for k in range(8):
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research"}), timeout=25).read())
            if not r["error"]: return r["result"]
            time.sleep(4 * (k + 1))
        except Exception: time.sleep(2 * (k + 1))
def dump(): pd.DataFrame(O, columns="day t p q side kind".split()).to_parquet(sys.argv[2])
for n, d in enumerate(days):
    mark = None; lo = hi = None; s, e = (d - 240) * 10**9, min(d + 3780, END) * 10**9
    while s < e:
        t0 = time.time(); r = g(f"https://api.kraken.com/0/public/Trades?pair=XBTUSD&since={s}&count=1000")
        if r is None: bad.append(d); break
        x = [v for k, v in r.items() if k != "last"][0]; O += [(d, float(a[2]), float(a[0]), float(a[1]), a[3], a[4]) for a in x if a[2] * 1e9 < e]; l = int(r["last"])
        if l <= s or len(x) < 1000: break
        pre = [float(a[0]) for a in x if a[2] < d + 60]; mark = pre[-1] if pre else mark; aft = [float(a[0]) for a in x if a[2] >= d + 60]
        if aft and mark: lo, hi = min(aft + ([lo] if lo else [])), max(aft + ([hi] if hi else []))
        if lo and lo < mark * .9994 and hi > mark * 1.0006 and l > (d + 180) * 10**9: break
        s = l; time.sleep(max(0, 1.0 - (time.time() - t0)))
    if n % 20 == 0: dump(); print(n, len(O), flush=True)
dump(); print("done", len(O), "failed days", bad, flush=True)
