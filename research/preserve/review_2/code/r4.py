import sys,os; sys.dont_write_bytecode=True; D='/tmp/rv2/new/research/'; os.environ['NUMBA_CACHE_DIR']='/tmp/rv2/nb_new'; sys.path[:0]=[D+'academy']
import numpy as np,base,eng
from types import SimpleNamespace as NS
def mk(p,n): z=np.zeros(n); return NS(p=p,H=np.maximum(p[1:],p[:-1]),L=np.minimum(p[1:],p[:-1]),ir=z,fund=z,kd=z,km=z,sh=z,glow=z),NS(wb=np.zeros(4*n),vb=np.full(4*n,.04),wg=z,pg=np.ones(n),ses=np.ones(n,bool))
n=40; C={k:i for i,k in enumerate(eng.COL)}
for J in (2.4,2.6):
    p=np.full(24*n+1,100.); p[131:]=100*J; L=base.ledger(*mk(p,n)); print(J,'closings',L[-1,C['closed']],'loss %',round(100*(1-L[-1,0]),3),'cost column %',round(100*L[-1,C['cost']],3))
p=np.full(24*n+1,100.); p[131:134]=400; L=base.ledger(*mk(p,n)); print('below zero: value by day',np.round(L[[5,6,10,20,40],0],3),'orders turned over by day',np.round(L[[6,10,20,40],C['turnb']],2),'closings',L[-1,C['closed']])
# threshold in the engine
lo,hi=1.5,3.
for _ in range(30):
    m=(lo+hi)/2; p=np.full(24*n+1,100.); p[131:]=100*m; lo,hi=(lo,m) if base.ledger(*mk(p,n))[-1,C['closed']]>0 else (m,hi)
print('engine closes from',round(hi,4))
# largest hourly run-ups on the real past
base.calendar(base.RD); p=base.REAL.p; H=base.REAL.H; print({h:round(float(max(H[i:i+h].max()/p[i] for i in range(len(H)-h))),2) for h in (1,24,120)})
