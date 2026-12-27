"""H3, Kraken: the price list of kr2.py, computed once. Share = number of trades in 7 days, thin pair over dollar pair (dollars would need all trades of the dollar pair)."""
import json; from sim import *; from scipy.stats import t as T
R=json.load(open(D+"kr_fills.json")); C=.85; O=dict(events_priced=len(R),possible=int(open("/home/user/w/run/r3/thinpairs/kr2p.log").readline().split()[0])); A=[]
for r in R:
    for k in ("d2","d10","d60"):
        if k in r and r[k]["sale"] and r.get("share") is not None: x=r[k]; A.append(dict(kind=k,pair=r["b"]+r["q"],q=r["q"],t=x["at"],net=100*(x["sale"]/x["bid"]-1)-C,under=x["under"],share=r["share"],m=pd.to_datetime(x["at"],unit="s").strftime("%Y-%m")))
A=pd.DataFrame(A); A["day"]=A.t//86400; A.to_csv("../out/kraken_fills.csv",index=False); z=A[A.kind=="d2"]; h=z[z.share<=.10]; O["H3"]=dict(cl(h),p=float(T.sf(cl(h)["net"]/cl(h)["se"],cl(h)["days"]-1)) if len(h)>2 else None)
O["no sale price found or share unknown"]=sum(1 for r in R if "d2" in r and not(r["d2"]["sale"] and r.get("share") is not None))
for lab,k in (("share up to 3%",z.share<=.03),("3 to 10%",(z.share>.03)&(z.share<=.1)),("10 to 30%",(z.share>.1)&(z.share<=.3)),("over 30%",z.share>.3)): O[lab]=cl(z[k])
O["price 10 s old"]=cl(A[(A.kind=="d10")&(A.share<=.1)]); O["price 60 s old"]=cl(A[(A.kind=="d60")&(A.share<=.1)]); O["by quote"]={q:cl(g) for q,g in h.groupby("q")}; O["cost 1.25 (Australian lowest tier .40/.80 less slip)"]=round(cl(h)["net"]-.4,2)
json.dump(O,open("../out/kraken.json","w"),indent=1,default=float); [print(k,json.dumps(v,default=float)) for k,v in O.items()]
