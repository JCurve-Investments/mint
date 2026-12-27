"""The registered test on the 12 fresh weeks, then the whole of January to June 2025 and the full year."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pnl import *; from scipy.stats import norm
r=pd.read_parquet(RUN+'fills_all.parquet'); r=r[r.t0>='2024-07-01']; j=join(r); j=j[j.ticker.map(named_ok)].copy(); j['jm']=j.px-np.fmin(j['last'],j.last1m); j3=join(r,3.); j3=j3[j3.ticker.map(named_ok)]
F=j[j.src=='fresh']; F3=j3[j3.src=='fresh']; print('fresh weeks:',sorted(F.t0.dt.strftime('%Y-%m-%d').unique())[:1],'days',F.t0.dt.date.nunique())
m,s=cse(F.pnl,F.day); line(F,'FRESH as rule reads'); print('one-sided p',norm.sf(m/s)); a=cse(F.pnl,F.day,F['size'])[0]; b=cse(F3.pnl,F3.day)[0]; print('paying 3: %.3f (%.3f)'%cse(F3.pnl,F3.day),' PASS' if norm.sf(m/s)<.01 and a>0 and b>0 else ' FAIL')
line(F[~F.early],'fresh, team code reading')
F=F.copy()
for k,g in F.groupby(F.t0.dt.strftime('%Y-%m')): line(g,'fresh '+k)
for k,g in F.groupby('cat'): line(g,'fresh '+k)
line(F[F.jm>20],'fresh jump>20'); line(F[~(F.jm>20)],'fresh rest'); line(F[F.jm>50],'fresh jump>50')
H=j[j.t0>='2025-01-01'].copy(); line(H,'JAN-JUN 2025 whole'); line(H[~H.early],'  team reading'); 
for k,g in H.groupby(H.t0.dt.strftime('%Y-%m')): line(g,'  '+k)
line(H[H['size']>=10],'  size>=10'); line(H[H['size']>=50],'  size>=50'); h3=j3[j3.t0>='2025-01-01']; line(h3,'  paying 3')
line(H[H.jm>20],'  jump>20'); line(H[~(H.jm>20)],'  rest (jump<=20)')
C=H.copy();k=C.jm>20; ref=np.fmin(C['last'],C.last1m); C.loc[k,'pnl']=C.pay[k]-(80-ref[k])-C.fee[k]; line(C,'  repriced to 20 past last')
def acc(x,cap,extra=0.,share=1.):
    k=np.floor(np.minimum(cap,x.min_n/2*share)); x=x[k>=1]; k=k[k>=1]; fee=np.where(x.t0>='2025-04-01',np.ceil(k*1.75*.02*.98-1e-9)/100,0)
    return pd.Series(k*(x.pay-2-extra)/100-fee,index=x.index),x
for lab,x,a0,b0 in(('Jan-Jun 2025',H,'2025-01-01','2025-06-30'),('Jul-Dec 2024',j[j.t0<'2025-01-01'],'2024-07-01','2024-12-31')):
    for cap in(20,100,1000):
        for extra in(0,1):
            p,y=acc(x,cap,extra); d=p.groupby(y.day.dt.tz_localize(None)).sum().reindex(pd.date_range(a0,b0),fill_value=0.); n=len(d); q=d.resample('W').sum(); rng=np.random.default_rng(1); B=[rng.choice(q.values,len(q)).sum() for _ in range(4000)]; e=d.cumsum(); dd=(e-np.maximum(e.cummax(),0)).min()
            print(f"{lab} cap {cap} extra {extra}: $ {d.sum():.0f} in the half, a year {d.sum()/n*365:.0f}, 90% {np.quantile(B,.05)*365/n:.0f} to {np.quantile(B,.95)*365/n:.0f}; worst fall ${dd:.0f}, worst day ${d.min():.0f}, less best 5 days {d.sort_values()[:-5].sum()/n*365:.0f}")
p,y=acc(H,100); e=p.groupby(y.event).sum().sort_values(ascending=False); print('H1 best events',e.head(8).round(0).to_dict(),'share of best 10',e.head(10).sum()/e.sum()); big=y.jm>20; print('profit from jump>20',p[big].sum(),'rest',p[~big].sum(), 'jump>50',p[y.jm>50].sum()); w=y.pay>50; print('winning fills',w.sum(),'of',len(y),'runaways a week',big.sum()/26)
c2=pd.DataFrame({'p':H.pnl-H.pnl.mean(),'d':H.day.astype(str),'e':H.event}); v=lambda k:(c2.groupby(k).p.sum()**2).sum(); print('H1 two-way (day, event) error',np.sqrt(v('d')+v('e')-v(['d','e']))/len(H)); s2=H['series']=H.ticker.str.split('-').str[0]; g=H.groupby('series').pnl.agg(['size','sum']).sort_values('sum',ascending=False); print(g.head(12).round(0).to_string()); print('series',len(g),'up',(g['sum']>0).sum())
print('H1 clustered by series',cse(H.pnl,H.series),'by week',cse(H.pnl,H.t0.dt.strftime('%G-%V')))
H.to_parquet(RUN+'h1.parquet')
