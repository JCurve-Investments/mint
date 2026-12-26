from p9a import *; from p9m import money
from scipy.stats import t as T
C="2020-09 2020-12 2021-07 2022-06 2023-01 2023-10 2024-08 2025-02".split(); X=load(C); X=X[X.kind.eq("real")|X.d.eq(.03)]; r=X[(X.kind=="real")&(X.d==.05)]; O={}
O["MAIN"]=cl(r); O["p one-sided"]=float(T.sf(O["MAIN"]["net"]/O["MAIN"]["se"],O["MAIN"]["days"]-1)); O["cost .6"]=cl(r.assign(net=r.net-.3)); O["USDC and TUSD quotes"]=cl(r[r.q.isin(["USDC","TUSD"])]); O["other quotes"]=cl(r[~r.q.isin(["USDC","TUSD"])])
for d in (.02,.03): O[f"depth {d}"]=cl(X[(X.kind=="real")&(X.d==d)])
O["old fair price"]=cl(X[X.kind=="old"]); O["by month"]={m:cl(g) for m,g in r.groupby("m")}; O["by quote"]={q:cl(g) for q,g in r.groupby("q")}
O["coin's move in the minute"]={n:cl(r[k]) for n,k in (("over -.5",r.move>-.5),("-.5 to -2",(r.move<=-.5)&(r.move>-2)),("under -2",r.move<=-2))}
dd=r.assign(day=r.t//86400).groupby("day").apply(lambda g:(g.net*np.minimum(.5*g.usd,200)/100).sum()); O["best day, worst day, best 5 days' share of dollars (all pairs)"]=[round(float(dd.max())),round(float(dd.min())),round(float(dd.nlargest(5).sum()/dd.sum()),2)]
# error by whole minute-crowded episodes is inside the day error; month error too
mm=r.groupby("m").net.mean(); O["mean of months, se"]=[round(float(mm.mean()),2),round(float(mm.std()/8**.5),2)]
M=[money(m,N) for N in (25,50,100) for m in C]; O["money"]=M
for N in (25,50,100): z=[a["pct_of_waiting_month"] for a in M if a["N"]==N]; O[f"money N={N}: mean % of waiting money a month, se, min"]=[round(float(np.mean(z)),2),round(float(np.std(z,ddof=1)/8**.5),2),round(float(min(z)),2)]
json.dump(O,open("../out/p9_confirm.json","w"),indent=1,default=float)
for k,v in O.items():
    if isinstance(v,dict) and "n" not in v:
        for a,b in v.items(): print("   ",a,b)
    elif k=="money": [print("   ",dict(a,pct_of_waiting_month=float(a["pct_of_waiting_month"]),worst_day=float(a["worst_day"]))) for a in v]
    else: print(k,v)
