import pandas as pd,numpy as np,json
from scipy.stats import t as T,norm
from p9a import load
m=pd.read_csv("/home/user/w/r/research/grand2/challenger/out/daily.csv",index_col=0,parse_dates=True); O={}
C="2020-09 2020-12 2021-07 2022-06 2023-01 2023-10 2024-08 2025-02".split(); d=[]
for mo in C+"2021-03 2022-02 2023-04 2024-03".split():
    X=load([mo]); X=X[X.kind=="real"]; X["day"]=X.t//86400; X["pair"]=X.b+X.q; k=X[X.d==.03]; f=X[X.d==.05]; d0=X.day.min()
    for D in range(d0+7,X.day.max()+1):
        c=k[(k.day>=D-7)&(k.day<D)].pair.value_counts().head(50).index; g=f[(f.day==D)&f.pair.isin(c)]; d.append((pd.Timestamp(D*86400,unit="s"),float((np.minimum(200,.5*g.usd)*g.net/100).sum())/10000))
s=pd.Series(dict(d)).sort_index(); s.to_csv("../out/p9_money_daily.csv"); O["P9 on its waiting money: link with MINT, CORE, daily, all 12 months"]=[round(float(s.corr(m[b].reindex(s.index))),2) for b in ("MINT","CORE")]
O["worst day % of waiting"]=round(100*float(s.min()),2); mo=s.groupby(s.index.to_period("M")).mean()*30.4*100; O["% a month"]=mo.round(2).astype(float).rename(str).to_dict(); z=mo["2023":]; O["since 2023 % a month, se"]=[round(float(z.mean()),2),round(float(z.std()/len(z)**.5),2)]; O["points a year on the account with 10% waiting, since 2023; half"]=[round(float(z.mean()*12*.1),2),round(float(z.mean()*6*.1),2)]
J=lambda f:json.load(open("../out/"+f)); p={}
p["P1"]=T.sf(J("p1_confirm.json")["MAIN net"]["t"],17); p["P2"]=T.sf(J("p2_confirm.json")["TLT"]["t"],137); a=J("p3_confirm.json")["main_net"]; p["P3"]=norm.sf(a["pct"]/a["se"]); a=J("p4_confirm.json")["main net"]; p["P4"]=norm.sf(a["pct"]/a["se"])
for n,f in (("P5","p5_confirm.json"),("P8","p5_confirm_cap.json")): a=J(f)["MAIN all"]; p[n]=T.sf(a["net"]/a["se"],a["episodes"]-1)
p["P6"]=T.sf(J("p6.json")["MAIN net .1%"]["t"],51); a=J("p7_confirm.json")["MAIN net"]; p["P7"]=T.sf(a["pct"]/a["se"],a["days"]-1); p["P9"]=J("p9_confirm.json")["p one-sided"]
q=0; H={}
for i,(k,v) in enumerate(sorted(p.items(),key=lambda x:x[1])): q=max(q,min(1,v*(len(p)-i))); H[k]=[float(f"{v:.2g}"),float(f"{q:.2g}"),float(f"{min(1,v*(38+len(p)-i)):.2g}")]
O["p, Holm over 9, Holm over 9 + 38 of Round II (as if all 38 were larger)"]=H; json.dump(O,open("../out/last.json","w"),indent=1); [print(k,v) for k,v in O.items()]
