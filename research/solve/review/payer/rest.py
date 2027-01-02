from sim2 import *
r=rec()
print('--- halves with hindsight: sizes from one half of the record, histories from the other (10% plan)')
A,B=rec('2015-10-01','2019-12-31'),rec('2020-01-01','2025-06-30')
wa,wb_=W(.10,rec=A,seed=5),W(.10,rec=B,seed=5)
for n,x,y in(('sizes 2015-19, lived in 2020-25',wa,wb_),('sizes 2020-25, lived in 2015-19',wb_,wa)):
    for u in('bg','bgd'):
        q=y.size(u,sizeV=x.V);print(n,u,q[:3].round(3),y.vs(q).round(1),'own sizes',y.size(u)[:3].round(3),flush=True)
del wa,wb_
print('--- bond rule reward (halves equal: fdr), and with no payer pay')
for p in(.10,.14):
    for rew in(.10,.0001):
        w=W(p,rec=r,seed=3,rew=rew);q=W.size(w,'fdr') if rew>.01 else np.array([.16,.16,.2,.45]) if p==.10 else None
        if q is not None: print(p,'bond reward',rew,q.round(3),w.vs(q).round(1),flush=True)
    w=W(p,rec=r,seed=3);q=w.size('fdr');print(p,'bond reward .20',q.round(3),'money',w.money(q).round(2),w.vs(q).round(1),'planned reward of the two payers %.2f'%(w.m[2:4]@q[2:4]/(q[2:4]@w.V[2:4,2:4]@q[2:4])**.5),flush=True)
    w=W(p,rec=r,seed=3,mud=.012);q=w.size('fdr');print(p,'listed fund 1.2',q.round(3),w.vs(q).round(1),flush=True)
