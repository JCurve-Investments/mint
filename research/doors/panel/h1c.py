"""description after H1: is the spread of the pool's reward between decades more than chance, and what would a slow reader gain? Seen numbers; not a test that counts"""
from h1 import *
X=returns(); x,pos=reward(X); P,G=pool(x); P=P[P[P.isna()].index[-1]+1:]; r=P.values; m=len(r)//12; B=(r[len(r)-12*m:].reshape(m,12)/r.std()).sum(1)/12**.5      # yearly reward in swings
g=np.random.default_rng(5)
for n in(5,10,20,30):
    k=len(B)//n; f=lambda b:b[len(b)-k*n:].reshape(k,n).mean(1).var(ddof=1); v=f(B); z=np.array([f(g.permutation(B)) for _ in range(20000)]); print(f'{n}-year means: variance {v:.3f}, chance {z.mean():.3f}, p {(z>=v).mean():.3f}; lasting spread {max(v-z.mean(),0)**.5:.2f}; last block {B[-n:].mean():.2f}, the one before {B[-2*n:-n].mean():.2f}')
    for lab,GG in (('no raw materials',G.drop(columns='com').mean(axis=1)),): q=GG.dropna(); q=q[q.index>='1890-01']; u=(q.values/q.std()); mm=len(u)//12; b=u[len(u)-12*mm:].reshape(mm,12).sum(1)/12**.5; k=len(b)//n; v=f(b) if k>1 else np.nan; z=np.array([f(g.permutation(b)) for _ in range(5000)]); print('     ',lab,f'{v:.3f} chance {z.mean():.3f} p {(z>=v).mean():.3f}')
s=pd.DataFrame(x).stack(level=[0,1],future_stack=True).dropna(); sd=s.std(); print('swing of a market\'s monthly reward',round(sd,2),'so divide the three-year figures by',round(sd*12**.5,2),': mean reward of one market',round(s.mean()*12/(sd*12**.5),2))
for K in(36,60,120,240):
    c=np.r_[0,np.cumsum(r/r.std()/12**.5)]; t=np.arange(K,len(r)); n0=6.; b=(n0*.5+(c[t]-c[t-K]))/(n0+K/12); w=np.clip(b/.5,0,2); a=w*r[t]; d=a/a.std()-r[t]/r[t].std(); y=pd.Series(d).groupby(np.arange(len(d))//60).sum(); print(f'reader of {K//12} years: gain {10*(SR(a)-SR(r[t])):+.2f} ({y.std()*len(y)**.5/len(d)*12**.5*10:.2f}) points at 10% swing')
print('years to notice a dead trend at 19 to 1 from the pool: reward all years',round(SR(P),2),'->',round(2*np.log(20)/SR(P)**2,1),'; since 1985',round(SR(P['1985-01':]),2),'->',round(2*np.log(20)/SR(P['1985-01':])**2,1),'; MINT .85 ->',round(2*np.log(20)/.85**2,1))
for f in('gold','btc'):
    b=pd.read_csv(f'/home/user/mint/research/bottle2/base_{f}.csv',index_col=0,parse_dates=True)[:'2025-06-30']; q=(b.e1-b.tb).groupby(b.index.to_period('M')).sum()['2006-01' if f=='gold' else '2015-10':]; j=q.index.intersection(P.index); print(f,'link of monthly reward with the pool',round(q[j].corr(P[j]),2),'n',len(j),'by year',round(q[j].groupby(j.year).sum().corr(P[j].groupby(j.year).sum()),2))
