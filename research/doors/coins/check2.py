import pandas as pd,numpy as np
F=pd.read_csv('flows2.csv',parse_dates=['d']).set_index('d'); A=pd.DataFrame({k:F[[c for c in F if c.startswith(k+'_')]].sum(axis=1) for k in('tot','P','Q','I','self')})
c=pd.read_csv('/tmp/chain/cm_in.csv',index_col=0,parse_dates=True).iloc[:,0]
for a,b in(('2013','2018'),('2019','2025')):
    x=A[a:b]; print(a,(x.sum()/x.tot.sum()).round(3).to_dict()); z=pd.concat([np.log(A+1).rolling(7).mean(),np.log(c.clip(lower=1)).rolling(7).mean().rename('in')],axis=1)[a:b].diff(7).dropna(); print('   weekly link with exchange inflow',z.corr(method='spearman')['in'].round(2).to_dict())
for n,d in(('Coinbase Dec 2018','2018-12-04'),('Bitfinex stolen','2022-02-01'),('Mt Gox','2024-05-28'),('Silk Road','2020-11-03'),('BTC-e','2022-11-23')):
    d=pd.Timestamp(d); print(n,A.loc[d:d+pd.Timedelta(days=4)].sum().round().to_dict())
