"""SHADOW CLONE V2 downloads: markets and data these ideas have not used. Every request ends at 30 June 2025. usage: fetch.py <raw folder> prices|iv|minutes|cot|tone"""
import datetime as dt, io, json, os, sys, time, urllib.error, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
RAW, PART = sys.argv[1:3]; O = f"{RAW}/v2"; os.makedirs(O, exist_ok=True); UA = {"User-Agent": "Mozilla/5.0"}; A, B = 883612800, int(dt.datetime(2025, 6, 30, 23, tzinfo=dt.timezone.utc).timestamp())
FUNDS = "RSP MDY IJR DIA XRT XHB KRE KBE OIH ITB IYT IGV SOXX VNQ EZA TUR THD EIDO EPI EPU ECH EIS EPHE VGK VPL IEV ILF AAXJ GXC FXI PBW IYZ".split()
SHARES = "GE C AIG F BAC XRX INTC CSCO IBM T VZ PFE MRK BMY JNJ PG KO PEP WMT TGT HD LOW MCD NKE DIS CMCSA BA CAT DE MMM HON LMT RTX XOM CVX COP SLB HAL OXY DOW DD NEM FCX AA X JPM WFC GS MS AXP USB MET ALL CVS UNH LLY ABT MDT AMGN GILD MSFT AAPL ORCL TXN QCOM MU AMAT HPQ EBAY AMZN SBUX GM M KSS GPS".split()
AID = "TLT IEF HYG LQD VIX VIX3M SPY".split()
def get(u, n=4, wait=2):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            err = e
            if e.code == 404: return None
        except Exception as e: err = e
        time.sleep(wait * 2 ** k)
    raise RuntimeError(f"{u[:100]}: {err}")
def prices():
    def one(s):
        f = f"{O}/y_{s}.json"
        if os.path.exists(f): return s, "kept"
        try: d = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{'%5E' if s.startswith('VIX') else ''}{s}?period1={A}&period2={B}&interval=1d&events=div%2Csplit"); r = json.loads(d)["chart"]["result"][0]; assert max(r["timestamp"]) < B; open(f, "wb").write(d); return s, len(r["timestamp"])
        except Exception as e: return s, f"FAILED {e}"
    with ThreadPoolExecutor(8) as ex: print(dict(ex.map(one, FUNDS + SHARES + AID)))
def iv():
    for s in "EVZCLS VXSLVCLS VXGDXCLS VXXLECLS VXEEMCLS VXEWZCLS VXFXICLS RVXCLS VXDCLS".split():
        try: d = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2005-01-01&coed=2025-06-30").decode(); assert d.strip().split("\n")[-1][:10] < "2025-07-01"; open(f"{O}/iv_{s}.csv", "w").write(d); print(s, d.count("\n"), d.strip().split("\n")[-1], flush=True)
        except Exception as e: print("FAILED", s, e, flush=True)
def minutes():
    M = [f"{y}-{m:02d}" for y in range(2019, 2026) for m in range(1, 13) if "2019-11" <= f"{y}-{m:02d}" <= "2025-06"]
    for s in (sys.argv[3:] or ("BTC", "ETH", "XRP", "SOL", "BNB", "DOGE")):
        def one(m):
            b = get(f"https://data.binance.vision/data/spot/monthly/klines/{s}USDT/1m/{s}USDT-1m-{m}.zip")
            if b is None: return None
            z = zipfile.ZipFile(io.BytesIO(b)); a = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 7, 10], dtype=str); a = a[a[0].str.isdigit()]; t = a[0].astype("int64"); t = t.where(t < 10 ** 14, t // 1000); return pd.DataFrame(dict(t=(t // 60000).astype("int32"), o=a[1].astype("float64"), h=a[2].astype("float64"), l=a[3].astype("float64"), c=a[4].astype("float64"), qv=a[7].astype("float32"), buy=a[10].astype("float32")))
        with ThreadPoolExecutor(12) as ex: d = pd.concat([x for x in ex.map(one, M) if x is not None]).drop_duplicates("t").sort_values("t")
        d.to_parquet(f"{O}/m1_{s}.parquet", index=False); print(s, len(d), flush=True)
COT = {"001602": "ZWF", "002602": "ZCF", "005602": "ZSF", "033661": "CTF", "080732": "SBF", "083731": "KCF", "057642": "LEF", "067651": "CLF", "023651": "NGF", "022651": "HOF", "084691": "SIF", "085692": "HGF", "088691": "GCF", "099741": "6EF", "097741": "6JF", "096742": "6BF", "232741": "6AF", "043602": "ZNF", "020601": "ZBF", "13874A": "ESF", "209742": "NQF"}
def cot():
    L = []
    for c, n in COT.items():
        q = urllib.parse.urlencode({"$select": "report_date_as_yyyy_mm_dd,open_interest_all,noncomm_positions_long_all,noncomm_positions_short_all,comm_positions_long_all,comm_positions_short_all", "$where": f"cftc_contract_market_code='{c}' and report_date_as_yyyy_mm_dd < '2025-06-28T00:00:00'", "$limit": "5000", "$order": "report_date_as_yyyy_mm_dd"}); r = json.loads(get(f"https://publicreporting.cftc.gov/resource/6dca-aqww.json?{q}")); d = pd.DataFrame(r); d["m"] = n; L.append(d); print(n, len(d), end=" ", flush=True)
    pd.concat(L).to_parquet(f"{O}/cot.parquet"); print("done")
def tone():
    Q = {"OIL": '"crude oil"', "SILVER": '"silver price"', "COPPER": '"copper price"', "NATGAS": '"natural gas price"', "STOCKS": '"stock market"', "EURO": '"euro dollar"'}; K = f"{RAW}/k5"
    for n, q in Q.items():
        f = f"{K}/g_{n}.json"
        if os.path.exists(f): continue
        rows = []
        try:
            for a, b in (("20170101000000", "20210401000000"), ("20210401000000", "20250614235959")): j = json.loads(get("https://api.gdeltproject.org/api/v2/doc/doc?" + urllib.parse.urlencode(dict(query=q + " sourcelang:english", mode="timelinetone", format="json", STARTDATETIME=a, ENDDATETIME=b)), 5, 20)); rows += [[x["date"][:8], x["value"]] for x in j["timeline"][0]["data"]]; time.sleep(15)
            json.dump(dict(query=q, mode="timelinetone", rows=sorted({k: v for k, v in rows if k < "20250701"}.items())), open(f, "w")); print(n, len(rows), flush=True)
        except Exception as e: print("FAILED", n, str(e)[-120:], flush=True)
globals()[PART]()
