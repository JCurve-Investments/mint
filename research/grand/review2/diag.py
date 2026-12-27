import sys; sys.path[:0]=["/home/user/w/r/research/grand/review2","/home/user/w/dd/research/dd"]
from engine import *; import dd
M=dd.real(.03); mt=dd.mint(M); a=dd.account(M,mt,parts=True)
W=btc_hold(); g=gold_hold(); X=mint(W,g,parts=True)
wb=pd.Series(W.mean(0)-mt["wb"], btc().index); print("btc holding diff rows>.01:",(wb.abs()>.01)[ "2020":].sum()); print(wb["2020":][wb["2020":].abs()>.01].to_string()[:1500])
wg=(g-pd.Series(mt["wg"],M.days))["2020":]; x=wg[wg.abs()>.005]; print("gold holding diff days",len(x)); z=pd.DataFrame(dict(mine=g,theirs=mt["wg"]),M.days)["2020":]; z["d"]=(z.mine-z.theirs).round(3); c=z[(z.d.diff().abs()>.01)]; print(c.head(60).to_string())
Y=X["2020":]; t=a["2020":]
print("sum pts: ", {k:round(100*float(v),2) for k,v in dict(my_b=Y.b_gain.sum(),th_b=t.btc.sum(),my_bc=Y.b_cost.sum(),th_bc=t.btc_cost.sum(),my_pair=Y.b_pair.sum(),th_f=t.funding.sum(),my_g=Y.g_gain.sum(),th_g=t.gold.sum(),my_gc=Y.g_cost.sum(),th_gc=t.gold_cost.sum(),my_bill=Y.g_bill.sum(),th_bill=t.gold_cash.sum(),my_reset=(Y.b_drift+Y.g_drift+Y.split).sum(),th_reset=t.resets.sum()).items()})
pd.Series(M.pg,M.days).to_frame("pg").join(gld().rename("gld")).loc["2021-11-29":"2021-12-08"].pipe(print)
