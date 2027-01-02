import pandas as pd,numpy as np
R='/home/user/mint/research/'
b=pd.read_csv(R+'bottle2/base_btc.csv',index_col=0,parse_dates=True);g=pd.read_csv(R+'bottle2/base_gold.csv',index_col=0,parse_dates=True)
d=pd.DataFrame({'b':b.e1-b.tb,'g':(g.e1-g.tb).reindex(b.index).fillna(0)})
print(b.tb.groupby(b.index.year).sum().round(4).tolist(), g.tb.groupby(g.index.year).sum().round(4).tolist())
def s(x,n): 
 m=x.resample('ME').sum();q=x.resample('YE').sum()
 print(n,'mean',x.mean()*365,'sdD',x.std()*365**.5,'sdM',m.std()*12**.5,'sdQ',x.resample('QE').sum().std()*2,'sdY',q.std(), 'skewD',x.skew())
for a,z in (('2015','2025'),('2015','2019'),('2020','2025')):
  e=d[a:z];s(e.b,'btc');s(e.g,'gold');s((e.b+e.g)/2,'fused');print(a,'corr D/M',e.b.corr(e.g),e.resample('ME').sum().corr().iloc[0,1],e.resample('QE').sum().corr().iloc[0,1])
x=(g.e1-g.tb);print('gold 2006-15:',x[:'2015-09'].mean()*252,x[:'2015-09'].std()*252**.5)
p=pd.read_csv(R+'solve/payer/daily_parts.csv',index_col=0,parse_dates=True);print(p.corr().round(2));print(p.resample('ME').sum().corr().round(2).iloc[0]);print((p.std()*365**.5).round(3),(p.mean()*365).round(3))
