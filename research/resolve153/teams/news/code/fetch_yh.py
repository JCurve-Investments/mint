"""Yahoo daily bars, always ending 30 June 2025. usage: fetch_yh.py out.parquet symbol..."""
import urllib.request, urllib.parse, json, sys, time, pandas as pd, os
def one(m, s="1970-01-02", e="2025-07-01"):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(m)}?period1={int(pd.Timestamp(s).timestamp())}&period2={int(pd.Timestamp(e).timestamp())}&interval=1d&events=div%2Csplit"
    for k in range(3):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; d = pd.DataFrame(dict(date=pd.to_datetime(r["timestamp"], unit="s").floor("D"), o=q["open"], h=q["high"], l=q["low"], c=q["close"], v=q["volume"], adj=r["indicators"].get("adjclose", [{"adjclose": q["close"]}])[0]["adjclose"], m=m)); return d[d.date < "2025-07-01"].dropna(subset=["c"])
        except urllib.error.HTTPError as x:
            if x.code == 404: return None
            time.sleep(5 if x.code != 429 else 40)
        except Exception as x: time.sleep(2)
if __name__ == "__main__":
    f = sys.argv[1]; L = [one(m) for m in sys.argv[2:]]; pd.concat([x for x in L if x is not None]).to_parquet(f); print(pd.read_parquet(f).groupby("m").date.agg(["min", "max", "size"]))
