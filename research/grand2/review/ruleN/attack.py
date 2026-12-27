"""Attacks on rule N. Reads fills_all.parquet, hours_all.parquet, tape_all.npz made by engine.py all"""
from engine import *
f=pd.read_parquet(RUN+'fills_all.parquet');f['our']=100-f.bid;f['late']=f.t0-f.h;f['s']=np.minimum(100,f.vh/2);f['sm']=np.minimum(100,f.v1/2);f['sf']=np.minimum(100,f.vh)
M=f[fresh(f.t)&f.v.isna()];k=f[f.v.notna()].copy();W=k[fresh(k.t)].copy();Y=k[k.t>='2024-07-01'].copy();H1=k[k.t>='2025-01-01'].copy()
u=lambda z,s='s':(z[s]*z.pnl).sum()/100
print('## no outcome: all 6 lost costs $',round((M.s*(M.bid+M.fee)).sum()/100))
print('## block of maker-fee months etc.');line(W[W.t>='2025-04-01'],'fresh Apr-Jun',W.s);line(W[W.t<'2025-04-01'],'fresh Jan-Mar',W.s)
print('## seconds after the hour');
for a,b in((0,10),(10,60),(60,300),(300,3600)): line(W[(W.late>=a)&(W.late<b)],f'fresh {a}-{b}s',W.s);
line(Y[Y.late>=60],'year, fills from 60s',Y.s);line(W[W.late>=60],'fresh, fills from 60s',W.s)
print('## early close: hours from fill to recorded close');hc=(k.close-k.t).dt.total_seconds()/3600
for a,b in((0,.25),(.25,1),(1,3),(3,12),(12,48),(48,1e9)): line(Y[(hc.loc[Y.index]>=a)&(hc.loc[Y.index]<b)],f'year close in {a}-{b}h',Y.s)
print('after recorded close:',(hc<0).sum())
print('## hours from fill to 18:00 of the named day');hd=(k.nday-k.t).dt.total_seconds()/3600+18
for a,b in((0,2),(2,6),(6,10),(10,18),(18,42),(42,1e9)): line(Y[(hd.loc[Y.index]>=a)&(hd.loc[Y.index]<b)],f'year {a}-{b}h before end',Y.s); line(W[(hd.loc[W.index]>=a)&(hd.loc[W.index]<b)],f'   fresh',W.s)
print('## part fill, dollars and errors by size; year = Jul24-Jun25, tape-covered days');
for lab,z in(('fresh',W),('H1 2025 all',H1),('year',Y)):
    line(z,lab+' first minute half',z.sm);line(z,lab+' full hour half',z.s);line(z,lab+' full hour, all volume',z.sf)
    for cap in(20,300,1000): line(z,f'{lab} full hour half cap {cap}',np.minimum(cap,z.vh/2))
print('## cancellation')
for lab,z in(('fresh',W),('H1 2025 all',H1),('year',Y)):
  for ss in('sm','s'):
    ex=(z.our-z.pre)>20;tot=u(z,ss);print(lab,ss,'total',round(tot),'exposed >20 from last print:',round(100*ex.mean()),'% of fills,',round(u(z[ex],ss)),'$; >=35:',round(100*((z.our-z.pre)>=35).mean()),'%')
    for nm,r in(('1 min','r1'),('15 min','r15'),('60 min','r60')):
        S=ex&(z.px-z[r]>=20);S2=ex&(z.our-z[r]>=20);g=u(z[S],ss)
        rp=z.pnl-np.maximum(0,(100-z.pre-20)-z.bid);dr=((z.pnl-rp)[S]*z[ss][S]).sum()/100;dall=((z.pnl-rp)[ex]*z[ss][ex]).sum()/100
        print(f"  {nm}: snap-backs {S.sum()} ev {z[S].event.nunique()} earn {g:.0f}, rest {tot-g:.0f} ({cl(z.pnl[~S],z.event[~S],z[ss][~S])[0]:.1f}c) | cancel 25/50/75/100%: {tot-.25*g:.0f} {tot-.5*g:.0f} {tot-.75*g:.0f} {tot-g:.0f} break-even {tot/g:.0%} | reprice: {tot-.25*dr:.0f} {tot-.5*dr:.0f} {tot-.75*dr:.0f} {tot-dr:.0f} be {tot/dr:.0%}; all exposed repriced {tot-dall:.0f} | stricter (20 back from OUR price) n {S2.sum()} earn {u(z[S2],ss):.0f} be {tot/u(z[S2],ss):.0%}")
print('## dependence, full hour half');
for lab,z in(('fresh',W),('year',Y)):
    print(lab,'by month',(z.s*z.pnl/100).groupby(z.t.dt.strftime('%y-%m')).sum().round().to_dict())
    print(' cat',{c:(len(q),round(u(q)),round(cl(q.pnl,q.event)[0],1)) for c,q in z.groupby('cat')})
    d=(z.s*z.pnl/100).groupby(z.close.dt.date).sum().sort_values(ascending=False);print(' days',len(d),'total',round(d.sum()),'less best 5',round(d.iloc[5:].sum()),'less best 10',round(d.iloc[10:].sum()))
    s=(z.s*z.pnl/100).groupby(z.series).sum().sort_values(ascending=False);print(' series',len(s),'up',(s>0).sum(),'top',s.head(6).round().to_dict(),'bottom',s.tail(5).round().to_dict(),'less best 5 series',round(s.iloc[5:].sum()))
    e=(z.s*z.pnl/100).groupby(z.event).sum().sort_values(ascending=False);print(' events less best 10',round(e.iloc[10:].sum()),'worst',round(e.iloc[-1]))
    for g in('event','series'): print('  se by',g,[round(x,2) for x in cl(z.pnl,z[g],z.s)],end='')
    wk=z.t.dt.strftime('%G-%V');print('  week',[round(x,2) for x in cl(z.pnl,wk,z.s)])
    # range and fall
    days=pd.date_range('2025-01-20','2025-06-29') if lab=='fresh' else pd.date_range('2024-07-01','2025-06-30');
    for ss in('sm','s','sf'):
        w=(z[ss]*z.pnl/100).groupby(wk).sum();nw=12 if lab=='fresh' else 52;v=np.r_[w.values,np.zeros(nw-len(w))] if len(w)<nw else w.values;rng=np.random.default_rng(1);B=[rng.choice(v,len(v)).sum()*52/nw for _ in range(4000)]
        dd=(z[ss]*z.pnl/100).groupby(z.close.dt.normalize()).sum().sort_index().cumsum();print('  ',ss,'year rate',round(v.sum()*52/nw),'90%',np.quantile(B,[.05,.95]).round(),'worst fall',round((dd-np.maximum(dd.cummax(),0)).min()))
