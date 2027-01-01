"""Plain measurement: gold's real spread, bp of price (full bid-ask width = cost of a round trip with market orders), Dukascopy minutes."""
from act import *
import contextlib,io
w=world(duk('XAUUSD')); D,sp,f=w['D'],w['sp'],w['f']; T=lambda h,m=0:((h-17)%24)*60+m
def q(a): a=a[~np.isnan(a)]; return f'mean {a.mean():.2f} median {np.median(a):.2f} nine in ten below {np.quantile(a,.9):.2f} n={len(a)}'
Y=D.year.values; B={'2016-18':(Y<=2018),'2019-21':(Y>=2019)&(Y<=2021),'2022-25':Y>=2022}
print('hour NY | '+' | '.join(B)+' | all median minute'); 
for h in list(range(18,24))+list(range(0,17)): print(f'{h:02d} | '+' | '.join(f'{np.nanmean(sp[k][:,T(h):T(h)+60]):.2f}' for k in B.values())+f' | {np.nanmedian(sp[:,T(h):T(h)+60]):.2f}')
print('by year, 08 to 16 NY', {int(y):round(float(np.nanmean(sp[Y==y][:,T(8):T(16)])),2) for y in np.unique(Y)})
cl=np.log(w['close']); R=np.diff(cl,prepend=np.nan); sw=pd.Series(R).rolling(20).std().shift().values; mv=np.log(f[:,T(13)-1])-np.r_[np.nan,cl[:-1]]; big=np.abs(mv)>sw
for h,m in((13,0),(13,30)):
    for n,k in(('large days',big),('other days',~big)): print(f'{h}:{m:02d}',n,q(sp[k,T(h,m)]))
    for n,k in B.items(): print('    large days',n,q(sp[k&big,T(h,m)]))
E=pd.read_csv('../../c2/gold/events.csv',parse_dates=['t']); E=E[(E.k=='fed')&(E.t>='2016')&(E.t<'2025-06-30')]; ix=pd.Series(range(len(D)),D); I=np.array([ix.get(t.normalize(),-1) for t in E.t]); I=I[I>=0]; print('Fed decisions',len(I)); o=T(14)
for m in(-30,-5,-1,0,1,2,3,4,5,6,7,10,15,30,45,90): a=sp[I,o+m]; print(f'Fed minute {m:+d}',q(a),'worst',round(np.nanmax(a),1))
for n,k in B.items(): print('   Fed minute +6',n,q(sp[I[k[I]],o+6]))
ot=np.setdiff1d(np.arange(len(D)),I); print('14:06 other days',q(sp[ot,o+6])); J=pd.read_csv('../../c2/gold/events.csv',parse_dates=['t']); J=J[(J.k!='fed')&(J.t>='2016')]; i=[ix.get(t.normalize(),-1) for t in J.t]; i=np.array([a for a in i if a>=0])
for m in(0,1,5,6): print(f'jobs and CPI 8:30 +{m}',q(sp[i,T(8,30)+m]))
