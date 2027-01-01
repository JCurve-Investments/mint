import sys; sys.argv=['x','none']; from t3 import *
for a in(('GC=F','xauusd',13*60+29),('SI=F','xagusd',13*60+24)):
    d=basis(*a).dropna(); z=d.b.diff(); 
    for y in('2019','2023','2024'): q=z[y]; print(a[0],y,[(i.strftime('%m-%d'),round(v)) for i,v in q[q.abs()>18].items()])
    w=d.b['2023-01-15':'2023-04-10']; print([(i.strftime('%m-%d'),round(v)) for i,v in w.items()])
