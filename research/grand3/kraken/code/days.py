"""60 days with the most gate minutes on Binance (coin pairs 1 to 100; breadth two minutes old >= 25%), August 2020 to June 2025. No return is read. Order of download drawn at random."""
import json,calendar,random,numpy as np,pandas as pd
W='/home/user/w/run/r3/rev_crash/work/';X={}
for m in [str(p) for p in pd.period_range('2020-08','2025-06',freq='M')]:
    y,q=map(int,m.split('-'));t0=calendar.timegm((y,q,1,0,0,0))//60-2880;b=np.load(W+f'br_b_{m}.npy');T=calendar.monthrange(y,q)[1]*1440
    g=np.r_[False,False,b[:-2]>=.25];g[:2880]=0;g[2880+T:]=0
    for t in np.flatnonzero(g)+t0: X.setdefault(str(pd.Timestamp(int(t//1440),unit='D').date()),[]).append(int(t))
rk=sorted((d for d in X if d<'2025-06-30'),key=lambda d:(-len(X[d]),d))[:60];o=sorted(rk);random.seed(7);random.shuffle(o)
json.dump(dict(order=o,gate={d:X[d] for d in o},all_days=len(X),all_minutes=sum(map(len,X.values()))),open('../out/days.json','w'));print(len(X),sum(map(len,X.values())),sum(len(X[d]) for d in o),sorted(rk))
for d in o[:3]:
    n=np.zeros(3000,bool);b=int(pd.Timestamp(d).value//10**9//60)-200
    for t in X[d]: n[max(0,t-75-b):t+6-b]=1
    print(d,len(X[d]),n.sum())
