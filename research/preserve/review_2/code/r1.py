"""own test 1: engine before (git HEAD~2) and after (HEAD), run in separate processes; dumps results"""
import sys,os,pickle,time; sys.dont_write_bytecode=True; t0=time.time(); v=sys.argv[1]; D=f'/tmp/rv2/{v}/research/'; os.environ['NUMBA_CACHE_DIR']='/tmp/rv2/nb_'+v; sys.path[:0]=[D+'playground',D+'academy']
import numpy as np,pandas as pd
import rules,run,base,eng,gen
assert eng.__file__.startswith(D),eng.__file__
OUT={}; C={k:i for i,k in enumerate(eng.COL)}
base.calendar(base.RD); run.DT=rules.DT=len(base.RD); assert base.RD[-1]<pd.Timestamp('2025-07-01')
X0=dict(mult=1.,late=0,bad=None,ev={},hurt=None)
for ver in '23456':
    for nm,s in (('',{}),('F1C2',dict(F1=1.,C2=5.)),('x2',{})):
        x=X0|dict(mult=2.) if nm=='x2' else X0; f=(rules.one2 if ver!='5' else run.one)
        if ver=='5' and nm=='F1C2': continue
        r=f(base.REAL,x,ver,s,{})[0]; OUT['real',ver,nm]=r
I=eng.inputs(base.REAL); OUT['v2']=eng.v2(base.REAL,I).values
I=eng.inputs(base.REAL,True,True); 
for ev in (500,20000): OUT['v2ev',ev]=eng.v2(base.REAL,I,ev=ev,phi=.5,evK=.5).values
# own random walks, no exam code: fat-tailed hours, gold random
from types import SimpleNamespace as NS
g=np.random.default_rng(int(sys.argv[2])); n=200
for k in range(300):
    vol=g.uniform(.004,.02); r=vol*g.standard_t(3,24*n)/3**.5; p=100*np.exp(np.r_[0,np.cumsum(np.clip(r,-.3,.3))]); hi=np.maximum(p[1:],p[:-1])*np.exp(np.abs(g.normal(0,vol/3,24*n))); lo=np.minimum(p[1:],p[:-1])*np.exp(-np.abs(g.normal(0,vol/3,24*n)))
    z=np.zeros(n); M=NS(p=p,H=hi,L=lo,ir=np.full(n,.03/365),fund=g.normal(.05,.1,n),kd=g.normal(0,.001,n),km=z,sh=z,glow=z)
    I=NS(wb=np.repeat(g.choice([0,.2,.5,.85],n),4),vb=np.full(4*n,.04),wg=np.repeat(g.choice([0,.4,.85],n//10),10),pg=np.exp(np.cumsum(g.normal(0,.01,n))),ses=g.random(n)<.7)
    kw=dict(delay=int(g.choice([6,24,96,197])),k=float(g.choice([.9,1.])),crash=float(g.choice([0,.1])),mult=float(g.choice([1,2])))
    if k%4==0: kw|=dict(ev=int(g.integers(100,4000)),phi=float(g.choice([.3,.5,1.])),evK=.3)
    if k%4==1: a=int(g.integers(100,4000)); kw|=dict(fa=a,fb=a+120)
    OUT['rnd',k]=base.ledger(M,I,**kw)
pickle.dump(OUT,open(f'/tmp/rv2/r1_{v}.pkl','wb')); print(v,round(time.time()-t0),'s')
