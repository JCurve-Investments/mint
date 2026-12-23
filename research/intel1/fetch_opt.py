"""INTEL-1: hourly traded prices of Deribit options that expire at 08:00 the next morning, for the strikes nearest the midnight price and about 6% and 10% away. Nothing after 30 June 2025. usage: fetch_opt.py <raw> <BTC|ETH> <from> <to>"""
import json, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
RAW, A, D0, D1 = sys.argv[1:5]; assert D1 <= "2025-06-28"; m = pd.read_parquet(f"{RAW}/v2/m1_{A}.parquet", columns=["t", "c"]); px = pd.Series(m.c.values, m.t.values); U = "https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name=%s&start_timestamp=%d&end_timestamp=%d&resolution=60"
def step(S): return (500 if S < 25000 else 1000) if A == "BTC" else (5 if S < 200 else 10 if S < 400 else 20 if S < 800 else 25 if S < 2500 else 50)
def strikes(S):
    s = step(S); O = set()
    for k in (1., .94, 1.06, .9, 1.1): b = round(S * k / s) * s; O |= {b} | ({b - s, b + s} if k == 1. else {round(S * k / (2 * s)) * 2 * s})
    return sorted(O)
def one(a):
    n, t = a
    for k in range(5):
        try: r = json.loads(urllib.request.urlopen(U % (n, t - 8 * 3600000, t), timeout=30).read())["result"]; return [n, t, [[x, c, v] for x, c, v in zip(r.get("ticks", []), r.get("close", []), r.get("volume", [])) if v > 0]]
        except urllib.error.HTTPError as e:
            if e.code == 400: return [n, t, None]
        except Exception: pass
        time.sleep(1.5 * (k + 1))
    return [n, t, "failed"]
J = []
for d in pd.date_range(D0, D1):
    t = int(d.value // 6e10); S = px.get(t, np.nan)
    if S == S: e = d + pd.Timedelta(days=1); J += [(f"{A}-{e.day}{e.strftime('%b%y').upper()}-{k:g}-{c}", t * 60000) for k in strikes(S) for c in (("C",) if k > S * 1.03 else ("P",) if k < S * .97 else ("C", "P"))]
with ThreadPoolExecutor(20) as ex: R = list(ex.map(one, J))
json.dump(R, open(f"{RAW}/i1/opt_{A}_{D0}.json", "w")); print(A, D0, len(R), "traded", sum(bool(r[2]) and r[2] != "failed" for r in R), "failed", sum(r[2] == "failed" for r in R), flush=True)
