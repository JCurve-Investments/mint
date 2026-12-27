"""python3 -B test_repair.py : checks engine.patch against the engine as it was. Under a minute. Real prices are cut at 30 June 2025; nothing in the repository is changed."""
import sys,time; T0=time.time(); sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/mint/research/preserve/repair','/home/user/mint/research/playground','/home/user/exam']
from lib import *
import rules,run,eng,exam,base,pg,pandas as pd
S0=base.S0; F1,C2=dict(F1=1.),dict(C2=5.); n=0
def ok(name,c,note=''):
    global n; n+=1; print('ok  ' if c else 'FAIL',name,note); assert c,name
CALL={}
def spy(*a,**k): CALL['a'],CALL['k']=a,k; return old(*a[:4],**k)
rules.ledger=spy
def four(M,x,v,s,c):
    """the same call through the engine as it was, the academy's switch, the repair, and the repair switched off"""
    rules.one2(M,x,v,s,c); a,k=CALL['a'][:4],CALL['k']; return [f(*a,**k) for f in(old,academy,new,off)]
closed=lambda L: int(L[-1,C['closed']]-L[0,C['closed']])
def fallE(L): e=L[S0:,0]; return 100*(1-(e/np.maximum.accumulate(e)).min())
# 1. real prices
base.calendar(base.RD); run.DT=rules.DT=len(base.RD); X0=dict(mult=1.,late=0,bad=None,ev={},hurt=None); assert base.RD[-1]<pd.Timestamp('2025-07-01'); c={}
for v in '246':
    for nm,s in(('',{}),(' shield',F1|C2)):
        a,b,d,e=four(base.REAL,X0,v,s,c); ok(f'real prices to June 2025, version {v}{nm}: every number the same',np.array_equal(a,d) and np.array_equal(a,e),f'closings {closed(a)}')
        assert np.array_equal(eng._v2(*[getattr(base.REAL,k) for k in('p','H','L')],*[getattr(CALL['a'][1],k) for k in('wb','vb','wg','pg','ses')],*[getattr(base.REAL,k) for k in('ir','fund','kd','km','sh','glow')],tuple(float((eng.P0|{k:z for k,z in CALL['k'].items() if k!='coins'})[k]) for k in eng.KEYS)),
                              ENG_NEW._v2(*[getattr(base.REAL,k) for k in('p','H','L')],*[getattr(CALL['a'][1],k) for k in('wb','vb','wg','pg','ses')],*[getattr(base.REAL,k) for k in('ir','fund','kd','km','sh','glow')],tuple(float((ENG_NEW.P0|{k:z for k,z in CALL['k'].items() if k!='coins'})[k]) for k in ENG_NEW.KEYS)))
print('    (the plain engine eng._v2 gives the same too)')
# 2. made-up histories without a closing
base.calendar(base.CAL); run.DT=rules.DT=len(base.CAL); same=no=0
for w in exam.WORLDS:
    for h in range(5):
        M,x=exam.make(w,h+3000); c={}
        for v in '246':
            a,b,d,e=four(M,x,v,{},c); assert np.array_equal(a,e,equal_nan=True)
            if closed(a)==0: no+=1; same+=np.array_equal(a,d)
ok('made-up exam histories without a closing: every number the same',same==no,f'{same} of {no}')
# 3. the ruined histories
for w,h,L in(('wide_range',2033,(('6',F1|C2),)),('crash_and_failure',2047,(('2',{}),('4',{}),('6',{})))):
    M,x=exam.make(w,h); c={}
    for v,s in L:
        a,b,d,e=four(M,x,v,s,c); q=[(closed(z),round(fallE(z))) for z in(a,b,d)]; ok(f'{w} {h} version {v}: no loop left',np.diff(d[:,C["closed"]]).max()<=1 and q[2][0]<=3 and q[0][0]>30 and (d[:,0]>0).all(),f'closings, fall %: was {q[0]}, academy {q[1]}, repair {q[2]}')
# 4. the smallest path that shows the fault: flat at 100, one jump, flat again
for nm,J,wg,k in(('half gold free',2.6,0.,{}),('gold full: too little cash for the refill',2.6,.85,{}),('jump to five times',5.,0.,{}),('transfer takes 197 hours',2.6,0.,dict(delay=197)),('transfers frozen for ten days',2.6,0.,dict(fa=5*24,fb=15*24))):
    M,I=jump(J,wg=wg,days=40); q=[f(M,I,**k) for f in(old,academy,new)]; ok('one jump, '+nm,closed(q[2])==1 and closed(q[0])>20 and q[2][-1,0]>.97 and abs(q[2][-1,C['q']]+q[2][-1,C['cx']]+q[2][-1,C['ck']])<.03,'closings / end value: '+', '.join(f'{a} {closed(z)} / {z[-1,0]:.3f}' for a,z in zip(('was','academy','repair'),q)))
# 5. random paths: with a flat price after the jump there is one closing, never a second
g=np.random.default_rng(3); worst=0; m=0; ruin=[0,0,0]
for i in range(400):
    M,I=jump(float(g.uniform(2.6,6)),days=60,at=int(g.integers(24,300)),wg=float(g.choice([0,.4,.85])),wb=0.); k=dict(delay=int(g.choice([6,24,96,197])),k=float(g.choice([.9,1.])),crash=float(g.choice([0,.1])))
    q=[f(M,I,**k) for f in(old,academy,new)]; m+=closed(q[2])>0; worst=max(worst,closed(q[2])); ruin=[r+(z[-1,0]<.9) for r,z in zip(ruin,q)]; assert abs(q[2][-1,5:8].sum())<.03*q[2][-1,0]
ok('400 random jumps: at most one closing, hedge back in full at the end',worst==1,f'closed in {m}; lost over 10%: was {ruin[0]}, academy {ruin[1]}, repair {ruin[2]}')
print(n,'checks passed in',round(time.time()-T0),'s'); assert time.time()-T0<120
