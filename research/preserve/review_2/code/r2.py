"""own test 2: forced closings in the engine. flat-ish and moving paths with a jump; loop before, gone after"""
import sys,os,pickle; sys.dont_write_bytecode=True; v=sys.argv[1]; D=f'/tmp/rv2/{v}/research/'; os.environ['NUMBA_CACHE_DIR']='/tmp/rv2/nb_'+v; sys.path[:0]=[D+'academy']
import numpy as np,base,eng
from types import SimpleNamespace as NS
g=np.random.default_rng(4242); R=[]; n=60
for k in range(1500):
    vol=g.choice([0,.003,.01]); r=vol*g.standard_normal(24*n+1); r[0]=0; at=int(g.integers(30,24*30)); J=g.uniform(1.6,5); r[at+1]+=np.log(J); after=g.choice(['stays','back','double']); 
    if after!='stays': r[min(at+1+int(g.integers(2,60)),24*n)]+=-np.log(J) if after=='back' else np.log(2)
    p=100*np.exp(np.cumsum(r)); hi=np.maximum(p[1:],p[:-1])*(1+vol/2); lo=np.minimum(p[1:],p[:-1])*(1-vol/2); z=np.zeros(n)
    M=NS(p=p,H=hi,L=lo,ir=np.full(n,.03/365),fund=np.full(n,.03),kd=z,km=z,sh=z,glow=z); I=NS(wb=np.repeat(g.choice([0,0,.2,.5],n//10),40),vb=np.full(4*n,.04),wg=np.full(n,g.choice([0,.4,.85])),pg=np.ones(n),ses=g.random(n)<.7)
    kw=dict(delay=int(g.choice([6,24,96,197])),k=float(g.choice([.9,1.])),crash=float(g.choice([0,.1])))
    q=[]
    for rf in ((0,) if v=='old' else (0,1,2)):
        L=base.ledger(M,I,refill=bool(rf) if v=='old' else rf,**kw); q+=[L[-1,13],L[-1,0],L[:,0].min(),np.diff(L[:,13]).max()]
    if v=='old': L=base.ledger(M,I,refill=True,**kw); q+=[L[-1,13],L[-1,0],L[:,0].min(),np.diff(L[:,13]).max()]
    R.append((J,after,vol,kw['delay'],*q))
pickle.dump(R,open(f'/tmp/rv2/r2_{v}.pkl','wb'))
