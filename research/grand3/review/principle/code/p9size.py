# money a month on $10,000 waiting since 2023 (nine months not used for design), by how much of the dollars really sold under the bid we get
import pandas as pd,numpy as np,json
R=pd.read_csv("../out/p9_ticks_money.csv"); nd=sum(pd.Timestamp(m+"-01").days_in_month-7 for m in R.m.unique()); O={"days":nd}
def mo(z,net,un,share,cap): 
    k=z[net].notna(); u=np.minimum(cap,share*z[un][k]); return u*z[net][k]/100, z[k]
for lat in (0,1,2):
    for share in (1,.5,.2,.1):
        for ex in ("net","min"):
            g,z=mo(R,f"{ex}{lat}",f"under{lat}",share,200); mm=g.groupby(z.m).sum()/1e4*100*30.4/pd.Series({m:pd.Timestamp(m+"-01").days_in_month-7 for m in R.m.unique()}); O[f"{lat} s late, {int(share*100)}% of what was sold under us, {'sold at once' if ex=='net' else 'sold after the minute'}"]=[round(float(mm.mean()),2),round(float(mm.std()/3),2)]
g=R[R.net0.notna()]; O["% a fill by dollars sold under the bid: to $200, to $1,000, to $10,000, more"]=[[len(k),round(float(k.min0.mean()),2)] for k in (g[g.under0<200],g[(g.under0>=200)&(g.under0<1000)],g[(g.under0>=1000)&(g.under0<10000)],g[g.under0>=10000])]
for cap,acct in ((20,"$10,000"),(200,"$100,000")): 
    d,_=mo(R,"min1","under1",.5,cap); O[f"account of {acct}, 10% waiting, ${cap} a pair, 1 s late, half: points a year on the account"]=round(float(d.sum()/nd*365.25/(cap*500)*100),2)
json.dump(O,open("../out/p9_size.json","w"),indent=1); [print(k,":",v) for k,v in O.items()]
