from cm import *
T=pd.read_parquet("out/t1.parquet");T["pf"]=T.groupby("c").fund.shift(1);k=(T.prem-T.pf>.06);q=lambda x:r4(tstat(x,T.m))
x=np.where(k,T.net,0.);print("choose dearer, per month incl idle",q(pd.Series(x,T.index)),"share",k.mean());s=T.m>="2022";print("since22",r4(tstat(x[s],T.m[s])),"when chosen",r4(tstat(T.net[k],T.m[k])))
# MINT points: half account x 75% notional
z=tstat(x,T.m);print("points",12*.375*z["value"],12*.375*z["se"])
