"""Gold breaks with T4 sizes against random sizes, both halves; swings equalised on all breaks."""
from lib import *
E=pd.concat([pd.read_pickle(f'/tmp/binfo/e_{k}.pkl') for k in('dev','exam')]).dropna(subset=['dO','y20']); P,r=prices(); sw=(r.rolling(60,min_periods=40).std()).stack().rename('sw').reset_index(); sw.columns=['D','m','sw']; E=E.merge(sw,on=['D','m'],how='left'); rng=np.random.default_rng(5)
def st(g,w): q=w*g/np.std(w*g)*np.std(g); b=np.argsort(-g)[:10]; return 100*(1-np.minimum(q,0).sum()/np.minimum(g,0).sum()),100*q[b].sum()/g[b].sum(),q.mean()-g.mean()
def run(e,n):
    g=(e.y20-4e-4/(e.sw*20**.5)).values; w=np.where(e.dO>0,1.5,.5); o=st(g,w); R=np.array([st(g,rng.permutation(w)) for _ in range(4000)]); print(f'{n:16s} n {len(e)} loss saved {o[0]:5.1f}% (random {R[:,0].mean():.1f}, sd {R[:,0].std():.1f}) ten best kept {o[1]:.0f}% ; random reaches both: {((R[:,0]>=o[0])&(R[:,1]>=min(o[1],90))).mean():.3f}; gain per break {o[2]:+.3f} sd {R[:,2].std():.3f}')
for m in('GC=F','SI=F','HG=F','PL=F','PA=F'):
    e=E[E.m==m]; run(e,m)
e=E[E.m=='GC=F']; run(e[e.D<'2013'],'gold dev'); run(e[e.D>='2013'],'gold exam'); run(e[e.s>0],'gold ups'); print('markets where random does worse than T4 in loss saved:')
n=0;t=0
for m,e in E.groupby('m'):
    g=e.y20.values; w=np.where(e.dO>0,1.5,.5); o=st(g,w)[0]; R=np.mean([st(g,rng.permutation(w))[0]<o for _ in range(500)]); n+=R>.95; t+=1
print(n,'of',t,'above the 95th place of random')
