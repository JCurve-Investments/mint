"""C: funding and T-bills by year from raw files; ledger arithmetic of the hedge; E failure table"""
import numpy as np,pandas as pd
f=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv',parse_dates=['time']); f=f[f.time<'2025-07-01']; print(f.head(2).to_string(),len(f),'gaps over 9h',(f.time.diff()>pd.Timedelta('9h')).sum())
fd=f.groupby(f.time.dt.floor('D')).last_funding_rate.sum()*365
t=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; t=pd.to_numeric(t,errors='coerce').dropna()
L=pd.read_csv('/home/user/mint/research/institute/exec_capital/daily_ledger.csv',index_col=0,parse_dates=True); L=L[:'2025-06-26']; s=-L.short; T=t.reindex(pd.date_range('2015-01-01','2025-06-30')).ffill().reindex(L.index); X=L['2020':].copy(); F=fd.reindex(X.index)
g=X.index.year; sh=s.reindex(X.index); q=lambda x:x.groupby(g).mean()
print(pd.DataFrame(dict(funding=100*q(F),short_share=100*q(sh),while_short=100*q(F*sh)/q(sh),yield_=q(T.reindex(X.index)),earned_gross=100*q(F*sh))).round(2).to_string())
c=[x for x in L.columns if x.startswith('pnl')]; print((36500*L[c]['2020':].groupby(g).mean()).round(2).T.to_string())
for a in('2015-10-01','2020-01-01','2023-01-01'):
    z=L[a:]; sz=(-z.short).mean(); print(a,'mean short',round(100*sz,1),'coins',round(100*(z.coins_exchange+z.coins_keepers).mean(),1),'tbills',round(100*z.tbills.mean(),1),'crash',round(100*z.crash_dollars.mean(),1),'T-bill rate average less .25:',round((T[a:]-.25).clip(lower=0).mean(),2),'pnl tbill',round(36500*z.pnl_tbill.mean(),2),'crash',round(36500*z.pnl_crash.mean(),2))
L=L['2015-10-01':]; print('--- E')
ce,ck,sh=L.coins_exchange,L.coins_keepers,-L.short; ed=(L.exch_dollars_plus+L.exch_owed); K,G,TB=L.crash_dollars,L.gold_fund,L.tbills.clip(lower=0)
tot=ce+ck+ed+K+G+L.tbills+L.broker_owed; print('places add to',tot.describe()[['min','max']].tolist())
pr=lambda n,x:print(f'{n:52s} {100*x.mean():5.1f} / {100*x.max():5.1f} on {x.idxmax().date()}  above 25%: {100*(x>.25).mean():.1f}% of days')
pr('one exchange, all',ce+ed.clip(lower=0)+K); pr('one of two, crash money at a third',.5*(ce+ed.clip(lower=0))); pr('one of two, crash money split',.5*(ce+ed.clip(lower=0)+K)); pr('the third place alone',K)
pr('one of two, lopsided 60/40',.6*(ce+ed.clip(lower=0))); pr('gold, one of two',.5*G); pr('gold, one of two, 60/40',.6*G); pr('keeper, one',ck); pr('keeper, one of two',.5*ck)
pr('exchange that is also a keeper (shared company)',.5*(ce+ed.clip(lower=0)+ck)); pr('one exchange, all net Bitcoin at one plus crash',ce+ck+K)
# after the failure: the short there is gone, coins at keeper are left unhedged; net Bitcoin afterwards and a further 10%/20% fall before it is rebuilt
net=ce+ck+L.short+L.long_contract; aft=(ck+.5*ce)-.5*sh+.5*L.long_contract
pr('net Bitcoin before',net); pr('net Bitcoin after one of two exchanges fails',aft.clip(lower=0)); pr('jump in net Bitcoin',(aft-net))
pr('one of two + 20% Bitcoin fall before the hedge is back',.5*(ce+ed.clip(lower=0))+.2*aft)
w=pd.Series(np.where(G>.44,1,0),G.index); print('gold fund above 40%: days',100*(G>.4).mean().round(3)); pr('broker all',ck+G+TB)
