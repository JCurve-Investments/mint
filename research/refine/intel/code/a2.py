"""A2: money. Bitcoin pair with MINT's real short leg, 2021 to June 2025; a reserve in 12 coins; single pairs."""
from feat import *
z=np.load(D+"scores.npz"); d=pd.DatetimeIndex(z["d"]); S=list(z["S"]); O={}; idx,_,A=panel_h(); i0=np.flatnonzero(idx.hour==0); te=np.flatnonzero((d>="2021-01-01")&(d<"2025-06-29")); yrs=len(te)/365
M=real("actual"); w=pd.Series(mint(M)["wb"],M.t6[:-1]); bill=pd.Series(M.ir*365,M.days).reindex(d).values; fund=pd.Series(M.fund,M.days).reindex(d).values
def sim(short_h,cash_d,h,c,lag=0,cost=.015):
    """short_h share of the account short per hour, cash_d points put behind it at each midnight. Closing when loss since midnight leaves under 1% of the short. returns avg cash, closings, cost of closings"""
    n=0; k=0.; cs=[]
    for a,q in enumerate(te):
        i=i0[q]; p0=c[i,0]; sh=short_h[i:i+25]; hh=h[i+1:i+25,0]; cc=c[i:i+25,0]; cash=cash_d[q-lag]
        pnl=np.r_[0,np.cumsum(-sh[:-1]*np.diff(cc)/p0)]; worst=pnl[:-1]-sh[:-1]*(hh-cc[:-1])/p0; bad=np.flatnonzero((cash/100+worst<.01*sh[:-1])&(sh[:-1]>0))
        if len(bad): j=bad[0]; n+=1; k+=100*sh[j]*(cost)+100*sh[j]*abs(min(0,cc[min(j+1,24)]/hh[j]-1)); cs.append(str(idx[i+j]))
    return n,k,cs
h,c=A["mh"][:,:1],A["c"][:,:1]; W=w.reindex(idx,method="ffill").values; sh=np.maximum(.375-.5*W,0); shd=pd.Series(sh).rolling(24).max().shift(-23).values[i0]*0+sh[i0]
full=np.full(len(d),.375)
P={"C1 by size":np.ones(len(d)),"C2 own swing":z["S1"][:,0],"C3 range forecast":z["S2"][:,0]}
rate=lambda cash,r:float(np.nanmean((12.5-cash[te])*r[te]))   # points a year
n,k,cs=sim(sh,np.full(len(d),12.5),h,c); O["C0 fixed 12.5"]=dict(avg=12.5,closings=n,cost_pts_year=k/yrs,days=cs); print("C0",O["C0 fixed 12.5"])
for base,bn in ((np.maximum(shd,.0),"short now"),(full,"as if fully short")):
    for nm,s in P.items():
        s=s/np.nanmean(s[te]); R=[]
        for m in np.r_[np.arange(.02,.5,.01),.6,.8]:
            cash=np.minimum(100*base*m*np.nan_to_num(s,nan=1.),100*base*1.0); cash=np.maximum(cash,100*base*.02); n,k,cs=sim(sh,cash,h,c); n2,k2,_=sim(sh,cash,h,c,cost=.03); mv=np.abs(np.diff(cash[te])).sum()/yrs*.0002
            R.append(dict(m=m,avg=float(np.nanmean(cash[te])),closings=n,bill=rate(cash,bill),fund=rate(cash,fund),cost=k/yrs,cost_double=k2/yrs,move=mv,net_bill=rate(cash,bill)-k/yrs-mv,net_fund=rate(cash,fund)-k/yrs-mv,last=cs[-1:] ))
        R=pd.DataFrame(R); z0=R[R.closings==0].iloc[0] if (R.closings==0).any() else None; b=R.loc[R.net_bill.idxmax()]; b2=R.loc[R.net_fund.idxmax()]; O[f"{nm}/{bn}"]=dict(no_closing=None if z0 is None else z0.to_dict(),best_bill=b.to_dict(),best_fund=b2.to_dict(),frontier=R[["avg","closings","net_bill","net_fund"]].round(3).values.tolist()); print(nm,bn,"| no closing:",None if z0 is None else z0.drop("last").round(3).to_dict(),"| best:",b.drop("last").round(3).to_dict())
print("bill mean",np.nanmean(bill[te]),"funding",np.nanmean(fund[te]))
# plain windows: full short all the time, each coin and a basket of 12 in one margin account, average cash at 0, 1 a year closings
def front(y,s,per_year=(0,.5,1,2)):
    ok=np.isfinite(y)&np.isfinite(s); r=np.sort((y/s)[ok])[::-1]; n=ok.sum()/365; return {f"{q} a year":100*float(r[min(int(np.floor(q*n)),len(r)-1)]*s[ok].mean()) for q in per_year}
H,Cc=A["mh"],A["c"]
for nm,cols in (("BTC",[0]),("ETH",[1]),("BTC+ETH",[0,1]),("12 coins",[S.index(s) for s in "BTC ETH BNB XRP ADA LTC LINK DOGE BCH TRX ETC DOT".split()])):
    y=np.full(len(d),np.nan)
    for q in te: i=i0[q]; r=(H[i+1:i+25][:,cols]/Cc[i,cols]-1); y[q]=max(np.nanmax(r.mean(1)),0)
    bs={k:(np.ones(len(d)) if k=="S0" else np.nanmean(z[k][:,cols],1)) for k in ("S0","S1","S2")}; O["frontier "+nm]={k:front(y,s) for k,s in bs.items()}; print(nm,clean(O["frontier "+nm]))
save("a2",O)
