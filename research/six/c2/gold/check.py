"""second calculation with hd.at only (no grid); development years"""
import numpy as np,pandas as pd,hd
x=hd.load('xauusd'); x=x[x.index<'2016-12-31']; E=pd.read_csv('events.csv',parse_dates=['t']); E=E[E.t<'2016-12-31']
def p(D,dm,t): return np.array([hd.at(x,[q.normalize()],(q+pd.Timedelta(minutes=dm)).hour,(q+pd.Timedelta(minutes=dm)).minute).iloc[0] for q in D])
for k in(['jobs','cpi','fed'],['fed']):
    D=E[E.k.isin(k)].t; a,b,c,d=[p(D,m,0) for m in(-1,5,6,90)]; r=np.sign(b-a)*np.log(d/c)*1e4; r=r[~np.isnan(r)]; print(k,len(r),r.mean().round(2),(r.std(ddof=1)/len(r)**.5).round(2))
D=pd.bdate_range('2009-03-16','2016-12-30'); a,b,c,d=[hd.at(x,D,*q) for q in((3,0),(8,15),(8,16),(15,59))]; r=(np.sign(b-a)*np.log(d/c)*1e4).dropna(); print('S4',len(r),r.mean().round(2),(r.std()/len(r)**.5).round(2))
