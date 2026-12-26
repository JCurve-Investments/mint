"""Simulator against the known fall of a Brownian account, and against the plan team's figures."""
from sim import *; import time; O={}
M=world(); S=shapes(M)
# Brownian: independent normal days, swing 10%, Sharpe 1 at zero T-bills: median fall by direct simulation of another program
rng=np.random.default_rng(1); X=np.zeros((len(ST),2000,2008),'f4'); X[0]=rng.standard_normal((2000,2008))*.1/365**.5+.1/365; o=go(X,np.zeros((2000,2008),'f4'),np.array([vec(dict(O=1))]),np.zeros(1),-np.ones((2000,9),np.int64),np.zeros((1,9)),2008)[0]; y=X[0].astype(float); print('fall, simulator / plain numpy',np.median(o[:,1]),np.median(fall(y)),' return',np.median(o[:,0]),np.median(cagr(y))); O['planted']=[np.median(o[:,1]),np.median(fall(y)),np.median(o[:,0]),np.median(cagr(y))]
print('risk of each form against MINT',{f:[round(float(S.X[t].q[i].mean()/S.X[t].q[0].mean()),3) for t in(0,1)] for i,f in enumerate(ST[:5])})
NM=['1','2','3','3b','4','5','6','9']; 
for mid,sd in((14.,4.6),(12.,4.7)):
    for mode in('size','same','edge'):
        t=time.time(); r=run(S,[W_[n] for n in NM],mid=mid,sd=sd,mode=mode,B=6000); print(f'\n{mid} {mode} {time.time()-t:.0f}s')
        for n,o in zip(NM,r): q=summ(o); O[f'{mid}|{mode}|{n}']=q; print(f'{NAMES[n]:52s}',' '.join(f'{k} {q[k]:5.1f}' for k in('ret','lo','hi','f5','f5_1in20','ret10','f10','f10_1in5','f10_1in20','pos_years')))
save('s1_simcheck',O)
