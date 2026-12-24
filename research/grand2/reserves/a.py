"""Part A runs: accounts, views, remedies, stress."""
from real import *; import json, itertools
P={c:panel(c) for c in ("BTC","ETH")}; O={}; ACC=(10000,50000,250000)
def rt(coin,menu,money,S=None):                                       # round-trip cost of the whole pair as a share of its size, for the money at hand
    s=NOW[coin]; left=.5*money; c=0.; v=0.
    for m in sorted(menu,key=lambda m:-SIZE[coin][m][0]):
        z,_,com,h=SIZE[coin][m]; k=np.floor(left/(z*s)); left-=k*z*s; v+=k*z*s; c+=2*(k*com+k*z*s*h)
    return (c+2*(v*2e-4+1))/v if v else np.inf
def tied(p,c):                                                        # remedy d
    a=(p.b*365/p.dte.where(p.dte>=5)).dropna().rolling(5).median().reindex(p.index,method="ffill"); x=(a-p.rf-.0025)*60/365; st=0; o=[]
    for v in x:
        if np.isfinite(v): st=1 if v>2*c else 0 if v<-c else st
        o.append(st)
    return pd.Series(o,index=p.index)
def one(coin,money,menu,sig="mark",**kw):
    p=P[coin]; c=rt(coin,menu,money); st=signal(p) if sig=="mark" else tied(p,c if np.isfinite(c) else .01); return sim(p,lag(st),money,coin,menu,**kw)
def pair(money,menu,sig="mark",**kw):                                 # Bitcoin and ether, half each; ether joins in Feb 2021
    b=one("BTC",money,menu,sig,**kw) ; h=one("BTC",money/2,menu,sig,**kw); e=one("ETH",money/2,menu,sig,**kw); ix=b.index.union(e.index); h,e=h.reindex(ix).fillna(0),e.reindex(ix).fillna(0); x=pd.Series(np.where(ix>=e.index[e.index>=T("2021-02-05")][0],.5*h+.5*e,b.reindex(ix).fillna(0)),ix); return x
def rep(x): return {a:stat(x,z) for a,z in (("all",None),("2020","2020"),("2022","2022"),("2023","2023"))}|{"years":{int(y):round(100*float(g.sum()),2) for y,g in x.groupby(x.index.year)}}|({"log":{k:round(float(v),3) for k,v in x.attrs.items()}} if x.attrs else {})
S3,S2=("std","mic","nano"),("std","mic"); X={}
for A in ACC:
    M=.4*A
    for view,sc in (("lived",False),("today",True)):
        for n,f in {"plain":lambda **k:one("BTC",M,S2,scale=sc,**k),"a nano":lambda **k:one("BTC",M,S3,scale=sc,**k),"b both coins":lambda **k:pair(M,S2,scale=sc,**k),"d cost-tied":lambda **k:one("BTC",M,S2,"tied",scale=sc,**k),"e 60/40":lambda **k:one("BTC",M,S2,scale=sc,w=.6,**k),"abd":lambda **k:pair(M,S3,"tied",scale=sc,**k),"ab":lambda **k:pair(M,S3,scale=sc,**k),"ae nano 60/40":lambda **k:one("BTC",M,S3,scale=sc,w=.6,**k),"ad":lambda **k:one("BTC",M,S3,"tied",scale=sc,**k)}.items():
            for v,k in {"":{}, " cost x2":dict(k=2.)," margin pays nothing":dict(interest=False)," short fully margined":dict(broker=1/.26*.9)," next month sold on expiry day":dict(fill=True)," f settle":dict(settle=True)," f settle, filled":dict(settle=True,fill=True)," f settle, cost x2":dict(settle=True,k=2.)}.items():
                if v and n not in ("plain","abd","a nano","ae nano 60/40"): continue
                x=f(**k); X[(A,view,n+v)]=x; O[f"{A} {view} {n}{v}"]=rep(x)
q=pd.DataFrame({k:{"all":f"{v['all']['extra']} ({v['all']['se']})","p":v["all"]["p"],"2022":f"{v['2022']['extra']} ({v['2022']['se']})","2023":v["2023"]["extra"],"fall":v["all"]["fall"],"whole acct":round(.4*v["all"]["extra"],2),"cost":v.get("log",{}).get("cost_points_a_year"),"cuts":v.get("log",{}).get("cuts"),"nofit":v.get("log",{}).get("days_no_contract_fits"),"used":v.get("log",{}).get("avg_used")} for k,v in O.items()}).T
print(q.to_string())
json.dump(O,open(OUT+"a.json","w"),indent=1); pd.to_pickle(X,RUN+"a.pkl")
