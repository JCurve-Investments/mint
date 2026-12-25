import json, glob, re, os, sys, collections, time; sys.path.insert(0, "/tmp/work/news"); from fetch_yh import one; from concurrent.futures import ThreadPoolExecutor; import pandas as pd
D = "/tmp/e8/raw/r153_news"; n = collections.Counter(); os.makedirs(f"{D}/pxs", exist_ok=True)
for f in glob.glob(f"{D}/hf/*.json"):
    for r in json.load(open(f)): n[str(r.get("ticker") or r.get("stock") or "").strip().upper()] += 1
T = ["SPY"] + [t for t, _ in n.most_common() if re.fullmatch(r"[A-Z]{1,5}([.-][A-Z])?", t)]; T = [t for t in T if not os.path.exists(f"{D}/pxs/{t}.parquet")]; print("to fetch", len(T), flush=True); t0 = time.time()
def g(t):
    if time.time() - t0 > float(sys.argv[1]): return
    x = one(t.replace(".", "-"), "2008-06-01", "2021-03-01"); (pd.DataFrame(dict(m=[])) if x is None or len(x) < 60 else x.assign(m=t)).to_parquet(f"{D}/pxs/{t}.parquet")
with ThreadPoolExecutor(8) as ex: list(ex.map(g, T))
L = [pd.read_parquet(f) for f in glob.glob(f"{D}/pxs/*.parquet")]; P = pd.concat([x for x in L if len(x)]); P.to_parquet(f"{D}/px.parquet"); print(P.m.nunique(), "with prices of", len(L), P.date.min(), P.date.max())
