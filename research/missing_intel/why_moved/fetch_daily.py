#!/usr/bin/env python3
"""Daily series for the gold test (Yahoo chart API), hard stop 2025-06-30. All of these close at or before 16:15 New York."""
import os, sys, json, time, urllib.request
import pandas as pd
WM = os.environ.get("WM", "/tmp/mi1/why_moved")
END = int(pd.Timestamp("2025-07-01").timestamp())
for n, s in {"gld": "GLD", "spy": "SPY", "tnx": "%5ETNX", "dxy": "DX-Y.NYB", "ief": "IEF", "gdx": "GDX", "tip": "TIP", "uup": "UUP"}.items():
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=946684800&period2={END}&interval=1d&events=div%2Csplits"
    for k in range(5):
        try: j = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60)); break
        except Exception as e: print(n, e); time.sleep(5 * (k + 1))
    r = j["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    d = pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close", "volume")})
    d["d"] = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
    d = d.dropna(subset=["close"]).drop_duplicates("d").set_index("d"); d = d[d.index < "2025-07-01"]
    d.to_parquet(f"{WM}/d_{n}.parquet"); print(n, len(d), d.index[0].date(), d.index[-1].date(), "weekend bars", (d.index.dayofweek > 4).sum()); time.sleep(1)
