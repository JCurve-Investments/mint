import fetch as f,pandas as pd,re,sys,os,time
RAW=f.RAW;S=list(pd.read_parquet(f.O+"/oi60.parquet",columns=["s"]).s.unique())
used=set(pd.read_parquet(RAW+"/r153_micro/k15.parquet",columns=["s"]).s.unique());print("overlap with S1 coins",len(set(S)&used));S=[s for s in S if s not in used]
M=[str(p) for p in pd.period_range("2020-01","2025-06",freq="M")]
def g(j):
    a=f.raw(f"{f.V}futures/um/monthly/klines/{j[0]}/1h/{j[0]}-1h-{j[1]}.zip")
    if a is None:return None
    a=pd.read_csv(a,header=None,dtype=str);a=a[a[0].str.isdigit()];return pd.DataFrame(dict(s=j[0],t=(a[0].astype("int64")//60000).astype("int32"),h=a[2].astype("float32"),l=a[3].astype("float32"),c=a[4].astype("float32")))
f.run(g,[(s,m) for s in S for m in M],"h1_60")
