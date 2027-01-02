"""Design 1, development only: evolve style sets on the 18 opened countries; null population beside it."""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine')
import numpy as np,pandas as pd,json; from d1lib import *
d=pd.read_parquet(T+'dev.parquet'); cs=sorted(d.location.unique()); G,K=scaled(d,mkt(cs),.001,.01875)
names=sorted(LAB.index); H=[cs[0::2],cs[1::2]]; idx=pd.date_range('1990-01-31','2025-06-30',freq='ME')
N={c:(G[c]-K[c]).reindex(index=idx,columns=names) for c in cs}
def cells(N): return [pd.concat([N[c] for c in h]).groupby(level=0).mean()[a:b].fillna(0).values for h in H for a,b in (('1990','2004'),('2005','2025'))]
def mom(C): return [(x.mean(0)*12,np.cov(x.T)*12) for x in C]
def fit(P,S):
    k=P.sum(1); r=np.stack([(P@m)/np.sqrt(np.einsum('ij,jk,ik->i',P,v,P)) for m,v in S]); return r.mean(0)-.5*r.std(0)-.03*k
def evolve(S,seed,pop=300,gens=60,n=153):
    r=np.random.default_rng(seed); P=np.zeros((pop,n))
    for p in P: p[r.choice(n,r.integers(1,13),replace=False)]=1
    for g in range(gens):
        f=fit(P,S); o=np.argsort(-f); E=P[o[:60]]; C=[]
        while len(C)<pop-60:
            a,b=E[r.integers(60)],E[r.integers(60)]; c=np.where(r.random(n)<.5,a,b)
            if r.random()<.7:
                on=np.flatnonzero(c); 
                if len(on)>1 and r.random()<.6: c[r.choice(on)]=0
                if r.random()<.6: c[r.integers(n)]=1
            on=np.flatnonzero(c)
            if len(on)==0: continue
            if len(on)>12: c[r.choice(on,len(on)-12,replace=False)]=0
            C.append(c)
        P=np.vstack([E,C])
    f=fit(P,S); i=f.argmax(); return f[i],P[i]
if __name__=='__main__':
    S=mom(cells(N)); R=sorted([evolve(S,s) for s in range(6)],key=lambda x:-x[0])
    for f,p in R: print(round(f,2),[names[i] for i in np.flatnonzero(p)])
    b=R[0][1]; r=[(b@m)/np.sqrt(b@v@b) for m,v in S]; print('cells (half x before/after 2005) net',np.round(r,2))
    al=fit(np.ones((1,153)),S)[0]+.03*153; print('all 153 styles, no evolution',round(al,2))
    one=fit(np.eye(153),S); o=np.argsort(-one)[:10]; print('best single',[(names[i],round(one[i],2)) for i in o])
    # null: demeaned, redrawn in 12-month blocks, same months for everything
    C=cells(N); Z=[]; r=np.random.default_rng(9)
    for q in range(30):
        W=[]
        for a in (0,1):
            n=len(C[a]); i=((r.integers(0,n,(n//12+1,1))+np.arange(12))%n).ravel()[:n]
            for h in (0,2): W.append((a+h,(C[a+h]-C[a+h].mean(0))[i]))
        W=[x for _,x in sorted(W,key=lambda t:t[0])]; f,p=evolve(mom(W),100+q,gens=40); Z.append(f)
    print('null best fitness: mean %.2f, 95%% %.2f, max %.2f'%(np.mean(Z),np.quantile(Z,.95),max(Z)))
    json.dump(dict(set=[names[i] for i in np.flatnonzero(b)],fitness=R[0][0]),open('/home/user/mint/research/solve/engine/frozen1.json','w'))
