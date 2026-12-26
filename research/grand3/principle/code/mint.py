import pandas as pd,numpy as np,json
m=pd.read_csv("/home/user/w/r/research/grand2/challenger/out/daily.csv",index_col=0,parse_dates=True); O={}
def d(x): c=(1+x).cumprod(); return [round(100*float(c.iloc[-1]**(365.25/len(x))-1),1),round(100*float((c/c.cummax()-1).min()),1),round(float(x.mean()/x.std()*365.25**.5),2)]
s=pd.read_csv("../out/p6_daily.csv",index_col=0,parse_dates=True); p5=pd.read_csv("../out/p5_account.csv",parse_dates=["T"]); g=(p5.gain/1e5).groupby(p5["T"].dt.normalize()).sum().reindex(m.index).fillna(0)
for b in ("MINT","CORE"):
    x=m[b][:"2025-06-30"]; O[b]=d(x); O[b+" + dollar coins, half effect, 10% ready cash"]=d(x+g*.5); 
    for k in ("hedged","cond"):
        z=s[k].reindex(m.index).fillna(0); mu=z.mean(); O[f"{b} + 10% in cheap closed-end funds, {k}, half effect"]=d(x+.1*(z-.5*mu)); O[f"link of {b} with {k}, monthly"]=round(float((1+x).resample("ME").prod().corr((1+z).resample("ME").prod())),2)
    w=x.rolling(1).sum(); c=(1+x).cumprod(); dd=c/c.cummax()-1; t=dd.idxmin(); O["result of coins in the worst fall of "+b]=round(100*float(g[c[:t].idxmax():t].sum()),2); O["funds hedged then"]=round(100*float(s.hedged.reindex(m.index).fillna(0)[c[:t].idxmax():t].sum()),2)
O["coins link daily"]=round(float(m.MINT.corr(g)),2); json.dump(O,open("../out/mint.json","w"),indent=1); [print(k,v) for k,v in O.items()]
