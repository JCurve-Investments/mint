import zipfile,glob,numpy as np,pandas as pd,re
from shift import true
D="/tmp/e8/raw/f109_news/";x=pd.read_parquet(D+"scored.parquet");x["t"]=true(x.t)
U=r"(?i)\b(?:surges?|soars?|jumps?|rall(?:y|ies)|skyrockets?|gains?|rises?|explodes?|pumps?)\b";Dn=r"(?i)\b(?:plunges?|crash(?:es)?|drops?|sinks?|tumbles?|plummets?|falls?|slides?|slips?)\b"
x["j"]=x.title.str.contains(U).astype(int)-x.title.str.contains(Dn).astype(int)
def hr(c):
    L=[]
    for z in sorted(glob.glob(f"/tmp/e8/raw/coins/{c}/*.zip")):
        q=zipfile.ZipFile(z);a=pd.read_csv(q.open(q.namelist()[0]),header=None);a=a[pd.to_numeric(a[0],errors="coerce").notna()].astype(float);t=np.where(a[0]>1e14,a[0]/1000,a[0]);L.append(pd.Series(a[4].values,pd.to_datetime(t,unit="ms")))
    s=pd.concat(L).sort_index();s=s[s.index<"2025-07-01"];return np.log(s[~s.index.duplicated()]).diff()
C=["ADA","AVAX","BCH","DOGE","DOT","ETH","LINK","LTC","SOL","XRP"];R=pd.DataFrame({c:hr(c) for c in C});R=R[R.index>="2022-01-01"];E=R.sub(R.median(axis=1),axis=0);E=E/E.rolling(336).std().shift(1)
q=x[x.s.isin(C)&(x.j!=0)&(x.t>="2022-02-01")];q=q.assign(sd=(q.j-q.j.mean())/q.j.std());H=q.t.dt.floor("h")
for lo in range(-60,30,6):
    v=0
    for k in range(lo,lo+6): i=E.index.get_indexer(H+pd.Timedelta(hours=k));ci=E.columns.get_indexer(q.s);y=np.where(i>=0,E.values[i,ci],np.nan);v+=np.nanmean(q.sd.values*np.clip(y,-6,6))/6
    print(lo,round(v,3),end=" | ")
O=pd.read_parquet("/tmp/e8/raw/income/perp.parquet",filters=[("s","==","XRPUSDT")]).set_index("date").c;O.index=pd.to_datetime(O.index);s=R.XRP.groupby(R.index.floor("D")).sum();d=np.log(O).diff();print("\nXRP daily vs hourly, shift -1,0,1",[round(s.corr(d.shift(k)),3) for k in(-1,0,1)])
