"""Claim 4 on real Bitcoin: error with 91-day blocks, periods, years, the four daily hours, other cuts, the money version; and which part of the refinement needs it"""
from own import *
calendar(RD); p=pd.Series(REAL.p[::24][:-1],RD)
def zz(q):
    v=eng.evol(q); z=np.full(len(q),np.nan); z[30:]=(q[30:]/q[:-30]-1)/(v[30:]*30**.5); y=np.r_[q[1:]/q[:-1]-1,np.nan]/v; return z,np.clip(y,-8,8)
def diff(z,y,cut=1.,lo=0.): a=z>cut; b=(z>lo)&(z<=cut); return 100*(np.nanmean(y[a])-np.nanmean(y[b]))
def test(z,y,on,cut=1.,L=91,n=2000):
    i=np.flatnonzero(on&np.isfinite(z)&np.isfinite(y)); z=z[i];y=y[i]; ix=eng.cb(len(i),n,L,5); Z=z[ix]; Y=y[ix]; a=Z>cut; b=(Z>0)&(Z<=cut); d=100*((Y*a).sum(1)/a.sum(1)-(Y*b).sum(1)/b.sum(1)); return diff(z,y,cut),d.std(),(d<=0).mean()
yr=RD.year.values; E=RD<'2025-06-29'; z,y=zz(p.values)
for l,on in(('Oct 2015-Jun 2025',(RD>='2015-10-01')&E),('2015-2019',(RD>='2015-10-01')&(yr<2020)),('since 2020',(yr>=2020)&E),('2020-22',(yr>=2020)&(yr<=2022)),('2023-25',(yr>=2023)&E)): print(l,'cut 1: %.1f (%.1f) p=%.2f'%test(z,y,on),'| cut .5: %.1f (%.1f) p=%.2f'%test(z,y,on,.5),'| cut 1.5: %.1f (%.1f) p=%.2f'%test(z,y,on,1.5))
print('by year',{int(k):round(diff(z[yr==k],y[yr==k]),1) for k in range(2016,2026)})
o=[]
for h in range(24): a,b=zz(REAL.p[h::24][:len(RD)]); on=((RD>='2015-10-01')&E); o.append((diff(a[on],b[on]),diff(a[on&(yr>=2020)],b[on&(yr>=2020)])))
print('24 hours of the day: mean, min, max since 2015, 2020',np.round(np.mean(o,0),1),np.round(np.min(o,0),1),np.round(np.max(o,0),1))
# does a weak rise still pay? the refinement needs weak rises to pay less per swing; cash is the alternative
for l,on in(('2015',(RD>='2015-10-01')&E),('2020',(yr>=2020)&E)):
    for a,b in((0,.5),(.5,1),(1,9)): q=on&(z>a)&(z<=b); print(l,f'z {a}-{b}','%.1f'%(100*y[q].mean()),'days',q.sum(),end=' ; ')
    print()
C=eng.cut(pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet')); D={}
for c in C:
    if c in('BTC','BTCUSDT'): continue
    s=C[c].dropna(); a,b=zz(s.values); a[:60]=np.nan; D[c]=(pd.Series(a,s.index),pd.Series(b,s.index))
Z=pd.DataFrame({c:q[0] for c,q in D.items()}); Y=pd.DataFrame({c:q[1] for c,q in D.items()}); Zv,Yv=Z.values,Y.values; A=((Zv>1)*np.nan_to_num(Yv)); n=len(Zv); ok=np.isfinite(Zv)&np.isfinite(Yv); a=ok&(Zv>1); b=ok&(Zv>0)&(Zv<=1); ya=np.where(a,Yv,0).sum(1); yb=np.where(b,Yv,0).sum(1); ix=eng.cb(n,2000,91,5); d=100*(ya[ix].sum(1)/a.sum(1)[ix].sum(1)-yb[ix].sum(1)/b.sum(1)[ix].sum(1)); print('ten coins, moving together: %.1f (%.1f) p=%.2f'%(100*(ya.sum()/a.sum()-yb.sum()/b.sum()),d.std(),(d<=0).mean()),{c:round(diff(Z[c].dropna().values,Y[c][Z[c].dropna().index].values),1) for c in Z})
