import pandas as pd,numpy as np
z=pd.read_parquet('/tmp/payers/m3.parquet'); z['e']=100*(z.imp-z.bond)*z['T']
for c,x in z.groupby('c'):
    e=x.set_index('t').e; m=e.rolling(60,min_periods=40).median().shift(1); w=e-m; on=None; o=[]
    for i in range(len(w)-1):
        if on is None and w.iloc[i]>.5: on=i+1
        elif on is not None and w.iloc[i]<.1: o.append((w.index[on].date(),w.index[i+1].date(),round(w.iloc[on-1],2),round(e.iloc[on]-e.iloc[i+1]-.04,2))); on=None
    print(c,len(e),'day sd of change %.2f'%e.diff().std(),'trades',o,'sum',round(sum(q[3] for q in o),2))
