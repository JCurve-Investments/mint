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
for x,g in r.groupby('x'):
  q=g.groupby('d')[['h0','h5','h15','h60']].mean()
  print('bid -%g%%'%(100*x),'fills',len(g),'days',len(q),'per fill %',(100*g[['h0','h5','h15','h60']].mean()).round(2).tolist(),'by day %',(100*q.mean()).round(2).tolist(),'se',(100*q.std()/len(q)**.5).round(2).tolist(),'worst h60',round(100*g.h60.min(),1),'p5',round(100*g.h60.quantile(.05),1),'big day share',round(g.groupby('d').size().max()/len(g),2))
  yy=g.groupby(pd.to_datetime(g.t,unit='ms').dt.strftime('%Y-%m')).h60.agg(['mean','size']);print('   ',{k:(round(100*a,2),int(n)) for k,(a,n) in yy.iterrows()})
f=pd.read_parquet('/tmp/e8/raw/income/funding.parquet');f=f[f.t<pd.Timestamp('2023-01-01').timestamp()]
E=[]
for c,v in X.items():
  g=f[(f.s==c)&(f.f.abs()>=.001)];p=v[4]
  for t0,ff in zip(g.t*1000,g.f):
    t0=round(t0/3e5)*300000;w=[p.get(t0+k*300000-300000,np.nan) for k in(-12,-1,0,1,2,12)] # price at time t0+k*5min
    bb=[B.get(t0+k*300000-300000,np.nan) for k in(-12,-1,0,1,2,12)]
    if np.isfinite(w+bb).all(): E.append((c,t0,ff)+tuple(np.array(w)/np.array(bb)))
e=pd.DataFrame(E,columns='c t f a60 a5 a0 b5 b10 b60'.split());e['d']=pd.to_datetime(e.t,unit='ms').dt.date
for n,g in (('f>=.1%',e[e.f>=.001]),('f>=.2%',e[e.f>=.002]),('f<=-.1%',e[e.f<=-.001]),('f<=-.3%',e[e.f<=-.003])):
  s=np.sign(g.f);o=pd.DataFrame(dict(fund=g.f.abs(),pre60=-s*(g.a5/g.a60-1),through=-s*(g.b5/g.a5-1),post=s*(g.b60/g.b5-1),through60=-s*(g.b60/g.a5-1)));o['collect']=o.fund+o.through;q=o.groupby(g.d).mean()
  print(n,'n',len(g),'days',len(q),'by day %',(100*q.mean()).round(3).to_dict(),'se',(100*q.std()/len(q)**.5).round(3).to_dict())
