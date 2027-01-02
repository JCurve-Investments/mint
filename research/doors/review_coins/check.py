import numpy as np,pandas as pd
r=pd.read_csv('my_flows.csv',index_col=0,parse_dates=True)
S=lambda p:r[[p+str(b) for b in range(3)]].sum(axis=1)
o=pd.read_csv('/tmp/binfo/obm/spent_value_ge365d_btc.csv',index_col=0,parse_dates=True).value.reindex(r.index)
c=pd.read_csv('/tmp/chain/cm_in.csv',index_col=0,parse_dates=True).iloc[:,0].reindex(r.index)
print('found share',(r.found.sum()/r.ninp.sum()))
for a,b in(('2013','2018'),('2019','2025')):
    s=slice(a,b);print(a,'rank vs OBM',round(S('tot')[s].corr(o[s],method='spearman'),4),'ratio',round(S('tot')[s].sum()/o[s].sum(),3),{k:round(S(k)[s].sum()/S('tot')[s].sum(),3) for k in('self','house','del','mov','late','dust')},'hub/pool',r.hub[s].sum().round(),r.pool[s].sum().round())
    z=lambda x:(lambda w:((w-w.rolling(365).mean())/w.rolling(365).std()))(np.log(x.rolling(7).sum()+1))
    Z=pd.DataFrame({'DEL':z(S('del')),'MOV':z(S('mov')),'IN':z(c)})[s].dropna();print(Z.corr(method='spearman').round(2).to_string())
    Z7=Z.diff(7).dropna();print('7-day changes',Z7.corr(method='spearman').round(2).to_string())
for a,b in(('2018-12-02','2018-12-11'),('2022-01-31','2022-02-05'),('2024-05-27','2024-06-01'),('2024-07-04','2024-07-17'),('2024-06-18','2024-07-14')):
    print(pd.DataFrame({k:S(k)[a:b].round() for k in('tot','self','house','orig','del','mov','late')}).to_string())
