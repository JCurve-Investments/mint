#!/usr/bin/env python3
"""DIR-2 data: Yahoo daily closes for the breadth panels (PREREG_DIR2.md §2), stored in research/direction/data/.
Bar for exchange-local date D is available D+1 00:00 UTC (pit.py rule). Rows dated 2025-07-01 or later are dropped."""
import os, sys, csv, gzip, json, time, datetime as dt, urllib.request
from urllib.parse import urlencode
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "timemachine", "data"))
import pit  # noqa: E402

DATA = os.path.join(HERE, "data")
HOLD = dt.date(2025, 7, 1)
TICKERS = ["^GSPC", "^IXIC", "^N225", "^FTSE", "^GDAXI", "^HSI", "ZN=F", "ZB=F", "EURUSD=X", "GBPUSD=X", "AUDUSD=X",
           "JPY=X", "CHF=X", "SI=F", "HG=F", "PL=F", "CL=F", "NG=F", "ZC=F", "ZW=F", "ZS=F", "ETH-USD"]


def fname(tk):
    return tk.replace("^", "i_").replace("=", "_").replace("-", "_") + ".csv.gz"


def fetch(tk):
    q = urlencode({"period1": int(dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc).timestamp()),
                   "period2": int(dt.datetime(2025, 7, 2, tzinfo=dt.timezone.utc).timestamp()), "interval": "1d"})
    j = json.loads(pit.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(tk)}?{q}"))
    r = j["chart"]["result"][0]
    ts, qd = r.get("timestamp") or [], r["indicators"]["quote"][0]
    rows = {}
    for i, t in enumerate(ts):
        c = qd["close"][i]
        if c is None or not c > 0:
            continue
        d = pit.yahoo_trade_date(t, r["meta"])
        if d >= HOLD or d.weekday() >= 5 and not tk.endswith("-USD"):
            continue
        rows[d] = (d.isoformat() + "T00:00:00Z", (d + dt.timedelta(days=1)).isoformat() + "T00:00:00Z", c)
    os.makedirs(DATA, exist_ok=True)
    with gzip.open(os.path.join(DATA, fname(tk)), "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t", "available_at", "close"])
        for d in sorted(rows):
            w.writerow(rows[d])
    return len(rows), r["meta"].get("exchangeTimezoneName"), min(rows), max(rows)


if __name__ == "__main__":
    for tk in TICKERS:
        try:
            print(tk, *fetch(tk))
        except Exception as e:
            print(tk, "FAILED", e)
        time.sleep(1)
