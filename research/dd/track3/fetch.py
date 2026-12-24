"""Public data for TRACK-3, every request ends 30 June 2025. usage: fetch.py yahoo|cm|hl|kc"""
import sys, json, time, os, urllib.request, urllib.error, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
O = "/tmp/t3"; END = pd.Timestamp("2025-07-01"); E = int(END.timestamp() * 1000) - 1; RAW = "/tmp/e8/raw"
def get(u, body=None):
    for i in range(7):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, data=body and json.dumps(body).encode(), headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}), timeout=40).read())
        except urllib.error.HTTPError as e:
            if e.code in (400, 404, 422, 500): return None
            time.sleep(2 * 1.7 ** i)
        except Exception: time.sleep(2 * 1.7 ** i)
    raise RuntimeError(u[:90])
IDX = "^GSPC ^IXIC ^NYA ^RUT ^GSPTSE ^FTSE ^GDAXI ^FCHI ^AEX ^SSMI ^N225 ^HSI ^STI ^AORD ^KS11 ^TWII ^BSESN ^JKSE ^BVSP ^MXX".split(); FUNDS = "SHRIX SRRIX CBYYX MERFX ARBFX MNA FLOT JAAA SPY BIL".split()
def yahoo(t):
    last = pd.Timestamp("2005-01-01") if t in IDX else END; r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{t.replace('^', '%5E')}?period1=-2208988800&period2={int(last.timestamp())}&interval=1d")["chart"]["result"][0]
    q = r["indicators"]; s = pd.DataFrame(dict(c=q["quote"][0]["close"], adj=q["adjclose"][0]["adjclose"]), pd.to_datetime(np.array(r["timestamp"]) + r["meta"].get("gmtoffset", 0), unit="s").normalize()).dropna(); s = s[~s.index.duplicated() & (s.index < last)]; s.to_parquet(f"{O}/y/{t}.parquet"); return t, len(s), str(s.index[0])[:10], str(s.index[-1])[:10]
def coins():
    f = pd.read_parquet(f"{RAW}/income/funding.parquet", columns=["s"]).s.unique(); return sorted(c[:-4] for c in f if c.endswith("USDT"))
def hl(gap=.1):
    """Prices first; funding only for coins that ever pass $500,000 a day (30-day median), from ten days before that date: the rule cannot trade a coin earlier, so nothing it needs is missing. One file per coin, so it can be resumed."""
    U = "https://api.hyperliquid.xyz/info"; m = get(U, dict(type="meta"))["universe"]; names = {x["name"].upper(): x["name"] for x in m}; J = [(c, names.get(c) or names.get(c.replace("1000", "K"))) for c in coins()]; J = [j for j in J if j[1]]; print("listed", len(m), "matched", len(J), flush=True); d = f"{O}/hl/parts"; os.makedirs(d, exist_ok=True); W = []
    for c, n in J:
        f = f"{d}/{c}.px.parquet"
        if not os.path.exists(f): k = get(U, dict(type="candleSnapshot", req=dict(coin=n, interval="1d", startTime=1672531200000, endTime=E))) or []; time.sleep(1.8); pd.DataFrame([(c, x["t"] // 1000, float(x["c"]), float(x["v"]) * float(x["c"])) for x in k], columns=["s", "t", "c", "usd"]).to_parquet(f)
        p = pd.read_parquet(f); ok = np.flatnonzero(p.usd.rolling(30, min_periods=20).median().values >= 5e5)
        if len(ok): W.append((c, n, (int(p.t[ok[0]]) - 10 * 86400) * 1000))
    print("tradable", len(W), "calls about", sum((E - t) // 1800000000 + 1 for _, _, t in W), flush=True)
    for c, n, t in W:
        f = f"{d}/{c}.fund.parquet"
        if os.path.exists(f): continue
        F = []
        while t < E:
            r = get(U, dict(type="fundingHistory", coin=n, startTime=t, endTime=E)); time.sleep(gap)
            if not r: break
            F += [(c, x["time"] // 1000, float(x["fundingRate"])) for x in r]; t = r[-1]["time"] + 1
            if len(r) < 400: break
        pd.DataFrame(F, columns=["s", "t", "f"]).to_parquet(f); print(c, len(F), flush=True)
    for a in ("fund", "px"): pd.concat([pd.read_parquet(f"{d}/{x}") for x in sorted(os.listdir(d)) if x.endswith(f".{a}.parquet")]).to_parquet(f"{O}/hl/{a}.parquet")
    print("done", flush=True)
def kc():
    """Prices first, funding only from ten days before a coin first passes $500,000 a day (30-day median), as for Hyperliquid. One file per coin, so it can be resumed."""
    d = f"{O}/kc/parts"; os.makedirs(d, exist_ok=True); B = "https://api-futures.kucoin.com/api/v1/"; ms = lambda t: int(t.timestamp() * 1000)
    def one(c):
        f = f"{d}/{c}"
        if os.path.exists(f + ".fund.parquet"): return
        n = ("XBT" if c == "BTC" else c) + "USDTM"; p, q = [], []
        for a in pd.date_range("2020-01-01", "2025-06-30", freq="180D"):
            r = get(f"{B}kline/query?symbol={n}&granularity=1440&from={ms(a)}&to={ms(min(a + pd.Timedelta(days=180), END))-1}"); time.sleep(.1)
            if r is None or r.get("code") != "200000": break
            p += [(c, x[0] // 1000, float(x[4]), float(x[6]) if len(x) > 6 else np.nan) for x in r["data"] or []]
        P = pd.DataFrame(p, columns=["s", "t", "c", "usd"]).drop_duplicates(["s", "t"]).sort_values("t").reset_index(drop=True); ok = np.flatnonzero(P.usd.rolling(30, min_periods=20).median().values >= 5e5)
        if len(ok):
            t = pd.Timestamp(int(P.t[ok[0]]), unit="s").normalize() - pd.Timedelta(days=10)
            while t < END:
                z = min(t + pd.Timedelta(days=30), END); r = get(f"{B}contract/funding-rates?symbol={n}&from={ms(t)}&to={ms(z)-1}"); time.sleep(.1); q += [(c, x["timepoint"] // 1000, float(x["fundingRate"])) for x in (r or {}).get("data") or []]; t = z
        P.to_parquet(f + ".px.parquet"); pd.DataFrame(q, columns=["s", "t", "f"]).drop_duplicates(["s", "t"]).to_parquet(f + ".fund.parquet"); print(c, len(P), len(q), flush=True)
    with ThreadPoolExecutor(8) as ex: list(ex.map(one, coins()))
    for a in ("fund", "px"): z = [pd.read_parquet(f"{d}/{x}") for x in sorted(os.listdir(d)) if x.endswith(f".{a}.parquet")]; pd.concat([x for x in z if len(x)]).to_parquet(f"{O}/kc/{a}.parquet")
    print("done", flush=True)
def cm():
    A = "ltc xrp doge dash xmr eth etc bch xlm zec nmc ppc dgb vtc btg neo ada bnb xem dcr lsk waves eos trx".split(); D = {}
    for a in A:
        r = get(f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={a}&metrics=PriceUSD&frequency=1d&end_time=2018-12-31&page_size=10000")
        x = [(q["time"][:10], float(q["PriceUSD"])) for q in (r or {}).get("data", []) if q.get("PriceUSD")]; print(a, len(x), x[0][0] if x else "")
        if x: D[a] = pd.Series(dict(x))
    d = pd.DataFrame(D); d.index = pd.to_datetime(d.index); d.sort_index().to_parquet(f"{O}/y/coins_old.parquet")
if __name__ == "__main__":
    k = sys.argv[1]
    if k == "yahoo":
        for t in IDX + FUNDS:
            try: print(*yahoo(t))
            except Exception as e: print(t, "none", repr(e)[:80])
    else: globals()[k]()
