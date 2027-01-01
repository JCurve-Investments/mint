from core import *
p=price(); s=obm('supply_btc'); W=zlog(obm('spent_value_ge365d_btc'),s); Y=zlog(obm('spent_value_lt155d_btc'),s); lp=np.log(p)
m30=lp.diff(30); y=lp.shift(-5)-lp
for a,b in (E1_,E2_): print(a,b,{k:round(float(v),4) for k,v in test(W.shift(1),y,[m30,Y.shift(1)],a,b).items()})
bk=book(W,p)
for a,b in (('2013-01-01','2018-12-31'),('2015-01-01','2018-12-31'),E2_):
  for c in (5e-4,1e-3):
    x=book(W,p,c).loc[a:b].dropna(); print(a,b,'cost',c,'Sharpe %.2f se %.2f annual %.3f swing %.3f fall %.3f turn/yr %.1f avgpos %.3f'%(sh(x.net),sh_se(x.net),x.net.mean()*365,x.net.std()*365**.5,mdd(x.net),x.held.diff().abs().sum()/len(x)*365,x.held.mean()))
# price check vs exchange
for f in ('coinbase_btcusd_1h','binance_btcusdt_1h'):
  h=pd.read_csv(f'/tmp/ext/{f}.csv'); print(h.columns.tolist(),h.iloc[0].tolist())
