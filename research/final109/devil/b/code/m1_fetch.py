"""First-release M1 (OECD series on ALFRED) at monthly vintages. Every request ends before July 2025."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor as T
import pandas as pd
O="/tmp/e8/raw/f109_devil_b/vint"; os.makedirs(O,exist_ok=True)
def g(a):
    s,v=a; f=f"{O}/{s}_{v}.csv"
    if os.path.exists(f): return s,v,1
    u=f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={s}&vintage_date={v}&cosd=1955-01-01&coed={v}"; d=subprocess.run(["curl","-s","-m","60","--retry","2",u],capture_output=True).stdout
    if d[:16]==b"observation_date" and s.encode() in d[:80]: open(f,"wb").write(d); return s,v,len(d.splitlines())
    return s,v,d[:60]
S=[f"MANMM101{c}M189S" for c in "GB JP KR AU CA DK NZ NO ZA SE CH".split()]
V=[str(d.date()) for d in pd.date_range("2012-01-15","2025-06-15",freq="6MS")+pd.Timedelta(days=14)]
with T(6) as p: R=list(p.map(g,[(s,v) for s in S for v in V]+[("M1SL",v) for v in ("1980-01-15","1990-01-15","2000-01-15")]))
D=pd.DataFrame(R,columns=["s","v","n"]); print(D.pivot(index="v",columns="s",values="n").to_string()[:4000])
