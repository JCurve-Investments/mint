import subprocess, os, zipfile, io, pandas as pd, sys
R="/tmp/e8/raw/fund1_pros/jkp"; B="https://jkpfactors-data.s3.amazonaws.com/public/"
C="usa gbr deu fra jpn aus can che swe dnk nor fin esp ita nld bel hkg sgp".split()
q=lambda s:s.replace("[","%5B").replace("]","%5D")
def get(name,out):
    p=f"{R}/{out}.parquet"
    if os.path.exists(p): return
    z="/tmp/work/pros/x.zip"; r=subprocess.run(["curl","-s","-f","--retry","3","-o",z,B+q(name)]); 
    if r.returncode: print("fail",name); return
    f=zipfile.ZipFile(z); L=[]
    for n in f.namelist():
        if not n.endswith(".csv"): continue
        for c in pd.read_csv(f.open(n),chunksize=400000,parse_dates=["date"]): L.append(c[c.date<"2025-07-01"])
    d=pd.concat(L)
    for c in d.select_dtypes("object"): d[c]=d[c].astype("category")
    d.to_parquet(p); print(out,len(d),list(d.columns),d.date.min(),flush=True); os.remove(z)
get("[all_countries]_[all_themes]_[monthly]_[vw_cap].zip","themes_m"); get("[all_countries]_[all_factors]_[monthly]_[vw_cap].zip","factors_m")
get("[all_countries]_[mkt]_[monthly]_[vw_cap].zip","mkt_m"); get("[all_countries]_[mkt]_[daily]_[vw_cap].zip","mkt_d")
for c in C: get(f"[{c}]_[all_themes]_[daily]_[vw_cap].zip",f"td_{c}")
