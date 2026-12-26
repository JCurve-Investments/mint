"""Own forecast simulator: my block draw and compounding on the engine's past daily returns. Tests: is belief uncertainty used once; do quantiles, worst year, all-years-up and the frontier follow."""
import sys; sys.path.insert(0,'/home/user/mint/research/round4/final/code'); sys.dont_write_bytecode=True
from eng import *
M=world(); Im,Il,Ie=inputs(M),inputs(M,True),inputs(M,True,True)
r1=record(M,Im)[0].values; F={'1':r1,'5':ret(v2(M,Il,crash=0)).values,'6':ret(v2(M,Ie,crash=0)).values}; risk={'1':Im.risk,'5':Il.risk,'6':Ie.risk}
kd=.1*M.kd; w20=(DAYS>=T(A))&(DAYS<=T(Z)); w15=(DAYS>=T(LG))&(DAYS<=T(Z))
def sim(c,size=1.,crash=1.,mid=14.,sd=5.8,csd=1.,N=2008,B=4000,seed=5):
    g=np.random.default_rng(seed); G=[];W=[];Fl=[]
    for win in(w15,w20):
        ir=M.ir[win]; x=F[c][win]-ir; x0=F['1'][win]-ir; q,q0=risk[c][win],risk['1'][win]; n=len(x); k=kd[win]; k=np.where(DAYS[win]>=T(A),k,0.); on=DAYS[win]>=T(A); kk=np.where(on,k-k[on].mean(),0.)
        m=mid+sd*g.standard_normal(B//2); s0=((1+m/100)); mu0=(np.log(s0)+x0.var()*365/2)/365-ir.mean()           # wanted compound growth -> arithmetic excess, once
        mu=mu0[:,None]*q.mean()/q0.mean(); z=x-x.mean()*q/q.mean(); ks=np.maximum(g.uniform(0,1,B//2),0)*csd+.5*(1-csd)
        ch=np.maximum(.5+.36*g.standard_normal(B//2)*csd,0) if c!='1' else np.zeros(B//2); useK=crash if c!='1' else 0.
        ix=((g.integers(0,n,(B//2,N//91+1))[...,None]+np.arange(91))%n).reshape(B//2,-1)[:,:N]
        y=ir[ix]+size*(z[ix]+mu*(q/q.mean())[ix]+ch[:,None]/36500)+useK*(kk[ix]+ks[:,None]/36500)
        e=np.cumprod(1+y,1); G.append(100*(e[:,-1]**(365/N)-1)); Fl.append(100*(1-e/np.maximum(np.maximum.accumulate(e,1),1)).max(1))
        yr=np.stack([np.prod(1+y[:,365*j:365*j+365],1)-1 for j in range(5)],1)*100; W.append(yr)
    return np.concatenate(G),np.concatenate(Fl),np.concatenate(W)
q=np.quantile
for c in('1','5','6'):
    for lab,k in(('as planned',{}),('belief fixed, luck only',dict(sd=0.,csd=0.))):
        G,f,W=sim(c,**k); print(c,lab,'10/50/90',[round(v,1) for v in q(G,[.1,.5,.9])],'5/95',[round(v,1) for v in q(G,[.05,.95])],'sd',round(G.std(),2),'loss',round(100*(G<0).mean(),1),'fall 50/90/95',[round(v,1) for v in q(f,[.5,.9,.95])],'worst year of 5: middle, 1 in 10',round(np.median(W.min(1)),1),round(q(W.min(1),.1),1),'all up',round(100*(W>0).all(1).mean(),1),'30&1:',int(((G>=30)&(f<=1)).sum()),flush=True)
sz=np.arange(.04,1.01,.08)
for lab,cr in(('crash in proportion',None),('crash full',1.)):
    o=[sim('6',size=s,crash=s if cr is None else cr,B=2000) for s in sz]; g=[np.median(a[0]) for a in o]
    for nm,p in(('typical',.5),('1 in 20',.95)): f=[q(a[1],p) for a in o]; print('frontier',lab,nm,[round(float(np.interp(t,f,g)),1) if t>=f[0] else None for t in(1,2,3,5,7.5,10)],flush=True)
