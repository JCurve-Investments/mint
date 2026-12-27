from p1 import *
import random
for k in ('FWD-REFINED','MINT one-market','GROWTH'):
    z=[(go(k,days(path(h,3.,26))),h) for h in range(72,24*21)]; m=max(z,key=lambda x:x[0]['nocash']); print(k,'jump 3 flat: most reopened without cash',m[0]['nocash'],'hour',m[1]%24,R.START+timedelta(days=m[1]//24),m[0]['seq'],'worst end',round(min(x[0]['end'] for x in z),3))
g=np.random.default_rng(9)
def noisy(h,J,s,b=None):
    p=np.array(path(h,J,24,20 if b else None,b or 1.)); return (p*np.exp(s*g.standard_normal(len(p)))).tolist()
for nm,s,b in (('swing 1% white',.01,None),('doubles',0.,'x2'),('half back',0.,'half')):
  for J in (2.55,3.):
    r={}
    for k in ('FWD-REFINED','GROWTH','MINT one-market','GROWTH one-market'):
        g=np.random.default_rng(9); q=[go(k,days(noisy(h,J,s,{None:None,'x2':2*J,'half':1+(J-1)/2}[b]))) for h in range(75,24*14,11)]; r[k]=(round(np.mean([x['end'] for x in q]),2),round(min(x['end'] for x in q),2))
    print(nm,J,r)
# below zero still trading
r=R.Account(1e4); 
D=days(path(300,3.,40,5)); w=W['MINT one-market'](D); neg=[x for x in w if float(x['equity'])<0]; print('one-market MINT below zero days',len(neg),'orders on them',sum(int(x['orders']) for x in neg),'first/last',neg[0]['equity'],neg[-1]['equity'],neg[-1]['return'])
w=W['GROWTH one-market'](D); neg=[x for x in w if float(x['equity'])<0]; print('one-market GROWTH below zero days',len(neg),'orders',sum(int(x['orders']) for x in neg))
