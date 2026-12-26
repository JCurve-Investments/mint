# rough sizing only (2021-2022): (a) deep resting bids, (b) price around extreme funding payments
import pandas as pd,numpy as np,glob,zipfile
D='/home/user/w/data/r2/audit/k5/';X={}
for z in sorted(glob.glob(D+'*.zip')):
  b=zipfile.ZipFile(z);x=pd.read_csv(b.open(b.namelist()[0]),header=None,usecols=range(6),dtype=str);x=x[x[0]!='open_time'].astype(float);X.setdefault(z.split('/')[-1].split('-')[0],[]).append(x)
X={k:pd.concat(v).set_index(0).sort_index() for k,v in X.items()};assert all(v.index.max()<pd.Timestamp('2023-01-01').value/1e6 for v in X.values())
B=X.pop('BTCUSDT')[4];rng=np.random.default_rng(1);cd=sum(len(v) for v in X.values())/288;print('coin-days',round(cd))
R=[]
for c,v in X.items():
  p=v[4].values;lo=v[3].values;t=v.index.values;b=B.reindex(v.index).ffill().values;last=-99
  for x in(.02,.03,.05):
    last=-99;bid=p[:-13]*(1-x);hit=np.flatnonzero(lo[1:-12]<bid*(1-.0005))+1
    for i in hit:
      if i-last<12 or t[i]-t[i-1]!=300000 or t[i+12]-t[i]!=3600000: continue
      last=i;f=p[i-1]*(1-x);R.append((c,x,t[i])+tuple(p[i+h]/f-1-(b[i+h]/b[i]-1 if h else 0) for h in(0,1,3,12)))
r=pd.DataFrame(R,columns='c x t h0 h5 h15 h60'.split());r['d']=pd.to_datetime(r.t,unit='ms').dt.date
g=r[r.x==.05].copy();g['y']=g.d.map(lambda z:z.year);NET=.0025
for n,k in (('all',g),('without LUNA, FTT',g[~g.c.isin(['LUNAUSDT','FTTUSDT'])])):
  for y in('both',2021,2022):
    z=k if y=='both' else k[k.y==y];q=z.groupby('d').h60.mean()-NET;print(n,y,'fills',len(z),'fill days',len(q),'net by day %',round(100*q.mean(),2),'se',round(100*q.std()/len(q)**.5,2),'without best 5 days',round(100*q.sort_values()[:-5].mean(),2),'per fill',round(100*(z.h60.mean()-NET),2))
q=g.groupby('d').h60.apply(lambda s:(.01*(s-NET)).sum());print('1% of money per fill, sum over 8 months %',round(100*q.sum(),1),'worst day %',round(100*q.min(),2),'most fills in a day',g.groupby('d').size().max())
