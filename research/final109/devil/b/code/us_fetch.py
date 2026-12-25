"""US M1 exactly as published at the time (ALFRED M1SL), end of January, April, July, October, 1965 to January 2020. Fixed before looking."""
import subprocess,os; from concurrent.futures import ThreadPoolExecutor as T; import pandas as pd
O="/tmp/e8/raw/f109_devil_b/us"; os.makedirs(O,exist_ok=True)
def g(v):
    f=f"{O}/{v}.csv"
    if os.path.exists(f): return v,1
    a=pd.Timestamp(v)-pd.DateOffset(years=5); u=f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=M1SL&vintage_date={v}&cosd={a.date()}&coed={v}"; d=subprocess.run(["curl","-s","-m","60","--retry","2",u],capture_output=True).stdout
    if d[:16]==b"observation_date" and len(d)>200: open(f,"wb").write(d); return v,len(d.splitlines())
    return v,d[:80]
V=[f"{y}-{m}-28" for y in range(1980,2021) for m in ("01","04","07","10") if (y,m)<(2020,"02")]
with T(8) as p: R=list(p.map(g,V))
print(R[:3],R[-3:],sum(isinstance(r[1],int) for r in R),[r for r in R if not isinstance(r[1],int)][:3])
