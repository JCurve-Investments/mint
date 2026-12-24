"""Deribit ETH option trades with the trader's side (free public history reaches back to about 21 Nov 2024), one file a day, to 30 June 2025. Adapted from hybrid/options/dl_trades.py."""
import datetime as dt, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
A = "ETH"; O = f"/tmp/e8/raw/volopt/tape_{A}"; os.makedirs(O, exist_ok=True); C = ["timestamp", "instrument_name", "direction", "amount", "price", "iv", "index_price", "mark_price", "block_trade_id", "combo_id", "liquidation"]
def get(s, e):
    u = f"https://history.deribit.com/api/v2/public/get_last_trades_by_currency_and_time?currency={A}&kind=option&start_timestamp={s}&end_timestamp={e}&count=1000&sorting=asc"
    for k in range(8):
        try: return json.load(urllib.request.urlopen(u, timeout=60))["result"]
        except Exception: time.sleep(2 * (k + 1))
    raise RuntimeError(u)
def day(d):
    fn = f"{O}/{d}.parquet"
    if os.path.exists(fn): return
    s = int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp() * 1000); e = s + 86400000 - 1; assert e < 1751328000000; rows, seen = [], set()
    while True:
        r = get(s, e); tr = r["trades"]; new = [t for t in tr if t["trade_id"] not in seen]; seen |= {t["trade_id"] for t in new}; rows += new
        if not r["has_more"] or not tr: break
        s = max(tr[-1]["timestamp"], s) if new else tr[-1]["timestamp"] + 1
    x = pd.DataFrame(rows).reindex(columns=C); x["liquidation"] = x.liquidation.astype(str); x["combo_id"] = x.combo_id.astype(str); x["block_trade_id"] = x.block_trade_id.astype(str); x.to_parquet(fn + ".tmp", index=False); os.replace(fn + ".tmp", fn)
with ThreadPoolExecutor(6) as ex: list(ex.map(day, [dt.date(2024, 11, 21) + dt.timedelta(k) for k in range(222)]))
print("done")
