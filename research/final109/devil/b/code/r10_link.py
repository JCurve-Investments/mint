"""Slow team's borderline ideas on the same scale as the other teams: reward beyond what the link with MINT explains, link bootstrapped from the saved daily accounts."""
import sys,json; sys.argv=["x"]
from r9_settle import *
from common_b import boot; import pandas as pd
M=pd.read_parquet("/tmp/e8/raw/t3/best.parquet").best.dropna()
Pm={}
for c in "GOLD-G7 GOLD-MACRO TM-GOLDFAC MARKETS1-COMPANY ADDRESSES HASH SHARES-BTC LIQUIDITY-BTC GBTC-MOOD FG-DISP REV2-FEAT GOLD-REV GOLD-COT BRK2-STABLE GOLD-DIPS MONTH-TURN BTC-STOCKS".split():
    x=pd.read_parquet(f"/tmp/e8/raw/{'f109' if c in ('LIQUIDITY-BTC','BTC-STOCKS') else 'r153'}/{c}.parquet").r; z=pd.concat([x,M],axis=1).dropna(); d=(z.iloc[:,0]-z.iloc[:,1]); k=(d!=0).cummax(); Z=np.c_[d[k],z.iloc[:,1][k]]; l=np.corrcoef(Z.T)[0,1]; f=lambda q:np.corrcoef(q.T)[0,1]; Pm[c]=(l,boot(f,Z,91,600).std())
SRS={"GOLD-G7":(.10,.12),"GOLD-MACRO":(.05,.11),"TM-GOLDFAC":(.05,.12),"MARKETS1-COMPANY":(-.05,.07),"ADDRESSES":(.14,.22),"HASH":(-.18,.20),"SHARES-BTC":(-.24,.17),"LIQUIDITY-BTC":(.23,.18),"GBTC-MOOD":(-.12,.18),"FG-DISP":(-.13,.13),"REV2-FEAT":(-.10,.06),"GOLD-REV":(-.16,.13),"GOLD-COT":(-.13,.19),"BRK2-STABLE":(None,None),"GOLD-DIPS":(.23,.12),"MONTH-TURN":(.28,.17),"BTC-STOCKS":(.10,.19)}
print("\nSLOW TEAM ON THE COMMON SCALE")
for c,(l,e) in Pm.items():
    s,q=SRS[c]
    if s is None: print(c,"link",round(l,2),round(e,2)); continue
    a,w=s-1.88*l,float(np.hypot(q,1.88*e)); up=a+1.645*w; ch=S.shrink(a,w,S.PRIOR_SR)[2]; print(f"{c:17s} {D[c]['status']:10s} link {l:+.2f} ({e:.2f}); reward {s:+.2f} ({q:.2f}); beyond MINT {a:+.2f} ({w:.2f}), upper {up:+.2f} (limit .163), without link {s+1.645*q:+.2f}; chance {ch:.2f} -> {'rejected' if ch<=.05 or up<=.163 else 'open'}; five years x1/x2/x3 {[round(sum(st(a,w,(1/(5*k))**.5,S.PRIOR_SR,.163)),2) for k in (1,2,3)]}")
