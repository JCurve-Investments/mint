import sys; sys.path.insert(0,"/home/user/mint/research/round4/v2/code"); from ledger import *; from s3_check import PF_
G=dict(sellfund=1,rcap=1.6,Clo=.20); k=PF_["Full trend + crash orders"]; gk=PF_["GROWTH"]
for f in (.03,"real"):
    M=load("fund",f)
    for n,kw in (("written",k),("R",{**k,**G}),("R S.30",{**k,**G,"S":.30}),("R crash5",{**k,**G,"crash":.05}),("R S.24",{**k,"sellfund":1,"rcap":1.6,"S":.24,"Chi":9.}),("R S.30 crash5",{**k,**G,"S":.30,"crash":.05}),("GROWTH",gk)):
        o=frame(M,run(M,par(**kw))[2]).iloc[1:]["2015-10-01":"2025-06-26"]; b=(o.bills+o.way)/o.E; e=(o.cx1+o.d1.clip(lower=0))/o.E; w=(.24*kw.get("k",1)*(1-e)-o.cx2/o.E).clip(lower=0)
        print(f,n,"low",round(100*b.min(),1),"since 2020",round(100*b["2020":].min(),1),"refill unpaid % hours",round(100*(w>b).mean(),1),round(100*(w>b)["2020":].mean(),1), "growth", round(float(gf(o.E,W20)[0]),2))
