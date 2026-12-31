import numpy as np,pandas as pd
f=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv'); t=pd.to_datetime(f.time,unit='ms',errors='coerce') if pd.api.types.is_numeric_dtype(f.time) else pd.to_datetime(f.time); t=pd.DatetimeIndex(t); t=t.tz_localize(None) if t.tz is not None else t
s=pd.Series(f.last_funding_rate.values,t)[:'2025-06-30 23:59']; T=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce')[:'2025-06-30']
L=pd.read_csv('/home/user/mint/research/institute/exec_capital/daily_ledger.csv',index_col=0,parse_dates=True); d=s.groupby(s.index.normalize()).sum(); sh=-L.short.clip(upper=0)
for a,b in(('2020','2021'),('2022','2022'),('2023','2023'),('2024','2024'),('2025','2025')):
    q=d[a:b]; w=sh.reindex(q.index).fillna(0); print(a,b,'funding %.1f%%, weighted by the short %.1f%%, T-bills %.1f%%, short %.2f'%(36500*q.mean(),36500*(q*w).sum()/w.sum(),T[a:b].mean(),w.mean()))
c=L.pnl_crash; print('crash income by year, points',(100*c.groupby(c.index.year).sum()).round(2).to_dict()); k=c[c>0].sort_values()[::-1]; y=c['2020':]; big=y.sort_values()[::-1]; print('share of best 5 / 10 days since 2020: %.0f%% %.0f%%'%(100*big[:5].sum()/y.sum(),100*big[:10].sum()/y.sum()))
