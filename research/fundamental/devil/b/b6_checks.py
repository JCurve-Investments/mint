"""Devil B: last checks. How noisy is 'better by owning shares' (start-date and window test), and the C1 pile p value by which ideas carry it."""
import json, os, sys, numpy as np, pandas as pd
from scipy import stats as st
sys.path.insert(0,"/home/user/mint/research/p226"); import bench as b
HERE=os.path.dirname(os.path.abspath(__file__)); R="/tmp/e8/raw"; O={}
s=pd.read_parquet(f"{R}/fund1_pros/y/SPY.parquet").adj; assert s.index.max()<b.END; rf=pd.read_csv(f"{R}/t3/dtb3.csv"); rf=pd.Series(pd.to_numeric(rf.iloc[:,1],errors="coerce").values,pd.to_datetime(rf.iloc[:,0])).ffill()/100
x=s.pct_change()-rf.reindex(s.index,method="ffill").shift(1)*s.index.to_series().diff().dt.days/365; x=x.dropna().reindex(pd.date_range("1993-02-01","2025-06-30")).fillna(0)
def costed(sh,cm=1.):
    a,m=b.add_stream(x,sh); B=b.mint().best; v=x.rolling(180,min_periods=60).std().shift(2).reindex(B.index); vb=B.rolling(365,min_periods=60).std().shift(2); w=(sh*vb/v).clip(upper=2).dropna(); w5=w.where(np.arange(len(w))%30==0).ffill(); return (B[w.index]+w5*x.reindex(w.index)-w5.diff().abs().fillna(0)*.0005*cm-w5*.0009/365*cm)  # monthly reset, .09% a year fund fee
for sh in (.1,.2,.3):
    M=b.mint().best; r={}
    for nm,cm in (("base",1.),("doubled",2.)): a=costed(sh,cm); g=b.gain(M[a.index],a); r[nm]={k:round(g[k],2) for k in("gain","se","p","lo","hi")}
    a=costed(sh); m=M[a.index]; k=m.std()/a.std(); r["by_year"]={int(y):round(100*float(z.sum()),1) for y,z in (a*k-m).groupby(a.index.year)}; r["first_half"],r["second_half"]=[round(b.gain(m[i],a[i])["gain"],2) for i in(slice(None,"2020-06"),slice("2020-07",None))]; g,se=r["base"]["gain"],r["base"]["se"]; q=.75**2/(.75**2+se**2); r["chance_after_shrinkage"]=round(float(st.norm.cdf(g*q/(.75*(1-q)**.5))),2); O[f"shares at {sh}"]=r; print(sh,r)
a=1.7; O["expected_at_lasting_sharpe"]={f"shares {s_}, MINT {m_}":round(14*((m_**2+s_**2)**.5-m_),2) for s_ in(.3,.5) for m_ in(1.,1.7)}; print(O["expected_at_lasting_sharpe"])
json.dump(O,open(f"/tmp/work/devil_b/part_shares.json","w"),indent=1)
