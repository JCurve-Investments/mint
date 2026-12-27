import numpy as np,pandas as pd,sys
from scipy import stats
W='/home/user/w/run/r3/rev_crash/work/';IX=pd.date_range('2020-08-01','2025-06-30');Y=len(IX)/365.25
def fills(k,f): r=pd.read_parquet(W+f'fills_{k}.parquet');return r[r.form==f]
def daily(r,col='net',x=None): v=r.w*(r[col] if x is None else x);return v.groupby(r.date).sum().reindex(IX,fill_value=0.)
def t2(s):
    m=s.groupby(s.index.to_period('M')).sum();t=min(s.mean()/s.std()*len(s)**.5,m.mean()/m.std()*len(m)**.5);return 100*s.sum()/Y,abs(100*s.sum()/Y/t),t
def show(n,s): p,e,t=t2(s);print(f'{n:46s} {p:6.2f} ({e:.2f}) t {t:5.2f} worst day {100*s.min():.2f}',flush=True)
