# P9 step 3: fills looked at trade by trade. The order made from the last finished minute works from second LAT on (before that the order of the minute before stands);
# the coin is sold LAT seconds after the fill to buyers only (trades where the buyer was waiting) until the size is gone
import sys,io,zipfile,time,json,os,numpy as np,pandas as pd,requests
from concurrent.futures import ThreadPoolExecutor
from p9x import *
ses=requests.Session()
def trades(sym,day,a,b):
    u=f"https://data.binance.vision/data/spot/daily/aggTrades/{sym}/{sym}-aggTrades-{day}.zip"
    for k in range(4):
        try:
            r=ses.get(u,timeout=90)
            if r.status_code==404: return None
            if r.status_code==200: break
        except Exception: pass
        time.sleep(1+k)
    else: return None
    z=zipfile.ZipFile(io.BytesIO(r.content)); x=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[1,2,5,6]); x.columns=["p","q","t","s"]; t=x.t.astype(float).to_numpy(); x["t"]=t/1e6 if t[0]>1e14 else t/1e3; x["s"]=x.s.astype(str).str.lower().eq("true"); return x[(x.t>=a)&(x.t<b)]
def one(r):
    day=pd.to_datetime(r.t,unit="s").strftime("%Y-%m-%d"); x=trades(r.b+r.q,day,r.t,r.t+60); u=trades(r.b+"USDT",day,r.t-120,r.t+900)
    if x is None or u is None or not len(x) or not len(u): return None
    bd=lambda F,own:np.floor(min(F*.95,own)/r.tick+1e-6)*r.tick; new,old=bd(r.F1,r.xc1),bd(r.F2,r.xc2); o=dict(pair=r.pair,q=r.q,t=r.t,m=r.m,net_bar=r.net if r.isfill else np.nan,isfill=r.isfill)
    ub=u[u.s]; pt,pp,pq=ub.t.to_numpy(),ub.p.to_numpy(),(ub.p*ub.q).to_numpy()
    def sell(ts,usd):
        i=np.searchsorted(pt,ts); 
        if i>=len(pt): return np.nan,np.nan
        c=np.cumsum(pq[i:]); k=np.searchsorted(c,usd)
        if k>=len(c): return pp[-1],900.
        w=pq[i:i+k+1].copy(); w[-1]-=c[k]-usd; return usd/(w/pp[i:i+k+1]).sum(),pt[i+k]-ts
    for lat in (0,1,2,5):
        for size in (200,):
            y=x[x.s]; b=np.where(y.t<r.t+lat,old,new); k=np.flatnonzero((y.p.to_numpy()<b-.99*r.tick)&(y.p.to_numpy()<b*.9998))
            if not len(k): o[f"net{lat}"]=np.nan; continue
            j=k[0]; tf=y.t.to_numpy()[j]; under=float((y.p*y.q).to_numpy()[k].sum()*r.qc); px,w=sell(tf+max(lat,1),size); o[f"net{lat}"]=100*(px/r.qc/b[j]-1.003); o[f"under{lat}"]=under; o[f"sec{lat}"]=tf-r.t; o[f"wait{lat}"]=w
            px,_=sell(r.t+60,size); o[f"min{lat}"]=100*(px/r.qc/b[j]-1.003)
    return o
def pick(ms):
    X=load(ms); f=fills(X); g=fills(X,old=True); k=["pair","t"]; Y=pd.concat([f.assign(isfill=True),g.assign(isfill=False)]).drop_duplicates(k); return X,Y
if __name__=="__main__":
    X=load([m for m in CONF+NEW]); O={}; ms=[m for m in CONF+NEW if m in set(X.m) and m>="2023"]; P=[]
    for m in ms:
        x=X[X.m==m]; r=fills(x,.03)[["pair","day"]]; Y=pd.concat([fills(x).assign(isfill=True),fills(x,old=True).assign(isfill=False)]).drop_duplicates(["pair","t"]); d0=int(pd.Timestamp(m+"-01").timestamp()//86400)
        for k in range(d0+7,d0+pd.Timestamp(m+"-01").days_in_month):
            top=r[(r.day>=k-7)&(r.day<k)].pair.value_counts().head(50).index; P.append(Y[(Y.day==k)&Y.pair.isin(top)])
    P=pd.concat(P); print("money-rule fills since 2023, either order:",len(P),"as written",int(P.isfill.sum()),flush=True)
    with ThreadPoolExecutor(6) as ex: R=pd.DataFrame([z for z in ex.map(one,P.itertuples()) if z])
    R.to_csv("../out/p9_ticks_money.csv",index=False)
    R["day"]=R.t//86400; O["asked, found"]=[len(P),len(R)]; c=lambda n,z=R:cl(z,n); nd=sum(pd.Timestamp(m+"-01").days_in_month-7 for m in ms)
    O["rule on bars, these fills"]=c("net_bar")
    for l in (0,1,2,5):
        z=R[R[f"net{l}"].notna()]; u=np.minimum(200,.5*z[f"under{l}"]); O[f"{l} s: sold at once to buyers"]=c(f"net{l}"); O[f"{l} s: sold after the minute"]=c(f"min{l}"); O[f"{l} s: % a month on $10,000 waiting (at once; after the minute)"]=[round(float((u*z[f"net{l}"]).sum()/100/1e4*100*30.4/nd),2),round(float((u*z[f"min{l}"]).sum()/100/1e4*100*30.4/nd),2)]
    z=R[R.net0.notna()]; O["share of fills in the first 2 s, 5 s"]=[round(float((z.sec0<2).mean()),2),round(float((z.sec0<5).mean()),2)]; O["median $ under the bid; share under $400"]=[round(float(z.under0.median())),round(float((z.under0<400).mean()),2)]; O["seconds to sell $200, median and 90%"]=[round(float(z.wait0.quantile(k)),1) for k in (.5,.9)]
    O["by month, 2 s, at once"]={m:cl(g,"net2") for m,g in R.groupby("m")}
    json.dump(O,open("../out/p9_ticks.json","w"),indent=1); [print(k,":",v) for k,v in O.items()]
