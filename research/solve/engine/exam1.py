"""T1 and T2, opened once."""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine'); import json,names
from d1lib import *
E0='/home/user/mint/research/solve/engine/'; F=json.load(open(E0+'FROZEN1.json'))['set']; d=pd.read_parquet(T+'SEALED_countries.parquet'); d=d[d.name.isin(F)]; cs=sorted(d.location.unique()); M=mkt(cs); cs=[c for c in cs if c in M]; d=d[d.location.isin(cs)]
G,K=scaled(d,M,.002,.03875)
f=lambda D:pd.DataFrame({c:D[c].reindex(columns=F).where(D[c].reindex(columns=F).notna().all(axis=1)).mean(axis=1) for c in D})['2005':]
g,k=f(G),f(K); n=g.notna().sum(axis=1); print('countries a month: first %d median %d; ever %d'%(n.iloc[0],n.median(),g.notna().any().sum()))
rep=lambda t,x:print('%-34s %.2f (%.2f)'%(t,sr(x),err(x)))
net=(g-k).mean(axis=1); rep('T1 net, main',net); rep('  doubled cost',(g-2*k).mean(axis=1)); rep('  before cost',g.mean(axis=1)); rep('  net since 2015',net['2015':]); rep('  net 2005-14',net[:'2014']); rep('  before cost since 2015',g.mean(axis=1)['2015':])
K0=f(scaled(d,M,.001,.01875)[1]); rep('  at development costs',(g-K0).mean(axis=1)); rep('   same since 2015',(g-K0).mean(axis=1)['2015':])
s=pd.Series({c:sr(g[c]-k[c]) for c in g if g[c].notna().sum()>100}); print('countries with net above zero %d of %d; median %.2f'%((s>0).sum(),len(s),s.median())); print(s.round(2).sort_values().to_dict())
for j in F: rep('  only '+j,pd.DataFrame({c:G[c][j]-K[c][j] for c in G if j in G[c]}).mean(axis=1)['2005':])
pd.DataFrame(dict(gross=g.mean(axis=1),net=net)).to_csv(E0+'monthly_T1.csv')
# T2 funds
rd=lambda s:(lambda q:q[~q.index.duplicated()])(pd.read_csv(T+'SEALED_style/'+s+'.csv',index_col=0,parse_dates=True).adj)
L={}
for s,(st,b) in names.STYLE.items():
    if st not in('value','quality'): continue
    p=pd.concat([rd(s),rd(b)],axis=1,join='inner').dropna(); r=p.pct_change().dropna(); r=r[(r.abs()<.25).all(axis=1)]; a,m=r.iloc[:,0],r.iloc[:,1]
    a5,m5=a.rolling(5).sum(),m.rolling(5).sum(); be=(a5.rolling(252,min_periods=200).cov(m5)/m5.rolling(252,min_periods=200).var()).shift(2); h=a-be*m-.01/252*be   # five-day sums because home and US closes differ
    me=h.index.to_series().groupby(h.index.to_period('M')).transform('last')==h.index
    w=(.1/252**.5/h.rolling(126,min_periods=100).std()).clip(upper=4); w=w.where(me).ffill().shift(1); be=be.where(me).ffill()
    L[s]=w*h-.0005*(w.diff().abs()*2).fillna(0); L[s]=L[s].dropna()
X=pd.DataFrame(L); X=X[X.notna().sum(axis=1)>=4]; x=X.mean(axis=1); mo=x.resample('ME').sum(); print('T2 from',x.index[0].date(),'funds',X.shape[1]); rep('T2 net of everything, main',mo); rep('  since 2015',mo['2015':])
for st in('value','quality'): c=[s for s in X if names.STYLE[s][0]==st]; rep('  '+st,X[c].mean(axis=1).resample('ME').sum())
for b in sorted({v[1] for v in names.STYLE.values()}):
    c=[s for s in X if names.STYLE[s][1]==b]
    if c: rep('  against '+b,X[c].mean(axis=1).resample('ME').sum().loc[lambda q:q!=0])
x.to_csv(E0+'daily_T2.csv')
