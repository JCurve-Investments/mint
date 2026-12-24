"""DIR-H3 on 60 coins never used."""
from cm import *;import slow
oi=pd.read_parquet(f"{NEW}/oi60.parquet");oi["d"]=pd.to_datetime(oi.d);oi=oi[oi.oi>0].drop_duplicates(["s","d"]);W=np.log(oi.pivot(index="d",columns="s",values="oi").asfreq("D").ffill(limit=3));F=pd.read_parquet(f"{RAW}/income/funding.parquet");F["d"]=pd.to_datetime(F.t,unit="s").dt.normalize();F=F.groupby(["d","s"]).f.mean().unstack().reindex(W.index);Pp=pd.read_parquet(f"{RAW}/income/perp.parquet").drop_duplicates(["s","date"]).pivot(index="date",columns="s",values="c").reindex(W.index);zz=lambda s:((s-s.rolling(730,min_periods=250).mean())/s.rolling(730,min_periods=250).std()).clip(-3,3);P={}
for s in W.columns.intersection(F.columns).intersection(Pp.columns):
    if W[s].notna().sum()<400:continue
    a,c=zz(F[s].rolling(7,min_periods=6).mean()),zz(W[s]-W[s].shift(28));P[s]=(-(a+c)/2,np.log(Pp[s]).diff().shift(-1).clip(-.5,.5))
o=slow.verdict(P,1,1,code="x_dirh3_new");print("coins",len(P),"PRIMARY honest",{k:r4(v) for k,v in o["honest_link"].items()});print("usual link",r4({k:o["link"][k] for k in("link","se","right_sign","markets")}),"need",o["needed"],"rho",o["rho"]);print("book net",r4(o["book_net"]),"gross",r4(o["book_gross"]),"MINT",{k:o["book"][k] for k in("eq_pp","se","hi","x2cost_pp","window")})
print("next 5",{k:r4(v) for k,v in honest(P,h=5).items()})
# ranking, weekly tranches
Z=pd.DataFrame({k:v[0] for k,v in P.items()});R=pd.DataFrame({k:np.exp(v[1].shift(1))-1 for k,v in P.items()});n=Z.notna().sum(axis=1);rk=Z.rank(axis=1,pct=True);w=((rk>2/3).astype(float)-(rk<=1/3).astype(float));w=w.div(w.abs().sum(axis=1),axis=0).where(n>=9,0.).fillna(0);H=w.rolling(7).mean().shift(1).fillna(0);g=(H*R.fillna(0)).sum(axis=1);t=H.diff().abs().sum(axis=1);k=n.shift(1)>=9
for c in(0,1,2):print("rank book cost x",c,r4(res.sr((g-c*.0015*t)[k])))
o=J(g[k],(g-.0015*t)[k],(g-.003*t)[k],"x_dirh3rank");print("rank in MINT",{q:o[q] for q in("eq_pp","se","hi","x2cost_pp")})
