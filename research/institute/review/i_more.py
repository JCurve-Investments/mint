import pandas as pd,numpy as np,glob,pickle
def interp(f,F,R): i=np.argsort(F);F,R=np.array(F)[i],np.array(R)[i]; return np.interp(f,F,R)
print('only-Bitcoin-smaller against all-smaller, at same typical fall / equal swing, hard worlds')
for b,s in(('train','c3'),('x3','c3'),('x4','c3'),('x5','exam')):
    D=pd.concat([pd.read_pickle(f) for f in glob.glob(f'/tmp/in/{b}_{s}_?.pkl')]); O=[]
    for w,g in D[D.world.str[0]!='o'].groupby('world'):
        A=g.groupby('name').agg(ret=('ret','mean'),fall=('fall','median'),sw=('sw','mean')); K=['T','E1']+[c for c in A.index if c.startswith('E1k')]
        for n in('E1b85','E1b70','E1b55'): O.append((n,A.ret[n]-interp(A.fall[n],A.fall[K],A.ret[K]),A.ret[n]-interp(A.sw[n],A.sw[K],A.ret[K])))
    print(b,pd.DataFrame(O,columns='n fall swing'.split()).groupby('n').agg(['mean','sem']).round(2).values.tolist())
import sys; sys.path.insert(0,'.'); src=open('e_guard.py').read().split("w=np.array([d[0]")[0]; exec(src); w=np.array([d[0] for d in D]); x=np.array([d[2] for d in D]); ir=np.array([d[3] for d in D])
y,_,_,s=both(x); y=s*x-.0007*np.abs(np.diff(np.c_[np.ones(len(x)),s],axis=1)); fall=lambda r:np.array([100*(1-np.exp((lambda c:c-np.maximum.accumulate(c))(np.r_[0,np.cumsum(np.log1p(q))])).min()) for q in r]); ks=np.arange(.2,1.25,.1); 
def score(i): 
    F=[np.median(fall(k*x[i]+ir[i])) for k in ks]; f9=[np.quantile(fall(k*x[i]+ir[i]),.9) for k in ks]; g=fall(y[i]+ir[i]); m=100*365*x[i].mean(); a=100*365*y[i].mean(); return a-np.interp(np.median(g),F,m*ks),a-np.interp(np.quantile(g,.9),f9,m*ks),np.median(g),np.median(fall(x[i]+ir[i]))
print('guard in ten-year bank at the same typical fall, same 1-in-10 fall, falls'); 
for q in sorted(set(w)): print(q,np.round(score(np.flatnonzero(w==q)),2))
rng=np.random.default_rng(1); B=np.array([np.mean([score(rng.choice(np.flatnonzero(w==q),60))[:2] for q in sorted(set(w))],0) for _ in range(40)]); print('six together',B.mean(0),B.std(0))
P=pd.concat([pd.read_pickle(f) for f in glob.glob('/tmp/in/long_?.pkl')]); O=[]
for q,g in P.groupby('world'): O.append(100*(g.J1_x.mean()-g.E1_x.mean()*g.J1_sd.mean()/g.E1_sd.mean()))
d=100*(P.J1_x-P.E1_x*P.J1_sd/P.E1_sd); print('J1 in ten-year worlds, equal swing: pooled',np.round(O,2),'per path',d.mean(),d.sem())
