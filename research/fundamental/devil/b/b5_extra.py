"""Devil B: does volatility weighting help on the real streams; what a sequential test saves; Holm over all fourteen registered tests; plain ownership beside MINT (exploratory)."""
import json, os, glob, sys, numpy as np, pandas as pd
from scipy import stats as st
sys.path.insert(0,"/home/user/mint/research/p226"); import bench as b
HERE=os.path.dirname(os.path.abspath(__file__)); R="/tmp/e8/raw"; O={}; M=b.mint().best; E={}
for f in glob.glob("/home/user/mint/research/p226/teams/*/entries/*.json"): j=json.load(open(f)); E[j["code"]]=j
L=91; rows=[]
for f in sorted(glob.glob(f"{R}/p226/*.parquet")):
    c=os.path.basename(f)[:-8]; r=E[c].get("real") or {}
    if not r.get("window"): continue
    s=pd.read_parquet(f).r[r["window"][0]:r["window"][1]].dropna(); d=(s-M.reindex(s.index)).dropna()
    if len(d)<1000 or d.std()<1e-7 or (d.abs()>1e-6).mean()<.55: continue           # books that are active on most days, i.e. streams
    v=((d**2).ewm(halflife=20,min_periods=20).mean().shift(2)**.5).clip(lower=.1*d.std()); k=v.notna(); d,v=d[k]-d[k].mean(),v[k]; n=len(d)//L*L; d,v=d.values[:n],v.values[:n]; w=(1/v)/np.mean(1/v); se=lambda x:x.reshape(-1,L).mean(1).std(ddof=1)/(n/L)**.5
    p=d; q=d*w; u=dict(constant=np.ones(n),follows=v/v.mean()); rows.append(dict(code=c)|{k_:(np.mean(m_*w)/se(q))/(np.mean(m_)/se(p)) for k_,m_ in u.items()})
T=pd.DataFrame(rows).set_index("code"); O["real_streams_t_ratio_weighted_over_plain"]=dict(n=len(T))|{k:[round(float(x),2) for x in T[k].quantile([.25,.5,.75])] for k in T}; print(O)
r=O["real_streams_t_ratio_weighted_over_plain"]; O["power_of_+1_if_t_scales_so"]={k:round(float(st.norm.sf(1.645-(1.645+st.norm.ppf(.35))*r[k][1])),2) for k in("constant","follows")}; print("35% becomes",O["power_of_+1_if_t_scales_so"])
A,B=np.log(.8/.05),np.log(.2/.95); fx=(st.norm.isf(.05)+st.norm.isf(.2))**2; O["sequential_test_average_length_against_fixed"]=dict(if_real=round(2*(.8*A+.2*B)/fx,2),if_useless=round(-2*(.05*A+.95*B)/fx,2)); print(O["sequential_test_average_length_against_fixed"])
P={"method C1":.040,"pros C1":.049,"pros C2":1,"pros C3":1,"pros C4":.008,"info C1":.321,"info C2":.433,"info C3":.982,"arch C1":.73,"arch C2":.84,"arch C3":.91,"taxcost C1":.87,"taxcost C2":.0002,"verify C1":.084}
def holm(P): z=sorted(P.items(),key=lambda x:x[1]); m=0; o={}; [o.__setitem__(k,round(m:=max(m,min(1,p*(len(z)-i))),4)) for i,(k,p) in enumerate(z)]; return o
O["holm_14"]=holm(P); O["holm_13_without_mechanical"]=holm({k:v for k,v in P.items() if k!="taxcost C2"}); print(O["holm_14"],O["holm_13_without_mechanical"])
# collective reading of the 13 other p values
q=np.array([v for k,v in P.items() if k!="taxcost C2"]); O["share_below_.10"]=[int((q<.1).sum()),len(q)]
json.dump(O,open(f"/tmp/work/devil_b/part_extra.json","w"),indent=1)
