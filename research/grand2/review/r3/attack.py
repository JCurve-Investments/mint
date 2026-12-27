import sys; sys.path.insert(0,'/home/user/w/r/research/grand2/review/r3')
from pnl import *
S='2024-07-01'
r=pd.read_parquet(RUN+'fills_old.parquet'); L=join(r); L=L[L.t0>=S].copy(); L['jm']=L.px-np.fmin(L['last'],L.last1m)
print('last vs last1m differ:',(L['last']!=L.last1m).mean(),' unknown last',L['last'].isna().mean())
line(L,'strict all')
for c in(20,50): line(L[L.jm>c],f'jump(min def)>{c}'); line(L[~(L.jm>c)],f'  rest')
# reversal, no outcomes used
B=L[L.jm>20]; print('jump>20: next trade a minute later, median',B.next1m.median(),'worth-2:',(100-B.next1m-2).mean(),'n',B.next1m.notna().sum(),' next trade after:',(100-B.next-2).mean())
print(B[['inst_k','inst_n','at99','min_n','gap_min']].describe(percentiles=[.1,.25,.5,.75,.9]).round(1).to_string()); print('multi-price sweep share',(B.inst_lo<99).mean(),'mixed',B.mixed.mean(),'98 also printed at that instant',(B.at98>0).mean())
print('adjusted to last+20 for jump>20:'); A=L.copy(); k=A.jm>20; ref=np.fmin(A['last'],A.last1m); A.loc[k,'pnl']=A.pay[k]-(100-(ref[k]+20))-A.fee[k]; line(A,'  repriced to edge of band'); A.loc[k,'pnl']=0; line(A,'  cancelled')
A.loc[k,'pnl']=np.minimum(L.pnl[k],0); line(A,'  winners cancelled, losers kept')
T=join(pd.read_parquet(RUN+'touch_theirs.parquet')); T=T[T.t0>=S]; line(T,'touch at 98+, full queue luck'); T=T.copy(); line(T[T.px<98.5],'  first hit at exactly 98'); line(T[T.px>98.5],'  first hit at 99')
key=set(zip(L.ticker,L.our_yes)); m=np.array([x in key for x in zip(T.ticker,T.our_yes)]); line(T[~m],'  never strict-filled')
for y in('2024','2025'): line(T[T.t0.dt.year==int(y)],'touch '+y)
d=(L.pnl*np.minimum(L['size'],100)/100); g=d.groupby(L.day).sum().sort_values(ascending=False); print('days',len(g),'top5',g.head(5).round(0).to_dict(),'total',g.sum()); 
e=d.groupby(L.event).sum().sort_values(ascending=False); print('top events',e.head(12).round(0).to_dict()); print('top10 events share',e.head(10).sum()/e.sum(),'top25',e.head(25).sum()/e.sum(),'winners n',(L.pay>50).sum())
d1=(L.pnl*np.minimum(L['size'],1000)/100).groupby(L.day).sum().sort_values(ascending=False); print('cap1000 top days',d1.head(5).round(0).to_dict())
print('size quantiles of fills',L['size'].quantile([.1,.25,.5,.75,.9]).to_dict(), 'winning',L[L.pay>50]['size'].quantile([.1,.25,.5,.75,.9]).to_dict()); print('fills with whole size<1',(L['size']<1).mean())
