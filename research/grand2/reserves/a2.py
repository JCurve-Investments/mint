"""Part A: account size sweep, breaking-point commission, clock, night gaps, margin breaches inside the day."""
from real import *; import real, json
p=panel("BTC"); h=lag(signal(p)); O={}
O["sweep, points on the reserve (all / since 2022)"]={}
for A in (10000,15000,20000,30000,40000,50000,60000,75000,100000,150000,250000,500000,1000000,4000000):
    r1=sim(p,h,.4*A,"BTC",("std","mic"),scale=True,settle=True); r2=sim(p,h,.4*A,"BTC",("std","mic","nano"),scale=True,settle=True); r3=sim(p,h,.4*A,"BTC",("std","mic","nano"),scale=True,settle=True,fill=True); f=lambda r:[stat(r)[k] for k in("extra","se")]+[stat(r,"2022")[k] for k in("extra","se")]+[round(r.attrs["avg_used"],2)]
    O["sweep, points on the reserve (all / since 2022)"][A]=dict(cme_only=f(r1),with_nano=f(r2),with_nano_gap_filled=f(r3)); print(A,O["sweep, points on the reserve (all / since 2022)"][A])
O["nano commission"]={}
for c in (.1,.2,.4,.6,1.,1.5):
    real.COM[("BTC","nano")]=c; r=sim(p,h,20000,"BTC",("std","mic","nano"),scale=True,settle=True); r2=sim(p,h,4000,"BTC",("std","mic","nano"),scale=True,settle=True); O["nano commission"][c]={"50k":[stat(r)["extra"],stat(r,"2022")["extra"]],"10k":[stat(r2)["extra"],stat(r2,"2022")["extra"]]}; print(c,O["nano commission"][c])
real.COM.clear(); O["clock"]={}
for hh in (15,16,17):
    z=panel("BTC",hh); r=sim(z,lag(signal(z)),100000,"BTC",("std","mic"),scale=True,settle=True,etf=False); O["clock"][hh]=[stat(r)["extra"],stat(r)["se"],stat(r,"2022")["extra"],stat(r,"2022")["se"]]
print(O["clock"])
# actual fund close against the coin price since 2024
r=sim(p,h,100000,"BTC",("std","mic"),scale=True,settle=True,etf=True)["2024-01-11":]; r0=sim(p,h,100000,"BTC",("std","mic"),scale=True,settle=True,etf=False)["2024-01-11":]; O["fund closes against coin price since 2024"]=dict(fund=stat(r),coin=stat(r0),daily_sd_of_difference_pct=round(100*float((r-r0).std()),3)); print(O["fund closes against coin price since 2024"])
# margin inside the day: hourly highs
raw=pd.read_csv("/tmp/e8/raw/grand_reg/cb_BTC-USD.csv"); hi=pd.Series(raw.h.values,pd.to_datetime(raw.t+3600,unit="s",utc=True)).sort_index(); ts=pd.DatetimeIndex(p.index+pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC")
mx=np.array([hi[(hi.index>ts[i])&(hi.index<=ts[i+1])].max()/p.S.values[i] for i in range(len(ts)-1)]+[1.]); mt=maint(p.index)
for w in (.5,.6):
    r=sim(p,h,100000,"BTC",("std","mic"),scale=True,w=w,ideal=True); u=np.asarray(r.use); on=u>0; ca=((1-u)-u*(mx-1))/(u*mx+1e-12); O[f"margin breaches {int(w*100)}/{int(100-w*100)}"]=x=dict(days_held=int(on.sum()),cuts=r.attrs["cuts"],inside_day_below_broker=int((on&(ca<mt*1.375)).sum()),inside_day_below_exchange=int((on&(ca<mt)).sum()),lowest_cash_share_of_short=round(float(ca[on].min()),2),when=str(p.index[np.where(on,ca,9).argmin()].date()),dates_of_breach=[str(d.date()) for d in p.index[on&(ca<mt*1.375)]][:12],cut_dates=None); print(w,x)
    for a,b in (("2021-01-25","2021-03-15"),("2024-02-20","2024-03-15"),("2024-11-01","2024-12-20")): z=(p.index>=a)&(p.index<=b)&on; x[f"{a} to {b}"]=dict(rise_pct=round(100*float(p.S[z].max()/p.S[z].iloc[0]-1),1) if z.any() else None,lowest_cash_share=round(float(ca[z].min()),2) if z.any() else None,extra=round(100*float(r[(p.index>=a)&(p.index<=b)].sum()),2)); print(a,x[f"{a} to {b}"])
O["night gap, cash as share of the short afterwards"]={f"{int(w*100)}/{int(100-w*100)} {s}":{f"+{int(100*g)}%":round(((1-u)-u*g)/(u*(1+g)),2) for g in (.15,.2,.25,.4)} for w in (.5,.6) for s,u in (("fresh",w),("just above the cut line",1/(1+1.1*1.375*.26)))}; O["needed"]={"exchange now":.26,"broker now":round(.26*1.375,2),"exchange 2021":.35,"broker 2021":.48}
print(O["night gap, cash as share of the short afterwards"]); json.dump(O,open(OUT+"a_detail.json","w"),indent=1,default=str)
