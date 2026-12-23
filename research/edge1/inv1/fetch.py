"""EDGE-1 inv1 downloads. usage: fetch.py cot|usdt|fx. Every request ends at 30 Jun 2025. Raw files go to /tmp/e8/raw/e1/inv1 and are never committed."""
import io, json, os, re, sys, time, urllib.parse, urllib.request, zipfile
import datetime as dt
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
R = "/tmp/e8/raw/e1/inv1"; os.makedirs(R, exist_ok=True)
def get(u, t=60, n=4):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=t).read()
        except Exception as e: err = e; time.sleep(2 ** k)
    raise err
# CFTC legacy futures-only report: contract codes of the 21 futures used by clones_v2
CODE = {"GCF": "088691", "SIF": "084691", "HGF": "085692", "CLF": "067651", "HOF": "022651", "NGF": "023651", "ZCF": "002602", "ZSF": "005602", "ZWF": "001602", "KCF": "083731", "SBF": "080732", "CTF": "033661", "LEF": "057642", "ZNF": "043602", "ZBF": "020601", "6EF": "099741", "6JF": "097741", "6BF": "096742", "6AF": "232741", "ESF": "13874A", "NQF": "209742"}
def cot():
    def one(m):
        q = urllib.parse.urlencode({"$where": f"cftc_contract_market_code='{CODE[m]}' and report_date_as_yyyy_mm_dd<'2025-07-01'", "$limit": 5000, "$order": "report_date_as_yyyy_mm_dd"}); a = pd.DataFrame(json.loads(get(f"https://publicreporting.cftc.gov/resource/6dca-aqww.json?{q}"))); k = [c for c in a if re.match(r"report_date|open_interest_all|traders_|conc_|noncomm_pos|comm_pos|nonrept", c)]; a = a[k]; a["m"] = m; return a
    with ThreadPoolExecutor(4) as ex: a = pd.concat(ex.map(one, CODE)); a.to_parquet(f"{R}/cot.parquet"); print(a.groupby("m").report_date_as_yyyy_mm_dd.agg(["min", "max", "size"])); print(a.columns.tolist())
def usdt():
    def one(x):
        s, m = x; u = f"https://data.binance.vision/data/spot/monthly/klines/{s}/1d/{s}-1d-{m}.zip"
        try: z = zipfile.ZipFile(io.BytesIO(get(u, 40, 2)))
        except Exception: return None
        a = pd.read_csv(z.open(z.namelist()[0]), header=None); a = a[pd.to_numeric(a[0], errors="coerce").notna()]; t = pd.to_numeric(a[0]); t = t.where(t < 1e14, t / 1000); return pd.DataFrame(dict(s=s, t=pd.to_datetime(t, unit="ms"), c=pd.to_numeric(a[4]), qv=pd.to_numeric(a[7])))
    jobs = [(s, str(p)) for s in ("USDTTRY", "USDTBRL", "USDTUAH", "USDTZAR", "USDTARS", "USDTRUB", "EURUSDT") for p in pd.period_range("2019-09", "2025-06", freq="M")]
    with ThreadPoolExecutor(8) as ex: a = pd.concat([x for x in ex.map(one, jobs) if x is not None])
    a = a[a.t < "2025-07-01"]; a.to_parquet(f"{R}/usdt.parquet"); print(a.groupby("s").t.agg(["min", "max", "size"]))
def fx():
    for s in "TRY=X BRL=X UAH=X ZAR=X ARS=X RUB=X CAD=X AUDUSD=X NZDUSD=X CLP=X NOK=X EURUSD=X".split():
        try: r = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=946684800&period2=1751241600&interval=1d"))["chart"]["result"][0]
        except Exception as e: print(s, "FAILED", e); continue
        a = pd.DataFrame(dict(c=r["indicators"]["quote"][0]["close"]), pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()).dropna(); a = a[~a.index.duplicated(keep="last")]; a = a[a.index < "2025-07-01"]; a.to_csv(f"{R}/fx_{s[:3] if s != 'EURUSD=X' else 'EUR'}.csv"); print(s, a.index[0].date(), a.index[-1].date(), len(a))
if __name__ == "__main__": [globals()[k]() for k in sys.argv[1:]]
