import sys; sys.path.insert(0,'/home/user/mint/research/playground'); sys.path.insert(0,'/home/user/mint/research/playground/review_b')
from rules import *; import v as mine
P=REAL.p[::24]; T0=2500; g=np.random.default_rng(1)
def H(p,o): 
    o=dict(o); C1=o.pop('C1',0); o.pop('C2',0); v=eng.evol(p); s=np.zeros(len(p)); s[30:]=p[30:]/p[:-30]-1; return book2(p,s,v,fast(p,v,C1),roll(p,200),.4,365.,True,True,False,tup(o))
for k,o in ({'6':{}}|C_|{'C1P':dict(C1=-1.),'F1+S1':dict(F1=1.,E=.5)}).items():
    a=H(P,o); q=P.copy(); q[T0+1:]*=np.exp(np.cumsum(g.normal(0,.05,len(q)-T0-1))); b=H(q,o); print(k,'change of holdings up to day T when the future changes:',np.abs(a[:T0+1]-b[:T0+1]).max(),'smallest holding',a.min().round(3))
a=H(P,{}); b=mine.book(P,30,False,False,.15,True,True)[0]; print('unchanged: mine against rules.py, largest and mean gap',np.abs(a-b).max().round(3),np.abs(a-b).mean().round(4)); a=H(P,dict(F1=1.)); b=mine.book(P,30,True,False,.15,True,True)[0]; print('F1',np.abs(a-b).max().round(3),np.abs(a-b).mean().round(4))
W,_=btc2(NS(p=REAL.p)); w2,_=mine.four(REAL.p[::6]); print('mean of four books, link and mean gap',np.corrcoef(W,w2[:len(W)])[0,1].round(4),np.abs(W-w2[:len(W)]).mean().round(4))
