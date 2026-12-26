"""CORE against MINT + 200-day at 62%: company risk counted, levels, other start dates."""
from port import *
O={};R2=d['CORE as reviewed in Round II'];X=np.arange(len(d))
def at_fall(x,f): 
    lo,hi=0,2
    for _ in range(40): k=(lo+hi)/2;lo,hi=(k,hi) if fl(sc(x,k))<f else (lo,k)
    return lo
for n,x in {'CORE cautious':C,'CORE Round II levels':R2}.items():
    k=at_fall(M,fl(x));kM=at_fall(d['MINT'],fl(x));ks=(x-t).std()/(M-t).std();O[n]=dict(ret_fall=[round(cg(x),1),round(fl(x),1)],rival_same_fall=[round(k,2),round(cg(sc(M,k)),1)],plain_MINT_same_fall=[round(kM,2),round(cg(sc(d['MINT'],kM)),1)],rival_same_swing=[round(ks,2),round(cg(sc(M,ks)),1),round(fl(sc(M,ks)),1)])
# failure 1% a year of any one company, nothing back. exchange money: rival .5 x size, CORE .10; custodian money: rival gold fund .425 x size at peak
for lab,p in(('1% a year',.01),('3% a year',.03)): O['yearly cost of an exchange failure, '+lab]=dict(rival_62=round(100*p*.5*.62,2),CORE=round(100*p*.10,2))
O['largest loss: exchange fails / worst single company']=dict(rival_62=[31,31],CORE=[10,38],MINT200=[50,50])
f3=d['fund trend, four speeds'];ks=(C-t).std()/(f3-t).std();O['fund-form trend (four speeds, 200-day) at CORE swing']=[round(ks,2),round(cg(sc(f3,ks)),1),round(fl(sc(f3,ks)),1)];k=at_fall(f3,fl(C));O['fund-form trend at CORE fall']=[round(k,2),round(cg(sc(f3,k)),1)]
for a in('2020','2021','2022','2023'): x,y,tt_=C[a:],M[a:],t[a:];q=.62;z=tt_+q*(y-tt_);O['from '+a]=dict(CORE=[round(cg(x),1),round(fl(x),1)],rival=[round(cg(z),1),round(fl(z),1)])
# planning levels: trend at 14 a year at full size; CORE's side incomes already cautious
cut=(np.log1p(M).mean()-np.log(1.14)/365);O['planning: rival 62%, CORE with its trend part cut alike']=[round(cg(sc(M-cut,.62)),1),round(cg(C-.6*cut),1)]
print(json.dumps(O,indent=0));json.dump(O,open('../out/port2.json','w'),indent=1)
