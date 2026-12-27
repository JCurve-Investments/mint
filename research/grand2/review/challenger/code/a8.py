import pandas as pd,numpy as np
from eng import bill
S=pd.read_csv('/home/user/w/r/research/grand2/review/challenger/daily.csv',index_col=0,parse_dates=True)
for a in('2022','2024-01-12'):
    print(a);x=S[a:];t=bill.reindex(x.index)
    for k in S:e=x[k]-t;w=(1+x[k]).cumprod();print(' ',k,round(100*(w.iloc[-1]**(365/len(x))-1),1),round(100*(1-w/np.maximum(w.cummax(),1)).max(),1),round(e.mean()/e.std()*365**.5,2))
