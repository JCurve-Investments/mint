"""TM-BANDIT and RISK-SPLIT on MINT's own two halves, Bitcoin 2015-2025, own code; carry half kept."""
from common_b import *; import json,glob
B=pd.read_parquet(f"{RAW}/t3/best.parquet").fillna(0); B=B["2015-07-20":]; M=B.best; print("check best = .5 btc + .5 gold + .5 carry:",float((M-.5*(B.btc+B.gold+B.carry)).abs().max()))
g=lambda Z:36500*(Z[:,1].mean()/Z[:,1].std()*Z[:,0].std()-Z[:,0].mean())
def run(w,nm,cost=.001):
    w=w.shift(1).fillna(.5); n=w*B.btc+(1-w)*B.gold+.5*B.carry-2*w.diff().abs().fillna(0)*cost*.4; k=w.mean(); t=k*B.btc+(1-k)*B.gold+.5*B.carry
    for a,o in (("against MINT",M),("against same average weights",t)): Z=np.c_[o.values,n.values]; v=g(Z); rep(f"{nm} {a} (mean Bitcoin weight {k:.2f}), points",v,boot(g,Z,91,1500))
for L in (63,90): z=1/(1+np.exp(-10*(B.btc.rolling(L).sum()-B.gold.rolling(L).sum()))); run(z,f"TM-BANDIT {L} days")
s1,s2=B.btc.rolling(60,min_periods=40).std(),B.gold.rolling(60,min_periods=40).std(); w=(s2/(s1+s2)).clip(.2,.8).where((s1>0)|(s2>0)); p=pd.Series(w.index.to_period("M"),w.index); run(w.where(p!=p.shift(1)).ffill(),"RISK-SPLIT")
r=json.load(open(glob.glob("/home/user/mint/research/p226/teams/*/entries/TM-BANDIT.json")[0])); print({k:r["real"][k] for k in ("eq_pp","se","p")}, {k:v for k,v in r["real"].items() if "twin" in k})
