"""trains the frozen selector once (bank 1) -> /tmp/in/frozen_<asset>.pkl"""
import sys,pickle; from spec import *; import matrix,runw
from sklearn.ensemble import HistGradientBoostingRegressor as GB
for a in('btc','gold'):
    N=runw.SP(a); K=len(N); iE=N.index('E1'); yr=YR[a]; H=20 if a=='btc' else 14; D=matrix.load(a,1,('Y','X')); T=D['Y'].shape[1]; d=np.arange(5,T-H,11); L=np.log1p(np.clip(D['Y'],-.95,None)); C=np.concatenate([np.zeros((len(L),1,K)),np.cumsum(L,1)],1); G=((C[:,d+H]-C[:,d])*yr/H).reshape(-1,K); X=D['X'][:,d].reshape(-1,D['X'].shape[2]); ix=np.random.default_rng(0).choice(len(X),130000,replace=False)
    pickle.dump([None if i==iE else GB(max_iter=150,learning_rate=.05,max_leaf_nodes=16,min_samples_leaf=400,l2_regularization=50.).fit(X[ix],np.clip(G[ix,i]-G[ix,iE],-8,8)) for i in range(K)],open(f'/tmp/in/frozen_{a}.pkl','wb'))
