# rough sizing only, 2021-2022 (design period), 20 coins x 8 months: convergence of the contract's premium over spot index
import pandas as pd,numpy as np,glob,io,zipfile,collections
D='/home/user/w/data/r2/audit/prem/'
R=[];days=0
for z in sorted(glob.glob(D+'*.zip')):
  b=zipfile.ZipFile(z);x=pd.read_csv(b.open(b.namelist()[0]),header=None)
  if isinstance(x.iloc[0,0],str): x=x.iloc[1:]
  x=x.astype(float);p=x[4].values;n=len(p);days+=n/288
  if (x[0].max()>=pd.Timestamp('2023-01-01').value/1e6): raise SystemExit('date')
  c=z.split('/')[-1].split('-')[0]
  for th in (.0025,.005,.01):
    for side in (1,-1):
      i=0
      while i<n-2:
        if side*p[i]>th:
          e=i+1;j=e
          while j<n-1 and j-e<288 and side*p[j]>.0005: j+=1
          R.append((c,th,side,x[0][e] if e in x.index else 0,side*(p[e]-p[j]),(j-e)*5/60,max(side*p[e:j+1])-side*p[e]));i=j+1
        else:i+=1
r=pd.DataFrame(R,columns='c th side t g h worst'.split());r['d']=pd.to_datetime(r.t,unit='ms').dt.date
print('coin-days',days)
for k,g in r.groupby(['th','side']):
  dm=g.groupby('d').g.mean();print(k,'n',len(g),'days',len(dm),'gross% mean',round(100*g.g.mean(),3),'by day',round(100*dm.mean(),3),'se',round(100*dm.std()/len(dm)**.5,3),'median h',g.h.median(),'mean h',round(g.h.mean(),1),'share g>.34%',round((g.g>.0034).mean(),2),'worst adverse p95 %',round(100*g.worst.quantile(.95),2))
r['y']=pd.to_datetime(r.t,unit='ms').dt.year
for k,g in r[r.th==.01].groupby(['side','y']):
  q=g.groupby('d').g.mean()-.0034;print('1%',k,'n',len(g),'days',len(q),'net by day %',round(100*q.mean(),2),'se',round(100*q.std()/len(q)**.5,2),'top day share',round(g.groupby('d').size().max()/len(g),2))
