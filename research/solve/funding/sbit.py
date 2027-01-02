"""Why does SBIT lag? Compare with its model and with BITI and the 2x long ether twin"""
from t1 import *
import json,urllib.request
d=(rS-mS).dropna(); print(d.describe()); o=d[d.abs()>.006]; print(o.round(4).to_string())
m=d.groupby(d.index.to_period('M')).sum()*100; x=(-2*p.fr+0)[d.index]; print(m.round(2).to_dict()); print('link of gap with move',np.polyfit(x,d,1)); 
d2=rS-2*rB+p.tb-0; print('SBIT - 2*BITI + bill, sum',round(100*d2.dropna().sum(),2), 'sd',d2.std()); j=d2.dropna(); print((100*j.groupby(j.index.to_period('M')).sum()).round(2).to_dict())
c=yh('SBIT'); a=yh('SBIT','adj'); r=(a/a.shift(1))/(c/c.shift(1)); print('payout days',r[r>1.0005].round(4).to_dict())
