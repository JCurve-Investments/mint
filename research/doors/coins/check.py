import pandas as pd,numpy as np,urllib.request,json
F=pd.read_csv('flows.csv',parse_dates=['d']).set_index('d'); g=lambda n:F[[c for c in F if c.startswith(n+'_')]].sum(axis=1); A=pd.DataFrame({k:g(k) for k in('tot','S','Sdir','H','self','rest')})
o=pd.read_csv('/tmp/binfo/obm/spent_value_ge365d_btc.csv',parse_dates=['date']).set_index('date').value.reindex(A.index)
for a,b in(('2013','2018'),('2019','2025')): x=A[a:b]; y=o[a:b]; print(a,'covers',round(x.tot.sum()/y.sum(),3),'daily link',round(x.tot.corr(y,method='spearman'),3),'shares',(x.sum()/x.tot.sum()).round(3).to_dict())
for n,d in(('Coinbase own storage Dec 2018','2018-12-04'),('Bitfinex stolen','2022-02-01'),('Mt Gox','2024-05-28'),('Mt Gox to creditors','2024-07-05'),('Silk Road coins US seizure','2020-11-03'),('BTC-e wallet','2022-11-23')):
    d=pd.Timestamp(d); print(n,A.loc[d:d+pd.Timedelta(days=4)].sum().round().to_dict(),'H 7 days later',round(A.H[d+pd.Timedelta(days=7):d+pd.Timedelta(days=11)].sum()))
u='https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=FlowInExNtv&frequency=1d&page_size=10000&end_time=2025-06-30'
try:
    j=json.load(urllib.request.urlopen(u,timeout=60))['data']; c=pd.Series({pd.Timestamp(x['time'][:10]):float(x['FlowInExNtv']) for x in j}); c=c[:'2025-06-30']; c.to_csv('/tmp/chain/cm_in.csv')
    for a,b in(('2013','2018'),('2019','2025')):
        z=pd.concat([np.log(A+1).rolling(7).mean(),np.log(c).rolling(7).mean().rename('in')],axis=1)[a:b].diff(7).dropna(); print(a,'weekly changes, link with exchange inflow',z.corr(method='spearman')['in'].round(2).to_dict())
except Exception as e: print('CM',e)
print(A.S.groupby(A.index.year).sum().round(),A.tot.groupby(A.index.year).sum().round()); print(A.tot['2013':].nlargest(25))
