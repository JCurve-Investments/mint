"""Exploratory checks of question G after its result: years, five starting days, 2020 left out, past returns as control, other holding times, money."""
import json,runpy,sys,numpy as np,pandas as pd
src=open('/home/user/mint/research/round4/info2/code/gf.py').read().split('# F\n')[0];exec(src);O={}
Z=b
def run(off=0,h=5,mask=None,ctl=False,lag=0):
    f=Z[::-1].rolling(h).sum()[::-1].shift(-1);past=Z.rolling(5).sum();q=pd.DataFrame(dict(c=c.shift(lag),f=f,p=past)).loc['2014-07-15':].iloc[off::h].dropna()
    if mask: q=q[mask(q.index)]
    x=(q.c/q.c.std()).clip(-4,4).values;yy=q.f.values
    if ctl: A=np.c_[q.p,np.ones(len(q))];x=x-A@np.linalg.lstsq(A,x,rcond=None)[0];yy=yy-A@np.linalg.lstsq(A,yy,rcond=None)[0]
    s,e,n=blockerr(q.index,x,yy);k=np.corrcoef(x,yy)[0,1];return dict(link=round(k,3),t=round(s/e,2),weeks=len(q))
O['five starting days']=[run(o) for o in range(5)]
O['without Feb to Jul 2020']=[run(o,mask=lambda i:~((i>='2020-02-01')&(i<'2020-08-01'))) for o in range(5)]
O['2014 to 2019']=[run(o,mask=lambda i:i<'2020-01-01') for o in range(5)];O['2020 on']=[run(o,mask=lambda i:i>='2020-01-01') for o in range(5)]
O['past week taken out']=[run(o,ctl=True) for o in range(5)]
O['hold 10, 21 days']=[run(0,10),run(0,21)];O['one and five more days late']=[run(0,lag=1),run(0,lag=5)]
for nm,sy in(('GLD','GLD'),):
    a=pd.read_parquet(D+'tech1/yahoo.parquet',columns=['date','m','adj']);a=a[(a.m==sy)&(a.adj>0)];a=a.set_index(pd.to_datetime(a.date)).adj;a=a[a.index<END];l=np.log(a).diff();Z=(l/l.rolling(60).std().shift(1)).reindex(ix);O[nm]=[run(o) for o in range(5)]
json.dump(O,open('/home/user/mint/research/round4/info2/out/g_checks.json','w'),indent=1)
for k,v in O.items():
    if k in('GLD',) or isinstance(v,list): print(k,[(d['link'],d['t']) for d in v],v[0]['weeks'])
