"""Cancellation cases, rivals at 98, cash, months, for the order that stays in the book."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pnl import *
T=pd.read_parquet(RUN+'T98.parquet'); j=pd.read_parquet(RUN+'fills_all.parquet'); j=join(j); j=j[(j.t0>='2024-07-01')&j.ticker.map(named_ok)].copy(); j['ref']=np.fmin(j['last'],j.last1m); j['jm']=j.px-j.ref
x=T[T.s99>0]; g=x.groupby(['ticker','buy'],sort=False); 
for q in(.5,1.):
    o=(g.s99.sum()*q).rename('a').reset_index(); o['our_yes']=~o.buy; z=j.merge(o[['ticker','our_yes','a']],on=['ticker','our_yes']); z['k']=np.floor(np.minimum(z.a,100)); z=z[z.k>=1]
    z['usd']=z.k*(z.pay-2)/100-np.where(z.t0>='2025-04-01',np.ceil(z.k*1.75*.02*.98-1e-9)/100,0); z['h']=np.where(z.t0<'2025-01-01','H2_24','H1_25')
    z['snap']=(z.jm>20)&(z.next1m<=z.px-20)
    for h,y in z.groupby('h'):
        s=y.usd.sum(); u=y.usd[(y.jm>20)].sum(); w=y.usd[y.jm>50].sum(); r=y.usd[y.snap].sum()
        rp=y.usd.where(~y.snap,y.k*(y.pay-(80-y.ref))/100).sum(); 
        def frac(f): return s-f*r
        print(f"share {q} {h}: total {s:.0f}; from jump>20 {u:.0f} ({(y.jm>20).sum()} fills); from jump>50 {w:.0f}; from jump>20 that snapped back 20+ {r:.0f} ({y.snap.sum()} fills, {y.event[y.snap].nunique()} events); without those {s-r:.0f}; those repriced to last+20 {rp:.0f}; break-even share of snapped profits cancelled {s/r:.2f}")
        top=y[y.snap].sort_values('usd',ascending=False); big=y.snap&(y.min_n>=1000); print('   snapped with 1000+ contracts at 99 (likely to complain): fills',big.sum(),'profit',round(y.usd[big].sum()),' total without them',round(s-y.usd[big].sum()))
        if q==.5: print('   months',y.groupby(y.t0.dt.strftime('%Y-%m')).usd.sum().round(0).to_dict()); print('   class',y.groupby('cat').usd.sum().round(0).to_dict())
# rivals: how often do sweeps end at exactly 98
t=pd.read_parquet(RUN+'touch_theirs.parquet'); k=(t.t0>='2024-07-01')&~t.ticker.map(cat).isin(['Financials','Crypto']); t=t[k]; J=t.px-np.fmin(t['last'],t.last1m)
B=t[J>20].copy(); B['at99']=B.at99-B.at98   # with cut 98 the engine's at99 counts 98 too
print('first print at 98+ after a jump>20:',len(B),' stopped at 98 (at99==0 in the instant)',(B.at99==0).mean(),' passed to 99',(B.at99>0).mean(),' both',((B.at99>0)&(B.at98>0)).mean()); print('contracts at 98 / at 99 in those instants',B.at98.sum(),B.at99.sum())
for h,b in B.groupby(B.t0.dt.strftime('%Y-%m')): print('  ',h,len(b),'stopped at 98 %.2f'%(b.at99==0).mean(),end=';')
print()
# cash, whole calendar
o=pd.read_parquet(RUN+'fills_all_open.parquet'); o['first']=pd.to_datetime(o['first'],unit='us',utc=True); o=o[~o.ticker.map(cat).isin(['Financials','Crypto'])]; m=markets()[['ticker','close']]; y=o.merge(m,on='ticker',how='left')
D=pd.date_range('2025-01-01','2025-06-25',freq='D',tz='UTC'); L=[((y['first']<=d)&(y.close>d)).sum() for d in D]; print('H1 live testable contracts mean/max',np.mean(L),np.max(L),'cash both sides at 100: $',4*np.mean(L),4*np.max(L)); H=y[y['first']>='2025-01-01']; print('new traded contracts a day in H1',len(H)/181,'testable',H.close.notna().sum()/181,'busiest day',H.groupby(H['first'].dt.date).size().max()); print('traded names of the year not testable',(y['first']>='2024-07-01').sum()-y[(y['first']>='2024-07-01')].close.notna().sum(),'of',(y['first']>='2024-07-01').sum())
