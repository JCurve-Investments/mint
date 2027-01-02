# assumptions: one seed, block 180, same draws. D3b (bgd) and fused+disaster (fd)
from sim2 import *;import sys
plan=float(sys.argv[1]);r=rec()
S={'base':{},'halves cut alike':dict(both_scaled=True),'gold 4.5%':dict(gold=.045),'gold 7.5%':dict(gold=.075),'gold keeps points above bills (my blind reading)':dict(conv='excess'),
 'disaster 1.2':dict(mud=.012),'disaster 3':dict(mud=.03),'disaster 4':dict(mud=.04),'joint day inside the plan':dict(jrec=True),'joint day -10%':dict(jd=.10),'storm mild':dict(law='mild'),'storm harsh':dict(law='harsh'),
 'files failures':dict(ff=1),'files failures, 3':dict(ff=1,mud=.03),'files failures, 4':dict(ff=1,mud=.04)}
if plan==.14: S.pop('halves cut alike')
for n,k in S.items():
    w=W(plan,rec=r,seed=3,**k);f=w.size('bg');dr=f[:2]/f[:2].sum();o=[]
    for u in('bg','bgd','fd'):
        q=w.size(u);o.append(u+str(w.vs(q).round(1)))
        if u=='bgd':o.append('w'+str(q[:3].round(2))+' vs free '+str(w.vs(q,dr).round(1)))
    print(plan,n,'mu',w.m[:3].round(3),*o,flush=True)
