"""Trades only, the four decision windows of a day. usage: python3 -I fetch_agg.py <outdir> <days.json>"""
import sys, os, json, datetime as dt, importlib.util
sp = importlib.util.spec_from_file_location("fetch", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fetch.py")); F = importlib.util.module_from_spec(sp); sp.loader.exec_module(F); np, pd = F.np, F.pd
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for D in json.load(open(sys.argv[2])):
    if D >= "2025-07-01" or os.path.exists(f"{out}/{D}.t.parquet"): continue
    m = int(dt.datetime.fromisoformat(D + "T00:00+00:00").timestamp() * 1000)
    try: t = F.grab("aggTrades", D, [(m + s * 60000 - 600000, m + s * 60000 + 6000000) for s in (1, 361, 721, 1081)], 5, [0, 1, 2, 5, 6], 7)
    except Exception as e: print(D, "error", repr(e), flush=True); continue
    if t is None: print(D, "missing", flush=True); continue
    s = t[6].astype(str).str.lower().values == "true"; pd.DataFrame(dict(t=t[5].values, p=np.round(t[1].values * 10).astype("i4"), q=t[2].values.astype("f4"), sell=s)).to_parquet(f"{out}/x.tmp"); os.replace(f"{out}/x.tmp", f"{out}/{D}.t.parquet"); print(D, len(t), flush=True)
