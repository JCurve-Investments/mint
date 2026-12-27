import os,sys; os.environ['NUMBA_CACHE_DIR']='/tmp/rv2/nbl'; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/preserve/learn2')
from two import *
import json as _j
lab.ready(); Z=_j.load(open(H2+'/FROZEN2.json')); S=Z['settings']; assert {k:v for k,v in S.items() if k!='dl'}==P1; run=soft2.run
# 1 equality with the limit off
k=0
for b in 'ABC':
    for w in ('none','strong','reversing'):
        for s in range(61000,61015):
            r1,r6,*_=world(b,w,s)
            for r in (r1,r6): a=soft.run(r,**P1); c=run(r,**P1); assert all(np.array_equal(x,y) for x,y in zip(a,c)); k+=1
g=jl0.arr([z for z in jl0.reals()['gold'] if z['date']<='2025-06-30']); assert all(np.array_equal(x,y) for x,y in zip(soft.run(g,252,**P1),run(g,252,**P1))); assert all(np.array_equal(x,y) for x,y in zip(soft.run(R1,**P1),run(R1,**P1))); print('limit off = P1, series',k+2)
# 2 look-ahead: wreck everything from row t on
bad=0; moved=0; rng=np.random.default_rng(5)
for i in range(60):
    r=world('ABC'[i%3],'strong',61100+i)[0]; a=run(r,**S)[1]; t=int(rng.integers(800,6000)); q=[x.copy() for x in r]; m=len(a)-t; q[0][t:]=rng.normal(0,.05,m)*(q[1][t:]>0); q[3][t:]*=3; q[2][t:]*=2
    b_=run(q,**S)[1]; bad+=not np.array_equal(a[:t+2],b_[:t+2]); moved+=not np.array_equal(a,b_)
    q=[x.copy() for x in r]; q[4][t+1:]=rng.random((m-1,5))<.5; q[1][t+1:]=.3; b_=run(q,**S)[1]; bad+=not np.array_equal(a[:t+1],b_[:t+1])
print('look-ahead violations',bad,'of 120; later sizes moved',moved)
# 3 how far may one day move the odds between two sizes?  clip acts on each size against zero
G=soft2.GRID; print('grid',G*100); 
mx=0
for i in range(30):
    r=world('A','strong',61200+i)[0]; q=run(r,**S); mx=max(mx,100*np.abs(np.diff(q[4],axis=0)).max())
print('largest one-day belief move, 30 worlds A strong',mx)
q=run(R1,**S); p=soft.run(R1,**P1); print('real path: P1 jump',100*np.abs(np.diff(p[4],axis=0)).max(),'D',100*np.abs(np.diff(q[4],axis=0)).max(),'cut days',int(((p[1]<1)&(R1[1]>0)).sum()),int(((q[1]<1)&(R1[1]>0)).sum()))
for nm,f in (('P1',p),('D',q)): j=np.unravel_index(np.abs(np.diff(f[4],axis=0)).argmax(),(len(RD)-1,4)); print(nm,'biggest day',RD[j[0]].date(),RD[j[0]+1].date(),L.CONDS[j[1]],np.round(100*f[4][j[0]:j[0]+2,j[1]],2),'row before %',round(100*R1[0][j[0]],2))
