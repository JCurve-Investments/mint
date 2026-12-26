"""Part 3: gold vehicle."""
from p1 import *
O={}; M=real(.03); c=mint(M); wb,wg=c["wb"],c["wg"]; R=k.ledger(M,wb,wg,"recorded")
g=pd.read_csv(f"{RAW}/b1/GLD.csv",parse_dates=["date"]).set_index("date"); g=g[g.index<END]
for n,v in {"GLDM low .02%":dict(gold_side=.0002,gold_vol_slip=0.,gold_fee=.001),"GLDM central .05%":dict(gold_side=.0005,gold_vol_slip=0.,gold_fee=.001),"GLDM high .15%":dict(gold_side=.0015,gold_vol_slip=0.,gold_fee=.001),"IAU .05%":dict(gold_side=.0005,gold_vol_slip=0.,gold_fee=.0025),"GLD .05%":dict(gold_side=.0005,gold_vol_slip=0.,gold_fee=.004),"futures, .03% + roll .06%, no fee":dict(gold_side=.0003,gold_vol_slip=0.,gold_fee=.0006),"token .10%":dict(gold_side=.0012,gold_vol_slip=0.,gold_fee=0.),"token .40%":dict(gold_side=.0045,gold_vol_slip=0.,gold_fee=0.),"token .80%":dict(gold_side=.0085,gold_vol_slip=0.,gold_fee=0.),"India fund .12%, .80% a year":dict(gold_side=.0012,gold_vol_slip=0.,gold_fee=.008)}.items():
    L=k.ledger(M,wb,wg,v); o=O[n]={w:row(L[s:e],R.total[s:e]) for w,(s,e) in W.items()}; print(f"{n:34s}",*[f"{w} {z['gain']:+.2f}({z['se']:.2f})" for w,z in o.items()])
# order counts and minimum commissions
s,e=W["2020"]; S=(M.days>=s)&(M.days<=e); y=S.sum()/365; 
for rs in (0.,.02):
    import types
    L=k.ledger(M,wb,wg,dict(gold_side=1e-4,gold_vol_slip=0.,reset=rs))[s:e]; t=L.gold_cost/1e-4; n=(t>1e-6).sum()/y; O[f"orders reset {rs}"]=dict(a_year=n,mean=t[t>1e-6].mean(),traded_a_year=t.sum()/y,**{f"min_cost_{A}_{m}":100*n*m/A for A in (10000,50000,250000) for m in (.35,1.)}); print(rs,clean(O[f"orders reset {rs}"]))
# a fund instead of the future: same holdings, GLD's own closes (its .40% fee is inside the price)
p=g.close.reindex(M.days).ffill().bfill().values; M2=real(.03); G0=M.pg.copy(); rg=np.r_[0,p[1:]/p[:-1]-1]; r0=np.r_[0,G0[1:]/G0[:-1]-1]; pw=np.r_[0,wg[:-1]]
f=.5*pw*(rg+.004/365*(1)) ; b=.5*pw*r0; d=pd.Series(f-b,M.days)
for w,(s,e) in W.items(): z=d[s:e]; O[f"GLD against future {w}"]=dict(gain=36500*z.mean(),se=se(z)); print(w,"GLD price (fee added back) minus future, points a year",round(36500*z.mean(),2),round(se(z),2))
# whole account with the decisions on the future and returns from the fund
M2.pg=p; L=k.ledger(M2,wb,wg,dict(gold_side=.0005,gold_vol_slip=0.,gold_fee=-.003)); 
for w,(s,e) in W.items(): O[f"whole on GLD closes, GLDM fee {w}"]=row(L[s:e],R.total[s:e]); print(w,{a:round(b,2) for a,b in O[f"whole on GLD closes, GLDM fee {w}"].items() if a!="years"})
# dollar spread: one cent as a share of the price
for w in ("2016","2020","2025"): print(w,"1 cent on GLD =",round(100*.01/g.close[w].mean(),4),"%")
json.dump(clean(O),open(f"{OUT}/p3.json","w"))
