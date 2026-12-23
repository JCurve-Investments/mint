"""TECH-1 daily open/high/low/close/volume for many markets. Every request ends at 30 June 2025. usage: fetch.py <raw folder> yahoo|coins"""
import datetime as dt, io, json, os, sys, time, urllib.error, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from universe import U
RAW, PART = sys.argv[1:3]; O = f"{RAW}/tech1"; os.makedirs(O, exist_ok=True); UA = {"User-Agent": "Mozilla/5.0"}; A, B = 473385600, int(dt.datetime(2025, 6, 30, 23, tzinfo=dt.timezone.utc).timestamp())
def get(u, n=5):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            err = e
            if e.code == 404: return None
        except Exception as e: err = e
        time.sleep(2 ** k)
    raise RuntimeError(f"{u[:90]} {err}")
def yahoo():
    def one(a):
        s, kind, role = a
        try:
            r = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1={A}&period2={B}&interval=1d&events=div%2Csplit"))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; adj = r["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["close"]
            ix = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
            d = pd.DataFrame(dict(date=ix, o=q["open"], h=q["high"], l=q["low"], c=q["close"], v=q["volume"], adj=adj)).dropna(subset=["c"]); d = d[(d.date < "2025-07-01") & (d.c > 0)].drop_duplicates("date"); return d.assign(m=s, kind=kind, role=role)
        except Exception as e: print("FAILED", s, str(e)[:80], flush=True); return None
    with ThreadPoolExecutor(10) as ex: L = [x for x in ex.map(one, U) if x is not None]
    d = pd.concat(L); d.to_parquet(f"{O}/yahoo.parquet", index=False); print(len(L), "of", len(U), len(d))
def coins():
    """Every USDT coin ever listed on Binance spot, dead ones included (public archive listing)."""
    import re; base = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"; S = []; mk = ""
    while True:
        x = get(f"{base}?delimiter=/&prefix=data/spot/monthly/klines/&marker={mk}").decode(); p = re.findall(r"<Prefix>data/spot/monthly/klines/([^/<]+)/</Prefix>", x); S += p
        if "<IsTruncated>true" not in x: break
        mk = f"data/spot/monthly/klines/{p[-1]}/"
    S = sorted({s for s in S if s.endswith("USDT") and not re.search(r"(UP|DOWN|BULL|BEAR)USDT$", s) and s not in ("USDCUSDT", "BUSDUSDT", "TUSDUSDT", "PAXUSDT", "USDPUSDT", "FDUSDUSDT", "DAIUSDT", "EURUSDT", "GBPUSDT", "AUDUSDT", "USTCUSDT", "USDSUSDT", "SUSDUSDT", "USDSBUSDT", "AEURUSDT", "EURIUSDT", "XUSDUSDT", "USD1USDT")})
    M = [f"{y}-{m:02d}" for y in range(2017, 2026) for m in range(1, 13) if "2017-08" <= f"{y}-{m:02d}" <= "2025-06"]; print(len(S), "coins", flush=True)
    def one(j):
        try: b = get(f"https://data.binance.vision/data/spot/monthly/klines/{j[0]}/1d/{j[0]}-1d-{j[1]}.zip")
        except Exception as e: print("FAILED", j, flush=True); return None
        if b is None: return None
        z = zipfile.ZipFile(io.BytesIO(b)); a = pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str); a = a[a[0].str.isdigit()]; t = a[0].astype("int64"); t = t.where(t < 10 ** 14, t // 1000)
        return pd.DataFrame(dict(m=j[0], date=pd.to_datetime(t, unit="ms"), o=a[1].astype(float), h=a[2].astype(float), l=a[3].astype(float), c=a[4].astype(float), v=a[7].astype(float)))
    with ThreadPoolExecutor(64) as ex: L = [x for x in ex.map(one, [(s, m) for s in S for m in M]) if x is not None]
    d = pd.concat(L).drop_duplicates(["m", "date"]).sort_values(["m", "date"]); assert d.date.max() < pd.Timestamp("2025-07-01"); d.to_parquet(f"{O}/coins.parquet", index=False); print(len(d), d.m.nunique())
def taker():
    """Share of each coin's daily turnover that was bought at the asking price (buyers in a hurry), for months already held."""
    c = pd.read_parquet(f"{O}/coins.parquet", columns=["m", "date"]); J = sorted(set(zip(c.m, c.date.dt.strftime("%Y-%m"))))
    def one(j):
        try: b = get(f"https://data.binance.vision/data/spot/monthly/klines/{urllib.parse.quote(j[0])}/1d/{urllib.parse.quote(j[0])}-1d-{j[1]}.zip")
        except Exception: return None
        if b is None: return None
        z = zipfile.ZipFile(io.BytesIO(b)); a = pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str); a = a[a[0].str.isdigit()]; t = a[0].astype("int64"); t = t.where(t < 10 ** 14, t // 1000); return pd.DataFrame(dict(m=j[0], date=pd.to_datetime(t, unit="ms"), buy=a[10].astype(float) / a[7].astype(float).clip(lower=1e-9)))
    with ThreadPoolExecutor(64) as ex: L = [x for x in ex.map(one, J) if x is not None]
    d = pd.concat(L); d.to_parquet(f"{O}/taker.parquet", index=False); print(len(J), len(d))
globals()[PART]()
