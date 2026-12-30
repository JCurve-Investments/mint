"""how often must a quarter's direction be called right before choosing pays? Real quarters. Up -> hold, sideways -> cash, down -> short; else E1. Wrong calls fall on the other two by their base rate."""
import pickle,numpy as np
tb,tg,P=pickle.load(open('/tmp/in/realmat.pkl','rb')); act={0:'short',1:'cash',2:'hold'}
for n,t in(('Bitcoin',tb),('gold',tg),('49 others',P)):
    t=t.dropna(subset=['E1']); d=t.direction.values; b=np.bincount(d,minlength=3)/len(d); M=np.array([t[act[i]].values for i in range(3)]).T; e=t.E1.mean(); O=[]
    for q in np.linspace(.2,1,81):
        v=0.
        for i in range(3): o=[j for j in range(3) if j!=i]; w=b[o]/b[o].sum(); v+=(M[d==i][:,i]*q+(1-q)*(M[d==i][:,o]*w).sum(1)).sum()
        O.append(v/len(d))
    q=np.linspace(.2,1,81)[np.argmax(np.array(O)>e)]; pi=M.T@np.eye(3)[d]/np.bincount(d,minlength=3)
    print(n,'E1',round(e,1),'always right',round(O[-1],1),'base rates',b.round(2),'commonest guess right',b.max().round(2),'needed share right',round(q,2)); print('   log points a year when action is short/cash/hold (rows) and the quarter is down/sideways/up (columns)',pi.round(0).tolist())
    print('   E1 in down/sideways/up',[round(t.E1[d==i].mean(),0) for i in range(3)])
