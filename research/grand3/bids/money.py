"""Dollars a year, cash, worst week, link with MINT. Cap 100, first order then cancel, half of the volume; year to 30 June 2025."""
import pandas as pd,numpy as np,json,sys
import eng
RUN=eng.MY;out={}
T=pd.read_parquet(RUN+'cyc3_test.parquet',columns='g h bid fill vs vh pnl event close t0 p_net_gb p_haz'.split()).rename(columns={'p_net_gb':'net','p_haz':'haz'})
P=pd.concat([pd.read_parquet(RUN+f'panel_poly_{x}.parquet') for x in 'AB']);P=P[P.h>=1719792000].copy();P['close']=pd.to_datetime(P.day)+pd.Timedelta(hours=23);P['g']+=10**8
def book(X,C,K,rank=True):
    X=X.reset_index(drop=True);cost=X.bid.values/100;sc=(X.haz*X.net.clip(0)/X.bid).values if rank else np.random.default_rng(1).random(len(X));o=np.lexsort((-sc,X.h.values));w=K*cost[o];h=X.h.values[o];cs=np.cumsum(w);st=np.r_[True,h[1:]!=h[:-1]];base=np.maximum.accumulate(np.where(st,cs-w,0));q=np.clip((C-(cs-w-base))/w,0,1)*K;a=np.empty(len(X));a[o]=q
    F=(X.fill==1).values;r=X[F].copy();r['s']=np.minimum(a[F],.5*r.vs);r=r[r.s>0];r['usd']=r.s*r.pnl/100;hw=pd.Series(a*cost).groupby(X.h.values).sum()
    held=pd.concat([pd.Series((r.s*r.bid/100).values,index=pd.to_datetime(r.t0,unit='s')),pd.Series(-(r.s*r.bid/100).values,index=r.close.astype('datetime64[ns]'))]).sort_index().cumsum()
    d=r.usd.groupby(r.close.dt.normalize()).sum().reindex(pd.date_range('2024-07-01','2025-06-30'),fill_value=0);wk=d.resample('W').sum();c=d.cumsum();ev=r.groupby(r.event.astype(str)).usd.sum();se=np.sqrt((ev**2).sum());g=np.random.default_rng(4);w_=wk.values;b=[g.choice(w_,52).sum() for _ in range(4000)]
    return d,dict(usd=round(d.sum()),lo90=round(np.quantile(b,.05)),hi90=round(np.quantile(b,.95)),fills=len(r),waiting_mean=round(hw.mean()),waiting_max=round(hw.max()),held_max=round(held.max()),worst_day=round(d.min()),worst_week=round(wk.min()),fall=round((c-np.maximum(c.cummax(),0)).min()),less_best5=round(d.sum()-d.nlargest(5).sum()),worst_event=round(ev.min()))
D={}
for lab,X in(('Kalshi',T),('Polymarket Yes/No',P)):
    for C,K in((2000,100),(5000,100),(10000,100),(25000,300),(100000,1000)): D[lab,C],out[f'{lab} waiting {C} cap {K}']=book(X[['h','bid','fill','vs','vh','pnl','event','close','t0','net','haz']],C,K);print(lab,C,K,out[f'{lab} waiting {C} cap {K}'])
Z=pd.concat([T.assign(event='k'+T.event.astype(str)),P])[['h','bid','fill','vs','vh','pnl','event','close','t0','net','haz']]
for C,K in((8000,100),(20000,100),(20000,300),(80000,300),(80000,1000)): D['both',C],out[f'both waiting {C} cap {K}']=book(Z,C,K);print('both',C,K,out[f'both waiting {C} cap {K}'])
D[('both',8000)].to_frame('usd_cap100').to_csv('out/daily.csv')
k,p=D['Kalshi',10000],D['Polymarket Yes/No',10000];out['link Kalshi Polymarket weekly']=round(float(k.resample('W').sum().corr(p.resample('W').sum())),2)
print(out['link Kalshi Polymarket weekly']);json.dump(out,open('out/money.json','w'),indent=1,default=float)
