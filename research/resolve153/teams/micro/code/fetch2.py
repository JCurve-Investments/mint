"""Yahoo funds never used for the heavy-volume question, hourly shares (26 Dec 2024 to June 2025), CoinMetrics exchange flows of other coins. All requests end 30 June 2025."""
import json, sys, time, urllib.request, urllib.parse
import pandas as pd, numpy as np
from concurrent.futures import ThreadPoolExecutor
O = "/tmp/e8/raw/r153_micro"; Z = int(pd.Timestamp("2025-07-01").value // 10**9) - 1
def g(u):
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
        except Exception as e: err = e; time.sleep(1 + k)
    return None
def yh(s, iv="1d", a=0):
    x = g(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1={a}&period2={Z}&interval={iv}")
    try: r = x["chart"]["result"][0]; q = r["indicators"]["quote"][0]; tz = r["meta"].get("exchangeTimezoneName", "UTC"); t = pd.to_datetime(np.array(r["timestamp"]), unit="s", utc=True).tz_convert(tz).tz_localize(None); ad = (r["indicators"].get("adjclose") or [{}])[0].get("adjclose") or q["close"]; return pd.DataFrame(dict(s=s, t=t, o=q["open"], c=q["close"], v=q["volume"], adj=ad)).dropna()
    except Exception as e: print("no", s, type(e).__name__); return None
F = "AGG LQD HYG IEF SHY TIP EMB MBB BND JNK MUB BWX SLV PPLT PALL DBC DBA DBB USO UNG UUP FXE FXY FXB FXA FXC GDX SIL IWM QQQ EEM EFA VTI VWO VEA DVY IWD IWF RSP GSG BNO URA REMX CPER WEAT CORN SOYB XIU.TO XGD.TO XFN.TO XEG.TO ISF.L IUSA.L EXS1.DE EXW1.DE STW.AX 1306.T 1321.T 2800.HK 2828.HK 0050.TW 069500.KS".split()
S = "MSTR COIN NVDA TSLA JNJ PG KO XOM WMT MCD PEP DUK HD CAT UNH LMT".split()
with ThreadPoolExecutor(3) as ex: d = pd.concat([x for x in ex.map(yh, F) if x is not None]); d["t"] = d.t.dt.normalize(); d = d[d.t < "2025-07-01"]; d.to_parquet(f"{O}/yf.parquet"); print(d.s.nunique(), len(d))
with ThreadPoolExecutor(3) as ex: d = pd.concat([x for x in ex.map(lambda s: yh(s, "60m", int(pd.Timestamp("2024-12-26").value // 10**9)), S) if x is not None]); d = d[d.t < "2025-07-01"]; d.to_parquet(f"{O}/shares60m.parquet"); print(d.s.nunique(), len(d), d.t.min(), d.t.max(), sorted(d.t.dt.strftime("%H:%M").unique()))
L = []
for a in "eth ltc doge bch usdc usdt link uni aave comp crv mkr snx zrx bat".split():
    x = g(f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={a}&metrics=FlowInExNtv,FlowOutExNtv,SplyExNtv&frequency=1d&start_time=2017-06-01&end_time=2025-06-29&page_size=10000")
    if x and x.get("data"): q = pd.DataFrame(x["data"]); q["d"] = pd.to_datetime(q.time.str[:10]); L.append(q[["asset", "d", "FlowInExNtv", "FlowOutExNtv", "SplyExNtv"]]); print(a, len(q), q.d.min(), q.d.max())
    else: print("no flows", a)
pd.concat(L).astype({k: float for k in ("FlowInExNtv", "FlowOutExNtv", "SplyExNtv")}).to_parquet(f"{O}/flows.parquet")
