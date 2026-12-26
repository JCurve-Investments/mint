"""Ethereum version of EIGHT-1's skew download: traded prices of the expiry nearest 25 days (10 to 60): 4 puts nearest .90 x price, 4 calls nearest 1.10 x, call and put at the 2 nearest strikes. To 30 June 2025."""
import json, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
sys.path.insert(0, "/home/user/mint/research/p226/teams/volopt/code"); sys.argv = ["x", "ETH", "2020-01-01", "2020-01-01"]
from fetch_day import hourly
RAW = "/tmp/e8/raw"; S = hourly("ETH"); I = pd.read_parquet(f"{RAW}/volopt/mi1/ETH_inst.parquet"); I["cp"] = I.cp.str.upper().str[0]; J = []
ex = I.groupby("exp"); E = sorted(I.exp.unique())
for d in pd.date_range("2019-06-01", "2025-06-30"):
    t = int(d.timestamp() * 1000); s = S.get(d)
    if not s: continue
    c = [e for e in E if t + 10 * 864e5 < e < t + 60 * 864e5]; c = [(abs(e - t - 25 * 864e5), e) for e in c if (ex.get_group(e).created < t - 864e5).sum() >= 12]
    if not c: continue
    q = ex.get_group(min(c)[1]); q = q[q.created < t - 864e5]; near = lambda k, cp, m, side: q[(q.cp == cp) & side].assign(z=(q.K / s - k).abs()).nsmallest(m, "z").name.tolist()
    J += [(str(d.date()), t, n) for n in set(near(.9, "P", 4, q.K < s) + near(1.1, "C", 4, q.K > s) + near(1., "P", 2, q.K > 0) + near(1., "C", 2, q.K > 0))]
print("requests", len(J), flush=True)
def one(j):
    d, t, n = j
    for k in range(7):
        try: r = json.loads(urllib.request.urlopen(f"https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name={n}&start_timestamp={t - 86400000}&end_timestamp={t - 1}&resolution=60", timeout=60).read())["result"]; return json.dumps([d, n, [(a, c, v) for a, c, v in zip(r["ticks"], r["close"], r["volume"]) if v > 0 and a < t]])
        except urllib.error.HTTPError as e:
            if e.code == 400: return json.dumps([d, n, []])
        except Exception: pass
        time.sleep(1.5 * 2 ** k)
    return json.dumps([d, n, []])
with ThreadPoolExecutor(10) as p: L = list(p.map(one, J))
open(f"{RAW}/volopt/skew_ETH.jsonl", "w").write("\n".join(L)); print("done", len(L))
