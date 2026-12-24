from core import *
px,_=btc_hourly(); d,B=published(px,parts=True)
g6=pd.date_range('2015-12-01','2025-06-30 18:00',freq='6h'); p6=px.reindex(g6); W=pd.concat([b.w.reindex(g6).ffill() for b in B],axis=1).mean(axis=1)
f=W*(p6.shift(-1)/p6-1)-sum(b.cost.reindex(g6).fillna(0) for b in B)/4
o=d.loc['2016-01-01':'2025-06-30',['btc','carry','gold','total']].copy(); o['carry']=o.carry.fillna(.0125/365)
o['btc_one_clock']=(1+f).groupby(g6.normalize()).prod()-1; o['total_one_clock']=.5*(o.btc_one_clock+o.carry+o.gold)
o.to_csv('series.csv',index_label='date')
for w in(W1,W2): print({k:float(v) for k,v in stat(o.total_one_clock.loc[w[0]:w[1]]).items()})
# replay orders.csv from file: rebuild units and check last cash step
q=pd.read_csv('orders.csv'); s=np.where(q.side=='BUY',1,-1); print('units left',(s*q.units).groupby(q.asset).sum().round(8).to_dict(),'fees',q.fee.sum(),'slip',q.slippage.sum(),'net trade cash',-(s*q.notional).sum(),'n',len(q))
print(10000-(s*q.notional).sum()-q.fee.sum()-q.slippage.sum()+653.40-561.96+597.94)
