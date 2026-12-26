"""Free Deribit chart prices (hours that really traded) of options expiring 08:00 the next morning (32 h), for the strikes nearest the midnight price and about 6% and 10% away. As INTEL-1's fetch_opt.py, but with hourly spot prices. usage: fetch_day.py BTC|ETH from to"""
import glob, io, json, os, sys, time, urllib.error, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
RAW = "/tmp/e8/raw"; A, D0, D1 = sys.argv[1:4]; assert D1 <= "2025-06-28"
U = "https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name=%s&start_timestamp=%d&end_timestamp=%d&resolution=60"
def hourly(A):
    L = []
    for f in sorted(glob.glob(f"{RAW}/spot/*.zip" if A == "BTC" else f"{RAW}/coins/{A}/*.zip")):
        z = zipfile.ZipFile(f); a = pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str, usecols=[0, 4]); L.append(a[a[0].str.isdigit()].astype(float))
    a = pd.concat(L); t = np.where(a[0] > 1e14, a[0] / 1000, a[0]); s = pd.Series(a[4].values, pd.to_datetime(t, unit="ms") + pd.Timedelta(hours=1)); return s[~s.index.duplicated()].sort_index()
def picks(I, S):
    """Listed strikes only (Deribit's own list of expired options): 3 nearest the price as call and put; 2 nearest each of -6%, -10% (puts) and +6%, +10% (calls)."""
    O = set(); near = lambda q, k, m: q.assign(z=(q.K / S - k).abs()).nsmallest(m, "z").name.tolist()
    for cp in "CP":
        q = I[I.cp.str.upper().str[0] == cp]; O |= set(near(q, 1., 3))
        for k in ((1.06, 1.1) if cp == "C" else (.94, .9)): O |= set(near(q, k, 2))
    return sorted(O)
def one(a):
    n, t = a
    for k in range(6):
        try: r = json.loads(urllib.request.urlopen(U % (n, t - 8 * 3600000, t - 1), timeout=30).read())["result"]; return [n, t, [[x, c, v] for x, c, v in zip(r.get("ticks", []), r.get("close", []), r.get("volume", [])) if v > 0]]
        except urllib.error.HTTPError as e:
            if e.code == 400: return [n, t, None]
        except Exception: pass
        time.sleep(1.5 * (k + 1))
    return [n, t, "failed"]
if __name__ == "__main__":
    px = hourly(A); J = []; G = {e: g for e, g in pd.read_parquet(f"{RAW}/volopt/mi1/{A}_inst.parquet").groupby("exp")}
    for d in pd.date_range(D0, D1):
        S = px.get(d, np.nan); t = int(d.timestamp() * 1000); g = G.get(t + 32 * 3600000)
        if S == S and g is not None: J += [(n, t) for n in picks(g[g.created < t], S)]
    with ThreadPoolExecutor(16) as ex: R = list(ex.map(one, J))
    json.dump(R, open(f"{RAW}/volopt/day/opt_{A}_{D0[:4]}.json", "w")); print(A, D0, len(R), "traded", sum(bool(r[2]) and r[2] != "failed" for r in R), "failed", sum(r[2] == "failed" for r in R), "none", sum(r[2] is None for r in R), flush=True)
