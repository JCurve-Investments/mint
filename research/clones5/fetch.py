"""CLONE-5 downloads: markets, news tone and option-implied volatility not used by any earlier study of these ideas. Nothing on or after 2025-07-01 is requested. usage: fetch.py <raw folder> prices|tone"""
import datetime as dt, json, os, sys, time, urllib.parse, urllib.request
RAW, PART = sys.argv[1:3]; O = f"{RAW}/k5"; os.makedirs(O, exist_ok=True); UA = {"User-Agent": "Mozilla/5.0"}
A, B = int(dt.datetime(1998, 1, 1, tzinfo=dt.timezone.utc).timestamp()), int(dt.datetime(2025, 6, 30, 23, tzinfo=dt.timezone.utc).timestamp())
FUNDS = "EWZ EWC EWP EWQ EWL EWD EWS EWM EWY EWT EWW EWI EWN EWO EWK XLE XLU XLV XLP XLY XLI XLB IYR SMH IBB".split()     # dip exam
OTHER = ["CL=F", "SI=F", "HG=F", "NG=F", "ETH-USD", "EURUSD=X", "^OVX", "^GVZ", "^VXN", "^VIX", "^VIX3M", "USO", "SLV", "QQQ", "IWM", "EEM", "ZC=F", "PL=F"]
TONE = {"ETH": "ethereum", "OIL": '"crude oil"', "SILVER": '"silver price"', "COPPER": '"copper price"', "NATGAS": '"natural gas price"', "STOCKS": '"stock market"', "EURO": '"euro dollar"'}
def get(u):
    for k in range(7 if "gdelt" in u else 3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e: err = e; time.sleep(6 * (k + 1) if "gdelt" in u else 2 * 2 ** k)
    raise RuntimeError(f"{u[:90]}: {err}")
if PART == "prices":
    for s in FUNDS + OTHER:
        if os.path.exists(f"{O}/y_{s.strip('^').replace('=', '')}.json"): continue
        try: d = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1={A}&period2={B}&interval=1d&events=div%2Csplit"); r = json.loads(d)["chart"]["result"][0]; assert max(r["timestamp"]) < B + 86400; open(f"{O}/y_{s.strip('^').replace('=', '')}.json", "wb").write(d); print(s, len(r["timestamp"]), flush=True)
        except Exception as e: print("FAILED", s, e, flush=True)
if PART == "tone":
    for n, q in TONE.items():
        f = f"{O}/g_{n}.json"
        if os.path.exists(f): continue
        rows = []
        for a, b in (("20170101000000", "20210401000000"), ("20210401000000", "20250614235959")):
            u = "https://api.gdeltproject.org/api/v2/doc/doc?" + urllib.parse.urlencode(dict(query=q + " sourcelang:english", mode="timelinetone", format="json", STARTDATETIME=a, ENDDATETIME=b)); j = json.loads(get(u)); rows += [[x["date"][:8], x["value"]] for x in j["timeline"][0]["data"]]; time.sleep(6)
        rows = sorted({k: v for k, v in rows if k < "20250701"}.items()); json.dump(dict(query=q, mode="timelinetone", rows=rows), open(f, "w")); print(n, len(rows), rows[0], rows[-1], flush=True)
