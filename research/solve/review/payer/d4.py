# reviewer's own single design, rule in PLAN.md note 2. Unconfirmed.
from sim2 import *
r=rec()
for p in(.10,.14):
  for tag,kw in dict(own={},harsh=dict(ff=1,bd=(.9,.9))).items():
    o=[]
    for s in(1,2):
        w=W(p,rec=r,seed=s,ex=(.12,.17,.125),drop=(0.,.10,.10),N=3000,**kw);f=w.size('bg');dr=f[:2]/f[:2].sum();q=w.size('bgdrxyz')
        if w.money(q)>1.01: # cut all money-hungry streams until money is 1
            base=q.copy()
            for c in np.arange(.9,-.01,-.1):
                x=base.copy();x[3:]*=c;lo,hi=.8,1.8
                for _ in range(10):
                    m=(lo+hi)/2;y=x.copy();y[:2]*=m
                    if w.st(y)[0]<w.ref[0]:lo=m
                    else:hi=m
                if w.money(y)<=1.003:break
            q=y
        pay=q[2:];o.append(np.r_[w.vs(q),w.vs(q,dr)])
        print(p,tag,s,'sizes',q.round(3),'money %.2f'%w.money(q),'vs fused',o[-1][:4].round(1),'vs free halves',o[-1][4:].round(1),'payers reward %.2f'%(w.m[2:]@pay/(pay@w.V[2:,2:]@pay)**.5),flush=True)
