from adapt import *
o=run(months('2021-01','2025-06'),atgt(24,12,.3,None,'rank',0),band=1.);print({str(y):round(q.g.sum()/q.to.sum()*1e4,1) for y,q in o.groupby(o.index.year)})
a=pd.concat([pd.read_csv(OUT+f,index_col=0) for f in('daily_2021-01_2023-12.csv','daily_2024-01_2025-06.csv')]);a['block']=np.where(a.index<'2023','design',np.where(a.index<'2024','choose','final'));a.to_csv(OUT+'daily_frozen_rule_net.csv');print(len(a))
