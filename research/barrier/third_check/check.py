"""Second person's rebuild of third/: shares 1928-84 and the bond yield-gap rule on the US, own code. Nothing after June 2025."""
import json,numpy as np,pandas as pd
def y(f,k):
    r=json.load(open(f))['chart']['result'][0]; q=r['indicators']['adjclose'][0]['adjclose'] if k else r['indicators']['quote'][0]['close']; s=pd.Series(q,pd.to_datetime(r['timestamp'],unit='s').normalize(),dtype=float).dropna(); return s[~s.index.duplicated()][:'2025-06-30']
fr=lambda n:(lambda d:pd.Series(pd.to_numeric(d.iloc[:,1],errors='coerce').values,pd.to_datetime(d.iloc[:,0])).dropna()/100)(pd.read_csv(f'/tmp/tc/{n}.csv'))
tb=pd.concat([fr('M1329AUSM193NNBR')[:'1933-12-31'],fr('TB3MS')]); S=pd.read_csv('/tmp/tc/sh.csv',parse_dates=[0],index_col=0)[:'2025-06-30']; dy=(S['Dividend']/S['SP500']).replace(0,np.nan).ffill()
c=y('/tmp/tc/gspc.json',0); D=c.index; L=lambda s:s.shift(1).reindex(D.union(s.index)).ffill().reindex(D); t=L(tb).fillna(.02); n=252; r=c.pct_change()+L(dy)/n-t/n
v=(r**2).ewm(halflife=20,min_periods=20).mean()**.5*n**.5; w=(.10/v).clip(upper=1); h=np.zeros(len(w)); a=0.
for i,x in enumerate(w.fillna(0).values):
    if a==0 or abs(x/a-1)>.2: a=x
    h[i]=a
h=pd.Series(h,D); p=h.shift(1)*r-h.diff().abs().shift(1)*5e-4-h.shift(1)*.001/n
def sh(x,a,b,k=n):
    z=x[a:b].dropna(); m=len(z)//k; B=z.values[:m*k].reshape(m,k); q=z.mean()/z.std()*k**.5; g=np.random.default_rng(1); e=np.std([(lambda u:u.mean()/u.std()*k**.5)(B[g.integers(0,m,m)].ravel()) for _ in range(800)]); return '%.2f (%.2f)'%(q,e)
for a,b in(('1928','1984'),('1985','2025'),('2013','2025')): print('shares',a,b,sh(p,a,b))
Y=fr('GS10'); T=tb.reindex(Y.index).ffill(); dur=(1-(1+Y/2)**-20)/Y; b=(Y.shift(1)/12-dur.shift(1)*Y.diff()+.5*80*Y.diff()**2)-T.shift(1)/12; g=((Y-T)>=.01).astype(float)
for lag in(1,2):
    q=g.shift(lag)*b-g.diff().abs().shift(lag)*1e-3
    print('bond rule US, lag',lag,{k:sh(q,*k.split('-'),12) for k in('1957-2025','1957-1984','1985-2012','2013-2025')},'always',sh(b,'1957','2025',12))
f=y('/tmp/tc/ief.json',1); x=f.pct_change()-t.reindex(f.index).ffill()/n; G=g.shift(1); G.index=G.index; G=G.reindex(f.index.union(G.index)).ffill().reindex(f.index)   # signal of month m-1, used during month m (a month average, public at its end)
q=G*x-G.diff().abs()*2e-4
for a,b in(('2002-08','2025'),('2002-08','2012'),('2013','2025')): print('IEF real fund',a,b,'rule',sh(q,a,b),'always',sh(x,a,b),'in %.0f%%'%(100*G[a:b].mean()))
