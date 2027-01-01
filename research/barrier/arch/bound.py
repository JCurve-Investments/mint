"""does D-Prod keep its promise? lowest summed return against E1 before switching costs, panel units, all markets"""
from run import *; P,K,S,C,M,F=pickle.load(open('/tmp/arch3.pkl','rb')); TR={m:P[m] for m in P if S[m]=='A'}; L=Learner('d',TR,K,dict(eta=4.,etac=12.)); r=[];c=[]
for D in [P[m] for m in P if S[m]!='C']+list(C.values())+list(M.values()):
    H=L.path(D,T('2016-12-31')); X,HH=specs(D); cw=L.crowd(None).reindex(D.index,method='ffill').shift(1).fillna(0).values; X=np.c_[X,(cw*X).sum(1)]; r.append(np.cumsum(((L.W*X).sum(1)-X[:,0])).min()); c.append(np.cumsum(net(D,H)-X[:,0]).min())
print('limit %.4f | lowest before switching costs %.4f | after %.4f | markets %d'%(np.log(.7)/4,min(r),min(c),len(r)))
