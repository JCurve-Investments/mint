# what the capped rule is worth to an account; ticks for Binance confirm fills; plain-loop recount
from p5c import *
from p5fill import check
x=pd.read_csv("../out/p5_confirm_fills_cap.csv"); bn=x[x.p.isin(B+C1+["BETHETH"])]; R=check(bn,"../out/p5_confirm_ticks.csv"); O={}
O["Binance confirm fills with ticks"]=int(R.usd_5m.notna().sum())
for u in (100,1000,5000): O[f"share with ${u} sold strictly below in 1 min"]=round(float((R.usd_below_1m>=u).mean()),2); O[f"net where ${u}"]=summ(R[R.usd_below_1m>=u])
# plain loop recount on three pairs
def loop(p,d=.01,cap=True):
    v=binance(p); t=v[:,0]; c=v[:,4]; n=0; tot=0.; i=0; s=pd.Series(c,pd.to_datetime(t,unit="s")).rolling("24h",min_periods=720).median().to_numpy(); held=None
    for j in range(1,len(v)):
        if held is None:
            V=min(s[j-1],1.) if cap else s[j-1]
            if V==V and t[j]-t[j-1]<=3600:
                b=min(V*(1-d),c[j-1])
                if v[j,3]<b*(1-.0002): held=(b,V*(1-d*.2),t[j]); n+=1
        else:
            b,g,t0=held
            if t[j]>=t0+7*86400 : tot+=c[j]/b-1.002; held=None
            elif v[j,2]>g*1.0002: tot+=g/b-1.002; held=None
    return n,round(100*tot,2)
for p in ("USDPUSDT","FDUSDUSDT","PAXUSDT"): y=tab([p],.01,cap=True); O["recount "+p]=dict(engine=(len(y),round(float(y.net.sum()),2)),loop=loop(p))
# account: pool = 10% of the account in USDT on Binance, split over the dollar coins listed that day; dollars taken at most half of what was sold strictly below in 5 minutes
life={p:(binance(p)[0,0],binance(p)[-1,0]) for p in DES}
def account(acct,d,pool=.10,a="2020-01-01",b="2025-06-30",maxslots=5):
    y=tab(DES,d,cap=True); y=y[(y["T"]>=a)&(y["T"]<=b)]; Z=check(y,f"../out/tmp.csv"); g=0; L=[]
    for _,r in Z.iterrows():
        k=min(max(1,sum(u<=r.t<=v for u,v in life.values())),maxslots); usd=min(acct*pool/k,.5*(r.usd_below_5m or 0)); g+=usd*r.net/100; L.append((r["T"],usd,usd*r.net/100))
    yrs=(pd.Timestamp(b)-pd.Timestamp(a)).days/365.25; return dict(fills=len(Z),usd_a_year=round(g/yrs),points_a_year=round(100*g/yrs/acct,3)),L
for ac in (10000,100000,1000000):
    for d in (.01,.02,.03):
        O[f"account {ac} depth {d} 2020 on"]=account(ac,d)[0]; O[f"account {ac} depth {d} 2022 on"]=account(ac,d,a="2022-01-01")[0]
r,L=account(100000,.01); pd.DataFrame(L,columns=["T","usd","gain"]).to_csv("../out/p5_account.csv",index=False)
yrs=sum((min(v,1751328000)-max(u,1577836800))/31557600 for u,v in life.values() if v>1577836800); O["coin-years since 2020, none broken"]=round(yrs,1); O["95% upper bound of breaking, a coin a year"]=round(3/yrs,3)
os.path.exists("../out/tmp.csv") and os.remove("../out/tmp.csv")
json.dump(O,open("../out/p5_money.json","w"),indent=1,default=float); [print(k,v) for k,v in O.items()]
