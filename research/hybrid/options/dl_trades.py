"""Download all Deribit BTC option trades per UTC day from history.deribit.com (free public API).
Usage: dl_trades.py START END OUTDIR [workers]"""
import json, urllib.request, time, sys, os, datetime as dt
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
H = "https://history.deribit.com/api/v2/public/get_last_trades_by_currency_and_time"
def get(s, e):
    u = f"{H}?currency=BTC&kind=option&start_timestamp={s}&end_timestamp={e}&count=1000&sorting=asc"
    for k in range(8):
        try:
            return json.load(urllib.request.urlopen(u, timeout=60))["result"]
        except Exception as ex:
            time.sleep(2 * (k + 1))
    raise RuntimeError(u)
def day(d, out):
    fn = os.path.join(out, f"{d}.parquet")
    if os.path.exists(fn): return d, -1
    s0 = int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp() * 1000); e = s0 + 86400000 - 1
    s, rows, seen = s0, [], set()
    while True:
        r = get(s, e); tr = r["trades"]
        new = [t for t in tr if t["trade_id"] not in seen]
        for t in new: seen.add(t["trade_id"])
        rows += new
        if not r["has_more"] or not tr: break
        ns = tr[-1]["timestamp"]
        s = ns if ns > s else s + 1
        if not new: s = ns + 1
    df = pd.DataFrame(rows)
    df.to_parquet(fn + ".tmp", index=False); os.replace(fn + ".tmp", fn)
    return d, len(df)
if __name__ == "__main__":
    a, b, out = dt.date.fromisoformat(sys.argv[1]), dt.date.fromisoformat(sys.argv[2]), sys.argv[3]
    w = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    os.makedirs(out, exist_ok=True)
    days = [a + dt.timedelta(k) for k in range((b - a).days + 1)]
    with ThreadPoolExecutor(w) as ex:
        for d, n in ex.map(lambda d: day(d, out), days):
            print(d, n, flush=True)
