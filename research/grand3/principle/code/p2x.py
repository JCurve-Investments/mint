# exploratory, after the confirm part was opened: why the after leg went away
from p2 import *
r=exc("TLT")[:"2025-06-30"]; M=midmonth(); O={}
f=lambda x:[round(float(x.mean()*100),2),round(float(x.std()*100/len(x)**.5),2),len(x)]
for a,b in (("2005","2008-12"),("2009","2013-12"),("2014","2020-04"),("2020-05","2025-06")):
    L=legs(r,[d for d in M if pd.Timestamp(a)<=d<=pd.Period(b).end_time]); O[a+".."+b]=dict(before=f(L.before),after=f(L.after),after2=f(legs(r,[d for d in M if pd.Timestamp(a)<=d<=pd.Period(b).end_time],2).after))
D20=[d for d in auctions(20)if d>=pd.Timestamp("2020-05")]; L=legs(r,D20); O["20-year auctions"]=dict(before=f(L.before),after=f(L.after),before4=f(legs(r,D20,4).before))
for t,e in ((5,"IEI"),(7,"IEF"),(2,"SHY")):
    for a,b in(("2009","2013"),("2014","2025")):
        L=legs(exc(e)[:"2025-06-30"],[d for d in auctions(t) if a<=str(d)[:4]<=b]); O[f"{t}y {a}-{b}"]=dict(before=f(L.before),after=f(L.after))
# without high-inflation years: link of the event result with the size of the concession
L=legs(r,[d for d in M if d>=pd.Timestamp("2005")]); O["link before-after, 2005-13, 2014-25"]=[round(float(L[:"2013"].corr().iloc[0,1]),2),round(float(L["2014":].corr().iloc[0,1]),2)]
B=L["2014":]; O["before leg short only, net .04+.3% borrow, a year"]=[round(float((-B.before-.0004-.0001).mean()*1200),2),round(float(B.before.std()/len(B)**.5*1200),2)]
json.dump(O,open("../out/p2x.json","w"),indent=1); print("\n".join(f"{k}: {v}" for k,v in O.items()))
