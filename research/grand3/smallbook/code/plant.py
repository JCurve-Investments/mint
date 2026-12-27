"""Positive control on invented bars: a pair whose sweeps to -10% come back must give the planted profit; the loop must not see later data."""
import sys;sys.dont_write_bytecode=True;sys.path.insert(0,'/home/user/w/r/research/grand3/smallbook/code')
from crash_d import *
g=np.random.default_rng(0);n,T=20,6000;c=100*np.exp(np.cumsum(g.normal(0,.0005,(n,T)),1));Z=np.stack([c,c*1.001,c*.999,c,np.full((n,T),1e4)],2).astype('f4');A=Z[:,:,[0,1,2,4]].astype('f8').copy();br=np.zeros(T);br[3000:3300]=.5
for i in range(n): A[i,3050+3*i,2]=c[i,3050+3*i]*.90
cf,cv,cl=prepare(Z);one=np.ones(T);x=run2(Z,A,cf,cv,cl,br,one,1500,T,.08,1.,.005,np.full(T,.10),240,.001,.25,False,0);print('planted sweeps 20, orders filled',len(x),'gross % each',round(100*np.mean(x[:,6]/x[:,2]-1),2))
y=run2(Z,Z[:,:,[0,1,2,4]].astype('f8'),cf,cv,cl,br,one,1500,T,.08,1.,.005,np.full(T,.10),240,.001,.25,False,0);print('no sweeps: fills',len(y))
Z2=Z.copy();Z2[:,3100:]*=1.3;A2=A.copy();A2[:,3100:]*=1.3;cf,cv,cl=prepare(Z2);u=run2(Z2,A2,cf,cv,cl,br,one,1500,T,.08,1.,.005,np.full(T,.10),240,.001,.25,False,0);print('later prices changed: same early fills',np.allclose(x[x[:,0]<3100][:,:5],u[u[:,0]<3100][:,:5]))
