"""Binance USD-M BTCUSDT funding (Binance Vision) and Deribit BTC-PERPETUAL hourly funding, 2020-01..2025-06.
Usage: python -I fetch_funding.py OUTDIR"""
import sys, os, io, zipfile, json, urllib.request, time
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
CUT = 1751328000000
def get(u):
    for k in range(5):
        try:
            with urllib.request.urlopen(u, timeout=60) as r: return r.read()
        except Exception:
            time.sleep(2 + 3 * k)
    raise RuntimeError(u)
rows = []
for y in range(2020, 2026):
    for m in range(1, 13):
        if (y, m) > (2025, 6): break
        z = zipfile.ZipFile(io.BytesIO(get(f"https://data.binance.vision/data/futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-{y}-{m:02d}.zip")))
        for l in z.read(z.namelist()[0]).decode().splitlines():
            p = l.split(",")
            if p[0].isdigit() and int(p[0]) < CUT: rows.append((int(p[0]), float(p[2])))
open(os.path.join(OUT, "binance_funding.csv"), "w").write("ts_ms,rate\n" + "".join(f"{a},{b}\n" for a, b in rows))
d, t0 = [], 1577836800000
while t0 < CUT:
    t1 = min(t0 + 30 * 86400000, CUT - 1)
    r = json.loads(get(f"https://www.deribit.com/api/v2/public/get_funding_rate_history?instrument_name=BTC-PERPETUAL&start_timestamp={t0}&end_timestamp={t1}"))["result"]
    d += [(x["timestamp"], x["interest_1h"], x["interest_8h"], x["index_price"]) for x in r if x["timestamp"] < CUT]
    t0 = t1 + 1; time.sleep(0.3)
open(os.path.join(OUT, "deribit_funding.csv"), "w").write("ts_ms,i1h,i8h,index\n" + "".join(f"{a},{b},{c},{e}\n" for a, b, c, e in sorted(set(d))))
print(len(rows), len(d))
