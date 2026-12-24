from r8_even import *
print("\nSETTLE again. A single book measured over Y years cannot have an error below 1/sqrt(Y) reward for risk; k = number of nearly independent books that bring the new evidence.")
def bk(c,Y,k): d=D[c]; a,q=(d["est"]+.51)/2.75,d["se"]/2.75; sn=(1/(Y*k))**.5; return a,q,sn,st(a,q,sn,S.PRIOR_SR,.163)
for c,Y,k in (("FG-BTCFLOW",5,2),("FG-BTCFLOW",5,1),("LIQUIDATION",5,1),("LIQUIDATION",5,3),("OPT-DIR",6,1),("OPT-DIR",6,2),("VIX-ROLL",5,1),("VO-SELL",1.5,2),("VO-SELL",5,2),("FOLLOW-R4",5,2),("GATES",5,2),("HEADLINE-BALANCE",5,1),("NEWS-AI",5,1),("READER-R2",2,1),("READER-R2",5,1),("READER-R2",5,2),("STALE-NEWS",5,1),("STALE-NEWS",5,2),("MI1-D5",5,1),("MI1-D5",5,2),("Q5-FROG",40,1),("Q3-VALUE",35,1),("Q3-VALUE",35,2)):
    a,q,sn,r=bk(c,Y,k); print(f"  {c:17s} {Y} years x {k}: now {a:+.2f} ({q:.2f}), implied years behind it {1/q**2:.0f}; new error {sn:.2f}: supported {r[0]}, rejected {r[1]}, together {sum(r):.2f}")
print("Books in reward for risk from the entries (teams slow and learn)")
for c,a,q,k in (("ADDRESSES",.14,.22,2),("HASH",-.18,.20,2),("LIQUIDITY-BTC with M1",.23,.18,2),("SHARES-BTC",-.24,.17,2)):
    for l in (1,2,3): sn=(1/(5*l))**.5; r=st(a,q,sn,S.PRIOR_SR,.163); print(f"  {c}: k={l} together {sum(r):.2f} (sup {r[0]})")
print("Changes of MINT's own rule, points; new error from Bitcoin's own next five years and from the coins with their spread kept")
import glob as G
own=lambda c:json.load(open([f for f in G.glob(f"/home/user/mint/research/p226/teams/*/entries/{c}.json")][0]))["real"]
for c,tau in (("SLOW-DRIFT",.365),("Q6-HIGH",.418),("MI1-E-CONF",.043),("RISK-SPLIT",.113),("TM-BTCOTH",.431)):
    r=own(c); yrs=r["days"]/365.25; so=r["se"]*(yrs/5)**.5; K=14 if c=="RISK-SPLIT" else 13.48; sc=float(np.hypot(K*tau,K*.12*(6/5)**.5)); sn=(1/so**2+1/sc**2)**-.5; d=D[c]
    print(f"  {c}: own five years {so:.1f}, coins {sc:.1f}, together {sn:.2f}: {st(d['est'],d['se'],sn,S.PRIOR,.10)}; years for 30%:",next((y for y in (5,10,15,20,30,50,75,100,200) if sum(st(d['est'],d['se'],(1/(so**2*5/y)+1/float(K*K*(tau**2+.0144*6/y)))**-.5,S.PRIOR,.10))>=.3),None))
for c,Y0 in (("C5-DIPS",20),("POKER-TRUE",5.5),("FUNDING-PARK",7)):
    d=D[c]; print("  ",c,{(y,f):round(sum(st(d['est'],d['se'],d['se']*(Y0/y)**.5,S.PRIOR,.10)),2) for y in (1.5,5) for f in (1,)}, "years behind",Y0)
print("FUNDING-PARK: one figure decides (exchange chosen). FG-XFUND, another exchange, 2-3 years:",{k:st(.59,.22,s,S.PRIOR,.10) for k,s in (("no spread",.45),("spread .3 between exchanges",.54),("new error 1/sqrt(2.5y)=1.7 pts",1.74))})
