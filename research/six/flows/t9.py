from t3 import *; import json
j=json.load(open('/tmp/bk/flows/y_GDX.json'))['chart']['result'][0]; q=j['indicators']['quote'][0]; y=pd.DataFrame(dict(o=q['open'],c=q['close'],adj=j['indicators']['adjclose'][0]['adjclose']),index=pd.to_datetime(j['timestamp'],unit='s').normalize()).astype(float).dropna(); y=y[y.index<'2025-07-01']; r=G(y)
Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet'); Y['date']=pd.to_datetime(Y.date).astype('datetime64[ns]'); x=Y[(Y.m=='GDXJ')&(Y.date<'2025-07-01')].set_index('date').sort_index(); s=G(x)
print('open price stale? share open==close before',[(k,round(((y.o==y.c.shift())[k]).mean(),3)) for k in ('2008','2012','2020')])
for n,z in (('GDX',r),('GDXJ',s)): print(n,{f'{a}-{b}':m(z.rev2[a:b]) for a,b in (('2006','2008'),('2009','2010'),('2011','2015'),('2016','2019'),('2020','2025'))},'all since 2009',m(z.rev2['2009':]))
n=(r.rev2-4e-4)['2009':]; B0=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True); J=pd.DataFrame(dict(n=n)); J['e']=B0.e1.shift(-0).reindex(J.index); J['sw']=B0.sideways.reindex(J.index)
print('GDX net of .04: %.1f a year, Sharpe %.2f, fall %.0f%%'%(252e2*n.mean(),n.mean()/n.std()*252**.5,100*(1-np.exp((n.cumsum()-n.cumsum().cummax()).min()))),'link',J.n.corr(J.e).round(2),'sideways gold days',m(J.n[J.sw==True]),'net 2016 on',m(n['2016':]))
P=pd.read_parquet('/tmp/bk/flows/paxg.parquet')
from t1 import at; d=B0['2020-09-01':].index; pp=pd.Series(at(P.o[P.n>0],d,960),d); print('PAXG v GLD daily link by year',{k:round(v,2) for k,v in pd.concat([np.log(pp).diff(),np.log(B0.close[d]).diff()],axis=1).groupby(d.year).apply(lambda q:q.iloc[:,0].corr(q.iloc[:,1])).items()})
