"""Final planning figures and frontier: trend (MINT + 200-day) sized k, crash dollars c always on, rest T-bills. Constant k against a floor checked weekly (band 5 points)."""
import sim as S0, re, inspect, sys
from sim import *
src=open(S0.__file__).read(); a=src.index('@njit(cache=True)\ndef run'); b=src.index('class Sim'); t=src[a:b].replace('def run(e,','def run2(e0,A0,e,').replace('R=t4+k*x-c;','R=t4+k*x+e0[i]+A0[p]/146000-c;').replace('k=k*(1+t4+x)/(1+R)','k=k*(1+t4+x)/(1+R)').replace('sf/(N/4)','sf/(N/4)').replace('cache=True',''); exec(t)
PP=pools(); P,n,n20,base=PP; O={}; cr=np.zeros(4*n); cr[:]=P['FULL+CRASH']['e']-P['MINT+200']['e']      # crash orders on .10, demeaned
def world(mu,sd,T,yrs,paths=1500,pj=.01,death=0.,seed=2,port='MINT+200',LBd=91):
    rng=np.random.default_rng(seed); Bk=int(round(yrs*365/91)); half=rng.random((paths,Bk))<.5; hi=n-91; st=np.where(half,rng.integers(0,hi+1,(paths,Bk)),rng.integers(n20,hi+1,(paths,Bk)))*4; L=rng.normal(mu,sd,paths); return dict(st=st,lm=lam(base,n,n20,L),l0=float(lam(base,n,n20,2.69)),A=rng.normal(.5,.3,paths),T=T,pj=pj,death=death,p=P[port],yrs=Bk*91/365)
def go(w,kind,par,c=0.,every=1,band=.02):
    p=w['p']; return run2(cr*c/.1,w['A']*c/.1,p['e'],p['risk'],p['cost'],p['b'],p['low'],w['st'],364,w['lm'],np.zeros(len(w['lm'])),w['T'],kind,np.array(list(par)+[0.],float),w['pj'],-.5,w['death'],w['l0'],True,every,7,band,1.)
def q(o,y): r=100*np.expm1(o[:,0]/y); return dict(ret=float(np.median(r)),lo=float(np.quantile(r,.05)),hi=float(np.quantile(r,.95)),fall=float(100*np.median(o[:,1])),f80=float(100*np.quantile(o[:,1],.8)),bad=float(100*np.quantile(o[:,1],.95)),loss=float(100*(r<0).mean()))
f=lambda d:' '.join(f'{k} {v:.1f}' for k,v in d.items())
if sys.argv[1]=='plan':
    for nm,k in {'14 (4.6) clean':dict(mu=14,sd=4.6,pj=0.),'12 (4.7) clean':dict(mu=12,sd=4.7,pj=0.),'12, halving day':dict(mu=12,sd=4.7),'12, halving, dies 3%':dict(mu=12,sd=4.7,death=.03),'T-bills and funding 4.3':dict(mu=10.8,sd=4.7,TT=4.3),'same, dies 3%':dict(mu=10.8,sd=4.7,TT=4.3,death=.03)}.items():
        T=k.pop('TT',2.65)
        for port in('MINT','MINT+200'):
            for y in(5.5,10): w=world(T=T,yrs=y,paths=5000,port=port,**k); o=q(go(w,0,(1.,)),w['yrs']); O[f'{nm} {port} {y}']=o; print(nm,port,y,f(o),flush=True)
        w=world(T=T,yrs=5.5,paths=3000,**k); print('   +crash',f(q(go(w,0,(1.,),.1),w['yrs']))); O[nm+' full trend+crash 5.5']=q(go(w,0,(1.,),.1),w['yrs'])
else:
    KS=np.r_[np.arange(.01,.3,.01),np.arange(.3,1.001,.02)]
    for nm,k in {'A: 12, halving day, T-bills 2.65':dict(mu=12,sd=4.7,T=2.65),'B: 12.6 in all, T-bills and funding 4.3':dict(mu=10.8,sd=4.7,T=4.3),'C: as A, trend dies 3%':dict(mu=12,sd=4.7,T=2.65,death=.03)}.items():
      for y in((5.5,10) if nm[0]!='C' else (10,)):
        w=world(yrs=y,**k); rows=[]
        for c in(0,.04,.08,.1):
            for x in KS:
                if .925*x+c<=1.03: rows.append(('const',c,x,0,q(go(w,0,(x,),c),w['yrs'])))
            for L in(.01,.015,.02,.03,.04,.05,.06,.075,.09,.1,.12,.15,.18,.22):
                for m in(3.,6.,10.):
                    if c in(0,.04,.1): rows.append(('floor',c,L,m,q(go(w,1,(L,m),c,28,.05 if L*m>.3 else .1*L*m),w['yrs'])))
        o={}
        for crit in('fall','bad'):
            for z in(1,2,3,5,7.5,10,15,20):
                g={}
                for kd in('const','floor'):
                    e=[r for r in rows if r[0]==kd and r[4][crit]<=z*1.005 and 23*r[1]<=z*1.001]
                    if e: b=max(e,key=lambda r:r[4]['ret']); g[kd]=b
                o[f'{crit} {z}']=g; print(nm,y,crit,z,' | '.join(f"{kd}: {b[4]['ret']:.1f} ({b[4]['lo']:.1f}..{b[4]['hi']:.1f}) c{b[1]} p{b[2]:.3g} m{b[3]:g} fall {b[4]['fall']:.1f}/{b[4]['bad']:.1f}" for kd,b in g.items()),flush=True)
        O[f'{nm}, {y} years']=o
json.dump(O,open(OUT+f'e1_{sys.argv[1]}.json','w'),indent=0,default=float)
