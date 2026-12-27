"""Claim 1, my final form: checked weekly, traded when off by 5 points, 12 (4.7), costs, halving day; ten seeds for the simulation error; pooled Sharpe-like ratio"""
from sim import *
PP=pools(); O={}; ks=np.arange(.05,1.001,.05)
for nm,k in {'14, no jump':dict(mu=14,sd=4.6),'12, halving day':dict(mu=12,sd=4.7,pj=.01),'12, halving, dies 3%':dict(mu=12,sd=4.7,pj=.01,death=.03)}.items():
  for port in('MINT','CORE'):
    Z=[]
    for sd in range(6):
        S=Sim(port,1000,PP=PP,seed=10+sd,**k); C=[S.go(0,x) for x in ks]; o=S.go(1,.1,S.kelly,every=28,band=.05); f=summ(o); r=[f['mid'],f['p5'],f['meanW'],f['fmid'],f['f95'],f['f99'],f['size'],f['stuck']]
        for key in('f95','fmid','f99','avgfall','size'):
            m=match(f,ks,C,key); r+=[f['mid']-m[1]['mid'],f['p5']-m[1]['p5'],f['meanW']-m[1]['meanW']] if m else [np.nan]*3
        a=o[:,0]; b=S.go(0,float(np.interp(f['size'],ks,[summ(c)['size'] for c in C])))[:,0]; r+=[100*(a.mean()-b.mean())/YR]; Z.append(r)
    Z=np.array(Z); m,e=Z.mean(0),Z.std(0,ddof=1)/len(Z)**.5; n=['mid','p5','mean','fmid','f95','f99','size','stuck']+[f'{q}:{w}' for q in('f95','fmid','f99','avgfall','size') for w in('mid','p5','mean')]+['log growth, same size']; O[nm+' '+port]=dict(zip(n,zip(m,e))); print(nm,port,' '.join(f'{a} {b:.2f}({c:.2f})' for a,b,c in zip(n,m,e)),flush=True)
json.dump(O,open(OUT+'a4_final.json','w'),indent=0,default=float)
