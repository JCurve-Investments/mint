"""B: cheaper gold, own holder. Signal at 16:00 from the last trade, order at 17:00 at real $1,000 fills; the fund is swapped at the close"""
import sys,numpy as np,pandas as pd
LAG=int(sys.argv[1]) if len(sys.argv)>1 else 0   # 0: 16:00 signal, 17:00 order the same day; 1: next session
O=pd.read_parquet('/tmp/bk/review/gap_bin.parquet'); G=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True); O['h']=G.held.reindex(O.index).fillna(0)
L=pd.read_csv('/home/user/mint/research/institute/exec_capital/daily_ledger.csv',index_col=0,parse_dates=True).reindex(O.index,method='ffill'); BH=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True).held.reindex(O.index,method='ffill')
x=np.log(O.p16*O.u16/O.G); x=x-x.rolling(60,min_periods=30).median(); xs=x.shift(LAG).values; B=(O.b17_1*O.u17).values; S=(O.s17_1*O.u17).values; g=O.gld.values; mid=(O.mid17*O.u17).values
T=[]; inn=None
for i in range(len(O)):
    if inn is None:
        if O.h.iloc[i]>0 and xs[i]<-.005 and B[i]==B[i]: inn=i
    elif (xs[i]>=0 or i-inn>=20 or O.h.iloc[i]==0) and S[i]==S[i]:
        T.append((inn,i,O.h.iloc[inn],np.log(S[i]/B[inn])-np.log(g[i]/g[inn]))); inn=None
T=pd.DataFrame(T,columns=['a','b','w','gap']); T=T[O.index[T.a]>='2020-10-12'].reset_index(drop=True); yrs=(O.index[-1]-pd.Timestamp('2020-10-12')).days/365.25; need=.5*T.w.values; at=lambda s:s.iloc[T.a].values
idle=.9*(.5*(1-BH.iloc[T.a].values)+.5*(1-T.w.values)); crash=at(L.crash_dollars); spare=at(L.exch_dollars_plus)
print(len(T),'trades,',round(yrs,2),'years; mean gap won before fees %.2f%%; wanted %.0f%% of the account; days in token %.0f%%'%(100*T.gap.mean(),100*need.mean(),100*(T.b-T.a).sum()/len(O)))
A={'earlier: all idle dollars':np.minimum(need,idle),'crash + spare, as audit':np.minimum(need,.95*(crash+spare)),'half the crash dollars':np.minimum(need,.5*crash+spare),'spare only':np.minimum(need,.95*spare),'T-bills+crash+spare (if all could stand there)':np.minimum(need,.95*(crash+spare+at(L.tbills.clip(lower=0))))}
for fee in(.001,.0025):
    for n,a in A.items():
        z=100*a*(T.gap.values-2*fee-.001); m=z.sum()/yrs; se=z.std(ddof=1)*len(z)**.5/yrs; r=(z.sum()/yrs)/se if se else 0
        f=lambda k:yrs*(2.8/(k*r))**2 if r>0 else np.inf
        print(f'fee {100*fee:.2f}% {n:46s} size {100*a.mean():.0f}%  gain {m:+.2f} ({se:.2f})  years to see it: full {f(1):.0f}, half {f(.5):.0f}; best trade {z.max()/yrs:.2f}')
print('years',T.groupby(O.index[T.a].year).gap.agg(['count','mean']).round(4).T.to_string()); c=L.pnl_crash; on=np.zeros(len(O),bool)
for a,b in zip(T.a,T.b): on[a:b]=True
print('crash income while the token is held, points a year',round(100*c[on].sum()/yrs,2),'of',round(100*c.sum()/yrs,2)); print('T-bills lost if the wanted share always stood ready at the exchange, bills at 4%%: %.1f a year'%(4*(need.mean()-.11)))
u=T.gap.values-.003; m,s=u.mean(),u.std(ddof=1); print('net gain a trade at .10%%: %.2f%% (swing %.2f%%), %.1f trades a year; years for a live record to show it (2 errors, 80%%): full %.1f, half %.1f; at .25%%: full %.1f, half %.1f'%(100*m,100*s,len(u)/yrs,*[(2.8*s/z)**2/(len(u)/yrs) for z in(m,m/2,m-.003,(m-.003)/2)]))
mo=lambda g,e,k:yrs*(2.8*e/(k*g))**2; print('by the monthly errors of the audit: .25 (.08) full %.0f half %.0f; .11 (.06) full %.0f half %.0f'%(mo(.25,.08,1),mo(.25,.08,.5),mo(.11,.06,1),mo(.11,.06,.5)))
