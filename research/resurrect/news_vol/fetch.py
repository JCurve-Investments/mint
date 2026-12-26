"""GLD daily bars with high and low, 2004 to 30 June 2025 (Yahoo). Writes OUTN/gld.csv."""
import json, os, urllib.request, pandas as pd
a, b = 1100000000, 1751320000; r = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/GLD?period1={a}&period2={b}&interval=1d", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())["chart"]["result"][0]
q = r["indicators"]["quote"][0]; d = pd.DataFrame(dict(date=pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d"), open=q["open"], high=q["high"], low=q["low"], close=q["close"], adj=r["indicators"]["adjclose"][0]["adjclose"])).dropna(); d = d[d.date < "2025-07-01"]
o = os.environ.get("E8_RAW", "/tmp/e8/raw") + "/news_vol"; os.makedirs(o, exist_ok=True); d.to_csv(f"{o}/gld.csv", index=False); print(len(d), d.date.iloc[0], d.date.iloc[-1])
