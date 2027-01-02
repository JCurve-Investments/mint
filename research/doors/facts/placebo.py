"""errors checked another way: each clue moved in time (wrapped) against the same returns, 400 random shifts of at least 120 days; and blocks of 6 months"""
import sys,pickle; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from lib import *
C,T,_=pickle.load(open('/tmp/facts/prem.pkl','rb')); U,u=pickle.load(open('/tmp/facts/pool.pkl','rb')); R=np.random.default_rng(5)
g=Y('GLD').close; C['POOL']=u['2006':]; T['POOL']=g
for n,K in(('F1',['SLV']),('F2',['FXE','FXB','FXY','FXA','FXC','FXF']),('F3',['PHYS','PSLV','CEF','SPPP']),('F4',['LOCAL']),('F5',['POOL']),('1540',['loc 1540.T']),('silver loc',[k for k in C if k.startswith('locS')])):
    F=[frame(C[k],T[k]) for k in K]; A=pd.concat([f.add_suffix(str(i)) for i,f in enumerate(F)],axis=1,sort=True); m=len(A); o=[]; st=lambda A:np.mean([rc(*A[['u%d'%i,'y%d'%i]].dropna().values.T) for i in range(len(F))]); v=st(A); uc=[c for c in A if c[0]=='u']
    for _ in range(400):
        k=int(R.integers(120,m-120)); B=A.copy(); B[uc]=np.roll(A[uc].values,k,0); o.append(st(B))
    o=np.array(o); a=panel(F,n=500,months=6); print(n,f'{v:+.3f}','shifted copies: mean %+.3f spread %.3f share as large %.3f'%(o.mean(),o.std(),np.mean(np.abs(o)>=abs(v))),'| 6-month blocks %.3f'%a[1],flush=True)
