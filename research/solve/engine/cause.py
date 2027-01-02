"""After the exams: why did T1-T3 fail? Description only."""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine'); import exam2,json
from d1lib import *
E0='/home/user/mint/research/solve/engine/'; F=json.load(open(E0+'FROZEN1.json'))['set']
# 1 cost ladder in the sealed countries
d=pd.read_parquet(T+'SEALED_countries.parquet'); d=d[d.name.isin(F)]; cs=sorted(d.location.unique()); M=mkt(cs); d=d[d.location.isin([c for c in cs if c in M])]
f=lambda D:pd.DataFrame({c:D[c].reindex(columns=F).where(D[c].reindex(columns=F).notna().all(axis=1)).mean(axis=1) for c in D})['2005':]
print('sealed: trading a side / fixed a year -> reward all, since 2015')
for s,fx in((0,0),(.0005,.003),(.001,.01),(.001,.01875),(.002,.01875),(.001,.03875),(.002,.03875)):
    G,K=scaled(d,M,s,fx); x=(f(G)-f(K)).mean(axis=1); print('  %.2f%% / %.2f%%: %.2f (%.2f), %.2f (%.2f)'%(100*s,100*fx,sr(x),err(x),sr(x['2015':]),err(x['2015':])))
gr=f(G); x=gr.mean(axis=1); print('book swing a year %.1f%%, before cost %.1f%% a year, charge %.1f%%; mean size per style %.2f'%(100*x.std()*12**.5,1200*x.mean(),1200*f(K).mean(axis=1).mean(),1))
# 2 month end in US Treasuries by period; refunding months
us=exam2.us; L={}
for s in('TLT','IEF'):
    p=pd.read_csv('/tmp/solve_eng/open/'+s+'.csv',index_col=0,parse_dates=True).adj; r=p.pct_change(); z=r-us.reindex(r.index,method='ffill')*r.index.to_series().diff().dt.days/365; v=z.rolling(60,min_periods=40).std().shift(3)
    last=np.flatnonzero(np.diff(r.index.year*12+r.index.month)!=0); last=np.append(last,len(r)-1); e=[i for i in last if i>62]
    L[s]=pd.Series({r.index[i].to_period('M'):(z.values[i-2:i+1].sum()-.0004)/v.values[i-2]/252**.5*.1 for i in e}); w=pd.Series(0.,r.index); [w.__setitem__(slice(r.index[i-2],r.index[i]),1) for i in e]
    print(s,'raw: last three sessions earn %.2f%% a year above bills, all other sessions %.2f%%'%(100*(z*w).sum()/(len(z)/252),100*(z*(1-w)).sum()/(len(z)/252)))
    if s=='TLT': RAW=(z*w-.0002*w.diff().abs().fillna(0))
x=pd.DataFrame(L).mean(axis=1); S=exam2.S
for a,b in(('2002','2007'),('2008','2014'),('2015','2019'),('2020','2025'),('2002','2025')): y=x[a:b]; print('US months ends %s-%s %.2f (%.2f) mean %.3f%%'%(a,b,S(y),err(y,6),100*y.mean()))
q=x.index.month.isin((2,5,8,11)); a,b=x[q],x[~q]; print('months when new 10- and 30-year bonds enter: mean %.3f%% ; others %.3f%% ; difference %.3f (%.3f)'%(100*a.mean(),100*b.mean(),100*(a.mean()-b.mean()),100*(a.var()/len(a)+b.var()/len(b))**.5))
g,Gm=exam2.groups(); ab=g.drop(columns=['us_old']); q=ab.index.month.isin((2,5,8,11)); 
print('link of month-end results with US ones:',ab.corrwith(x).round(2).to_dict()); k=ab.mean(axis=1).dropna(); k=k[k.index>='2008']; print('abroad 2008 on %.2f (%.2f); without Japan %.2f'%(S(k),err(k,6),S(ab.drop(columns='jp').mean(axis=1)['2008':].dropna())))
o=x.reindex(k.index); be=np.cov(k,o)[0,1]/o.var(); print('abroad after removing the US part %.2f'%(S(k-be*o)))
# 1986-2002 by length and from yields 1962 on
y=pd.read_csv('/tmp/third_raw/f_DGS10.csv',index_col=0,parse_dates=True,na_values='.').iloc[:,0].dropna()/100; y=y[:'2025-06-30']; D=(1-(1+y/2)**-20)/y; r=-D.shift()*y.diff()+(y.shift()-us.reindex(y.index,method='ffill'))*y.index.to_series().diff().dt.days/365; v=r.rolling(60,min_periods=40).std().shift(3)
last=np.flatnonzero(np.diff(y.index.year*12+y.index.month)!=0); w=pd.Series({y.index[i].to_period('M'):(r.values[i-2:i+1].sum()-.0004)/v.values[i-2]/252**.5*.1 for i in last if i>62})
for a,b in(('1962','1985'),('1986','2002-07'),('2002-08','2014'),('2015','2025')): print('10-year yield series',a,b,'%.2f (%.2f)'%(S(w[a:b]),err(w[a:b],6)))
x.to_csv(E0+'monthly_US_monthend.csv'); RAW.to_csv(E0+'daily_TLT_monthend.csv')
