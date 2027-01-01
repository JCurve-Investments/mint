"""Author's per-day file against mine; same-day A, share of V; his numbers at equal swing"""
import pandas as pd,numpy as np
for t in('spy','qqq','iwm'):
    a=pd.read_pickle(f'/tmp/opt/r_{t}.pkl'); b=pd.read_pickle(f'/tmp/rev_{t}.pkl').set_index('d'); i=a.index.intersection(b.index); a_,b_=a.loc[i],b.loc[i]
    print(t,len(a),len(b),len(i),{c:(round(a_[c].corr(b_[d]),3),round(a_[c].mean(),4),round(b_[d].mean(),4)) for c,d in(('A','A'),('C','Am'),('Aun','A0'),('B','B'),('D1','D1w'),('vb','vb'),('atm','va'))},'gate same',(a_.gate==b_.gate).mean(),'only his days A',a.loc[a.index.difference(b.index)].A.mean().round(4), 'years of them',a.index.difference(b.index).year.value_counts().head(5).to_dict())
