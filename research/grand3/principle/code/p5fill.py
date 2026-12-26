# trade-by-trade check of Binance fills: dollars sold at or below / strictly below our bid in the 5 minutes from the fill bar
from p5 import *
import subprocess,sys,io
def check(x,out):
    R=[]; T=D+"ag/"; os.makedirs(T,exist_ok=True)
    for p,t,b in zip(x.p,x.t,x.bid):
        d=pd.to_datetime(t,unit="s").strftime("%Y-%m-%d"); f=f"{T}{p}-{d}.zip"
        if not os.path.exists(f): subprocess.run(["curl","-s","--fail","-o",f,f"https://data.binance.vision/data/spot/daily/aggTrades/{p}/{p}-aggTrades-{d}.zip"])
        try:
            z=zipfile.ZipFile(f); a=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[1,2,5]); a=a[pd.to_numeric(a[1],errors="coerce").notna()].astype({1:float,2:float,5:float})
        except Exception as e: R.append((p,t,None,None,None)); continue
        tm=a[5]/(1e6 if a[5].iloc[0]>1e14 else 1e3); k=(tm>=t)&(tm<t+300); a=a[k]; lo=a[a[1]<b-1e-9]; first=a[(tm[k]<t+60)&(a[1]<b-1e-9)]
        R.append((p,t,float((first[1]*first[2]).sum()),float((lo[1]*lo[2]).sum()),float((a[1]*a[2]).sum())))
    R=pd.DataFrame(R,columns=["p","t","usd_below_1m","usd_below_5m","usd_5m"]); R=x.reset_index(drop=True).join(R[["usd_below_1m","usd_below_5m","usd_5m"]]); R.to_csv(out,index=False); return R
if __name__=="__main__":
    x=pd.read_csv("../out/p5_design_fills.csv"); R=check(x,"../out/p5_design_ticks.csv"); print(len(R),"missing",R.usd_5m.isna().sum())
    for u in (100,1000,5000,20000):
        k=R.usd_below_1m>=u; print(u,"share of fills with this much sold strictly below in the first minute",round(k.mean(),2),"5 min",round((R.usd_below_5m>=u).mean(),2),"net",round(R.net[k].mean(),2), summ(R[k]) if k.any() else "")
