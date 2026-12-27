"""Kalshi bids of the recorded year (July 2024 to June 2025, first order only, half its volume, cap 100): income, daily series and stake held for smaller amounts of cash. Allocation as in bids/money.py; second line without the forecast (past volume / bid is not in the panel, so random order is the floor)."""
import pandas as pd,numpy as np,json
RUN='/home/user/w/run/r3/bids/';OUT='/home/user/w/r/research/grand3/smallbook/out/'
X=pd.read_parquet(RUN+'cyc3_test.parquet',columns='h bid fill vs pnl event close t0 p_net_gb p_haz'.split());c=X.bid.values/100;h=X.h.values;K=100;IX=pd.date_range('2024-07-01','2025-06-30');O={};S={};H={}
for rank in('forecast','random'):
    sc=(X.p_haz*X.p_net_gb.clip(0)/X.bid).values if rank=='forecast' else np.random.default_rng(1).random(len(X));o=np.lexsort((-sc,h));w=K*c[o];hh=h[o];cs=np.cumsum(w);st=np.r_[True,hh[1:]!=hh[:-1]];base=np.maximum.accumulate(np.where(st,cs-w,0));bf=cs-w-base
    for C in(250,500,1000,1250,1500,2000,2500,3750,5000,10000):
        q=np.clip((C-bf)/w,0,1)*K;a=np.empty(len(X));a[o]=q;F=(X.fill==1).values;r=X[F].copy();r['s']=np.minimum(a[F],.5*r.vs);r=r[r.s>0];r['usd']=r.s*r.pnl/100;r['cost']=r.s*r.bid/100;cl=r.close.astype('datetime64[ns]');t=pd.to_datetime(r.t0,unit='s')
        d=r.usd.groupby(cl.dt.normalize()).sum().reindex(IX,fill_value=0.)
        e=pd.concat([pd.Series(r.cost.values,t.values),pd.Series(-r.cost.values,cl.values)]).sort_index().cumsum();dayend=e.resample('1D').last().ffill().reindex(IX).ffill().fillna(0);daymax=e.resample('1D').max().reindex(IX).ffill().fillna(0)
        O[f'{rank} {C}']=dict(usd=round(r.usd.sum()),fills=len(r),waiting_mean=round(float(np.minimum(pd.Series(a*c).groupby(h).sum(),C).mean())),held_at_day_end_mean=round(dayend.mean()),held_at_day_end_max=round(dayend.max()),held_inside_day_max=round(daymax.max()),hours_to_result=round(float(((cl-t).dt.total_seconds()/3600).median()),1),worst_day=round(d.min()),worst_week=round(d.resample('W').sum().min()),day_sd=round(d.std(),1))
        if rank=='forecast': S[C]=d;H[C]=dayend
        print(rank,C,O[f'{rank} {C}'],flush=True)
pd.DataFrame({f'usd_{C}':S[C] for C in S}|{f'held_{C}':H[C] for C in H}).rename_axis('date').to_csv(OUT+'events_daily.csv',float_format='%.3f');json.dump(O,open(OUT+'events_cash.json','w'),indent=1)
