"""Smallest sensible account, week without orders, and money locked up while waiting for repayment."""
from clones import *
M=build(); RM=real_moves(M); X=arch(M,RM); O={}
yrs=N/365; b=M["L"][3]["2020-01-01":]; books=sum(int((np.diff(b[f"w{i}"].values[i::4])!=0).sum()) for i in range(4))/yrs; ga=(M["A"][2].trade["2020":]!=0).sum()/yrs; f5=(M["w5"].reindex(DAYS).diff().abs()>1e-9).sum()/yrs; sw=(M["hold4"].diff().abs()>0).sum()/yrs; rs=(M["hold"].diff().abs()>0).sum()/yrs; cr=sum((M["pc"][k].on.astype(float).diff().abs()>0).sum() for k in M["pc"])/yrs
# orders a year that pay a fixed fee of 1 dollar at a share broker (assumed); resets of size are left until worth it, so twelve a year per holding
n={"1 Best MINT":ga+24,"2 60% + crypto reserve":ga+24+cr,"4 60% + fund reserve":ga+24+2*sw+24,"5 funds only":ga+f5+2*sw+48,"6 60% + T-bills":ga+24,"7 60% funds, no pair, no reserve":ga+f5+36}
O["fixed-fee orders a year"]={k:round(float(v),1) for k,v in n.items()}; O["points a year at $1 an order"]={k:{f"${s//1000}k":round(100*v/s,3) for s in (10000,50000,250000)} for k,v in n.items()}; O["account size where fixed fees fall to .1 point"]={k:round(float(v)/.001,-2) for k,v in n.items()}
O["bitcoin book orders a year"]=round(books,1); O["smallest usual bitcoin order at $10k, account 1 / 60% accounts"]=[10000*.5*.25*.2,10000*.3*.25*.2]
O["account needed for one micro contract in the 40% reserve"]=round(MICRO/.2); O["micro contracts at $250k"]=int(250e3*.2//MICRO)
O["week without orders"]={}
for a,(r,s,L,_) in X.items():
    l=100*L["I3"]; base=100*(1-np.exp(pd.Series(np.log1p(r)).rolling(7).sum().shift(-6))); dead=np.zeros(N,bool)
    if "coins backing" not in a:
        for k,x in (("m","hi"),("rb","hi"),("re","he")):
            q=V(s,"perp_"+k)*np.ones(N); dead|=(q<0)&(V(s,"cash_"+k)*np.ones(N)+q*RM[7][x]<MM*abs(q)*(1+RM[7][x]))
    O["week without orders"][a]=dict(average=round(l.mean(),2),p95=round(float(np.quantile(l,.95)),2),worst=round(l.max(),2),worst_week_with_orders=round(float(base.max()),2),start_days_on_which_a_hedge_is_closed=int(dead.sum()))
pv=lambda back,y:round(100*(1-back/1.14**y),1); O["value lost on money at the exchange if waiting is counted at 14% a year"]={"Mt. Gox 17%, 10.4 years":pv(.17,10.4),"Celsius 60.4%, about 2 years":pv(.604,2),"FTX 119%, 2.3 years":pv(1.19,2.3),"MF Global 100%, 2.4 years":pv(1.,2.4)}
json.dump(O,open(OUT+"small.json","w"),indent=1,default=float); print(json.dumps(O,indent=0))
Q=pd.read_csv(OUT+"exposure.csv"); fees=O["points a year at $1 an order"]; big=O["account size where fixed fees fall to .1 point"]
key=lambda a:a if a in fees else "6 60% + T-bills"
Q["smallest_sensible_account_dollars"]=[round(max(big[key(a)],O["account needed for one micro contract in the 40% reserve"] if "$250k" in a else 0)) for a in Q.account]
for s in ("$10k","$50k","$250k"): Q["fixed_fee_points_"+s[1:]]=[fees[key(a)][s] for a in Q.account]
Q["days_a_year_net_short_margin_needed"]=[round(365*float((V(M["S"][a],"perp_m")+V(M["S"][a],"perp_rb")+V(M["S"][a],"perp_re")+V(M["S"][a],"fut")<-1e-9).mean()),0) if a[0]!="5" else 0 for a in Q.account]
Q.to_csv(OUT+"exposure.csv",index=False)
