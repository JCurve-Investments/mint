import pandas as pd,numpy as np,glob
D=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob('/tmp/in/x5_exam_*.pkl'))]); print(D.shape,D.world.unique(),D.name.unique(),D.groupby(['world','name']).size().unique())
def interp(f,F,R):
    F=np.array(F);R=np.array(R);i=np.argsort(F);F,R=F[i],R[i]
    return np.interp(f,F,R) if f<=F[-1] else R[-1]+(f-F[-1])*(R[-1]-R[-2])/(F[-1]-F[-2])
rows=[]
for stat in('med','mean','pair'):
  for w,g in D.groupby('world'):
    P=g.pivot(index='h',columns='name',values=['ret','fall','sw','f90'] if 'f90' in g else ['ret','fall','sw'])
    for m in('fall','sw'):
      agg=(P[m].median() if stat=='med' and m=='fall' else P[m].mean()); R=P['ret'].mean()
      for riv in 'kbg':
        K=[c for c in R.index if c=='E1' or c.startswith('E1'+riv)]+(['T'] if riv=='k' else [])
        for n in('J1','J2','gb','portD','half'):
          if stat=='pair':
            if m!='fall' or riv!='k': continue
            d=np.mean([P['ret'][n][h]-interp(P[m][n][h],P[m][K].loc[h].values,P['ret'][K].loc[h].values) for h in P.index]); 
          else: d=R[n]-interp(agg[n],agg[K].values,R[K].values)
          rows.append((stat,w,m,riv,n,d))
T=pd.DataFrame(rows,columns='stat world m riv name d'.split()); T['kind']=np.where(T.world.str[0]=='o','ord','hard')
G=T.groupby(['kind','stat','m','riv','name']).d.agg(['mean','sem','count']).round(3)
pd.set_option('display.max_rows',500); print(G.unstack('name').to_string())
A=D[D.name.isin(['E1','J1','J2','gb','portD'])].assign(kind=np.where(D[D.name.isin(['E1','J1','J2','gb','portD'])].world.str[0]=='o','ord','hard')).groupby(['kind','name'])[['ret','fall','sw','sharpe','cost']].mean().round(3); print(A)
X=T[(T.stat=='med')&(T.m=='fall')&(T.name=='J1')].pivot(index='world',columns='riv',values='d').round(2); print(X.to_string())
print('--- E1 with only Bitcoin smaller against all smaller, same typical fall'); 
Z=[]
for w,g in D.groupby('world'):
    A=g.groupby('name').agg(ret=('ret','mean'),fall=('fall','median'),sw=('sw','mean')); K=[c for c in A.index if c in('E1','T') or c.startswith('E1k')]
    for n in('E1b85','E1b70','E1b55','E1g85','E1g55'): Z.append((w[0],n,A.ret[n]-interp(A.fall[n],A.fall[K],A.ret[K]),A.ret[n]-interp(A.sw[n],A.sw[K],A.ret[K])))
Z=pd.DataFrame(Z,columns='k n fall sw'.split()); print(Z.groupby(['k','n']).agg(['mean','sem']).round(2))
for r in 'kbg':
    for m in range(3):
        q=[]
        for w,g in D[D.world.str[0]=='f'].groupby('world'):
            g=g[g.h%3==m]; A=g.groupby('name').agg(ret=('ret','mean'),fall=('fall','median')); K=['E1']+[c for c in A.index if c.startswith('E1'+r)]+(['T'] if r=='k' else []); 
            if r=='k': t=D[(D.world==w)&(D.name=='T')&(D.h%3==m)].ret.mean(); A.loc['T','ret']=t
            q.append(A.ret['J1']-interp(A.fall['J1'],A.fall[K],A.ret[K]))
        print('J1 rival',r,'mechanism',m,round(np.mean(q),2),round(np.std(q)/5.1,2))
