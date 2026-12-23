"""BOTTLENECK-1 downloads. usage: fetch.py <raw folder>. Requests end at 30 Jun 2025: no locked day is asked for."""
import datetime as dt, json, os, sys, time, urllib.request
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
RAW = sys.argv[1] + "/b1"; os.makedirs(RAW, exist_ok=True); A, B = 473385600, 1751328000          # 1985-01-01, 2025-07-01 00:00 UTC (not included)
def go(s):
    if os.path.exists(f"{RAW}/{s.strip('^').replace('=', '')}.csv"): return f"{s} kept"
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(s)}?period1={A}&period2={B}&interval=1d&events=div%2Csplit"
    for k in range(5):
        try: r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read())["chart"]["result"][0]; break
        except Exception as e: err = e; time.sleep(2 ** k)
    else: return f"{s} FAILED {err}"
    q = r["indicators"]["quote"][0]; adj = r["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["close"]; n = 0; d = ""
    with open(f"{RAW}/{s.strip('^').replace('=', '')}.csv", "w") as f:
        f.write("date,open,close,adj,volume\n")
        for t, o, c, a, v in zip(r["timestamp"], q["open"], q["close"], adj, q["volume"]):
            d = dt.datetime.fromtimestamp(t, ZoneInfo(r["meta"]["exchangeTimezoneName"])).strftime("%Y-%m-%d")          # not meta.gmtoffset: it is today's offset and moves summer days back by one
            if c and d < "2025-07-01": f.write(f"{d},{o},{c},{a},{v}\n"); n += 1
    return f"{s} {n} {d}"
with ThreadPoolExecutor(8) as ex: print("\n".join(ex.map(go, "GLD GDX SLV SPY ^VIX ^TNX DX-Y.NYB TIP ^GVZ MARA RIOT MSTR COIN BTC=F BITX BITU GBTC SIL XOP USO COPX CPER ^HUI GC=F SI=F HG=F CL=F HO=F NG=F ZC=F ZS=F ZW=F KC=F SB=F CT=F LE=F ZN=F ZB=F 6E=F 6J=F 6B=F 6A=F ES=F NQ=F ^N225 ^FTSE ^GDAXI ^HSI ^AXJO ^GSPC".split())))
