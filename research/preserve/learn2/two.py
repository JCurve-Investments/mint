"""Two books on the same days: Best MINT (what P1 learns on) and version 6's own net Bitcoin book with the factor of its protections. Real rows and worlds A, B, C. P1's code is imported unchanged."""
import sys,os,json,hashlib; sys.dont_write_bytecode=True; os.environ.setdefault('NUMBA_CACHE_DIR','/tmp/pr_learn2')
H2=os.path.dirname(os.path.abspath(__file__)); PL=H2+'/../../playground/learn'; sys.path[:0]=[PL,H2+'/../../academy/learn']
import numpy as np,pandas as pd
from numba import njit
import lab,jl0,soft,soft2,aw,core as C,stream,learner as L
from lab import Y,n,KINDS,yr,below
FZ=json.load(open(PL+'/FROZEN.json')); assert hashlib.sha256(open(PL+'/soft.py','rb').read()).hexdigest()==FZ['soft_sha256']; P1=FZ['P1']; FZ2=H2+'/FROZEN2.json'
@njit(cache=True)
def six(p,on,v,ma,start,fee,cut):
    """version 6's Bitcoin book: size by swing, corrected brake, 200-day halving (cut=1); cut=0 gives Best MINT. returns weight after each close, cost, factor"""
    N=len(p); W=np.zeros(N); c=np.zeros(N); F=np.ones(N); w=0.; e=k=1.; ob=ol=1.
    for i in range(start,N):
        if i>start: e*=1+W[i-1]*(p[i]/p[i-1]-1); k=max(k,e)
        fb=.5 if e<.85*k else 1.; fl=.5 if cut and p[i]<ma[i] else 1.
        t=min(min(.4/(v[i]*365**.5),1.)*fb*fl,.85) if on[i] else 0.
        go=abs(t-w)>.2 or (t==0 and w>0) or (cut and t>0 and (w==0 or (t!=w and (fb!=ob or fl!=ol))))
        x=t if go else w; c[i]=abs(x-w)*(fee+.02*v[i]); W[i]=w=x; ob=fb; ol=fl; F[i]=fb*fl
    return W,c,F
def real():
    """[g1,w1,f,u,c,pc], [g6,w6,...], factor known two closes before, dates"""
    b=json.load(open(jl0.I0+'/data/btc_past.json')); days,grid=stream.btc_books({k:v for k,v in b.items() if k<='2025-06-30T23:00:00Z'}); s=days.index('2016-03-15'); N=grid.shape[1]; marks=[*grid,np.r_[grid[0][1:],grid[0][-1]]]; out=[]
    for cut in (0,1):
        g=np.zeros(N); w=np.zeros(N); Fa=np.zeros(N)
        for h in range(4):
            p=grid[h]; on,_=C.trend('btc',days,p); W,c,F=six(p,on,np.nan_to_num(C.volatility(p),nan=.04),C.mean_last(p,200),s,.0008,cut); Fa+=F/4
            for q in range(4):
                x=W if q>=h else np.r_[0,W[:-1]]; d=p if q>=h else np.r_[p[0],p[:-1]]; g[1:]+=(x*(marks[q+1]-marks[q])/d)[:-1]/4; w[1:]+=x[:-1]/16
            g[1:]-=c[:-1]/4
        out.append((g,w,Fa))
    A=[r for r in jl0.reals()['btc'] if r['date']<='2025-06-30']; r=jl0.arr(A); ix=np.array([days.index(x['date']) for x in A]); assert max(x['date'] for x in A)<='2025-06-30'
    assert np.abs(out[0][0][ix]-r[0]).max()<1e-9 and np.abs(out[0][1][ix]-r[1]).max()<1e-9          # the copy with cut=0 is Best MINT itself
    return r,[out[1][0][ix],out[1][1][ix],*r[2:]],out[1][2][ix-2],pd.DatetimeIndex([x['date'] for x in A])
R1,R6,RF,RD=real(); BT={}
def raw(b,rng):
    if b=='A':
        P=60; g=R6[0]; k=n//P+1; i=(rng.integers(1,len(g)-P,k)[:,None]+np.arange(P)).ravel()[:n]; return [R1[0][i],R1[1][i],R6[0][i],R6[1][i],R1[2][i],R1[3][i],R1[4][i],R1[5][i],RF[i]]
    if b=='B':
        m=n+700; r=aw.swi(rng.random(m),np.clip(rng.standard_t(4,m)/2**.5,-7,7),rng.standard_normal(m),rng.random(m)); p=1000*np.exp(np.cumsum(r)); days=[None]*m; on,_=C.trend('btc',days,p); v=C.volatility(p); q=C.conditions('btc',days,p); c=np.array([q[k] for k in L.CONDS]).T; s=560
    else:
        m=n+1; t=np.clip(rng.standard_t(3,m),-14,14); r,w,v=lab.irregular(rng.random(m),rng.random(m),rng.standard_normal(m),t,rng.random(m),m,np.ones(m)); common=lab.spells(rng.random(m),0,m,.35); c=np.zeros((m,5),bool); c[:,4]=True; sp=lambda a:lab.spells(rng.random(m),0,m,a)
        for k in range(4): own=sp(.35); c[:,k]=np.where(rng.random()<.5,own|(common&sp(.5)),own&~common|(common&sp(.6)))
        on=np.r_[w[1:],w[-1]]>0; p=np.cumprod(1+np.maximum(r,-.95)); s=0; v=np.r_[v[1:],v[-1]]                      # irregular: w[i] earns r[i]; here the weight after close i earns r[i+1]
    ma=C.mean_last(p,200); o=[]
    for cut in (0,1): o.append(six(p,on,v,ma,s,.0008,cut))
    j=np.arange(700 if b=='B' else 3,m); mv=p[j]/p[j-1]-1; z=[]
    for W,ct,F in o: z+=[W[j-1]*mv-ct[j-1],W[j-1]]
    a=[*z,np.full(len(j),.03/365),.0008+.02*v[j-1],c[j-2],c[j-3],o[1][2][j-2]]
    if len(j)<n: k=n-len(j); a=[np.concatenate([x[:k],x]) for x in a]; 
    return a
def cells(c,f): return np.concatenate([c[:,:4]&(f>.75)[:,None],c[:,:4]&(f<=.75)[:,None]],1).astype(float)
def fit(b,k=150):
    rs=[raw(b,np.random.default_rng([18000+i,7])) for i in range(k)]; g,w,f,c,h=[np.concatenate([r[i] for r in rs]) for i in (2,3,4,6,8)]; X=cells(c,h); mu=np.average(X,axis=0,weights=w); g0=g-w*f; be=np.zeros(8)
    for _ in range(5):
        gg=g0+w*((X-mu)@be); A=gg.sum()/(gg**2).sum(); ev=((gg*(1-A*gg))[:,None]*X).sum(0); q=(w*(1-2*A*gg))[:,None]*X; J=q.T@(X-mu); be=be-np.linalg.lstsq(J+1e-9*np.eye(8),ev,rcond=1e-8)[0]
    BT[b]=(mu,be); return be
_f='/tmp/pr_learn2/fit.json'
if os.path.exists(_f): BT.update({k:(np.array(a),np.array(z)) for k,(a,z) in json.load(open(_f)).items()})
else:
    for b in 'ABC': fit(b)
    json.dump({k:(a.tolist(),z.tolist()) for k,(a,z) in BT.items()},open(_f,'w'))
def world(b,w,seed,place='all',pts=None,ci=None,shuffle=False):
    """r1 (Best MINT), r6 (version 6), factor, situation, size by day, day of change, where"""
    rng=np.random.default_rng([seed,lab.ALLK.index(w),dict(A=41,B=42,C=43)[b]]); g1,w1,g6,w6,f,u,c,pc,h=raw(b,rng)
    if b!='C': mu,be=BT[b]; a=(cells(c,h)-mu)@be; g1=g1+w1*a; g6=g6+w6*a
    if shuffle: on=np.flatnonzero((w6>0)&(w1>0)); q=rng.permutation(on); d1=(g1[q]/w1[q]); d6=(g6[q]/w6[q]); g1[on]=d1*w1[on]; g6[on]=d6*w6[on]
    s,ch=lab.schedule(b,w,rng); s=s if pts is None else 0*yr+pts; W=dict(all=lambda k:c[:,k],out=lambda k:c[:,k]&(h>.75),inn=lambda k:c[:,k]&(h<=.75))[place]; ks=[k for k in range(4) if (w6*W(k)).sum()>.08*w6.sum() and (w6*W(k)).sum()<.92*w6.sum()] or [0]; ci=int(rng.choice(ks)) if ci is None else ci
    X=W(ci); inn=w6*X; per=-2/100/365/max(inn.mean(),1e-9); back=inn.sum()/max((w6-inn).sum(),1e-9); d=np.where(X,per,-per*back)*s; g1=g1+w1*d; g6=g6+w6*d
    return [g1,w1,f,u,c,pc],[g6,w6,f,u,c,pc],h,ci,s,ch,X
def room(r6,h,lim):
    """the same rows, situations counted only while the protections leave room (factor known two closes before)"""
    ok=h>lim; pk=np.r_[ok[:1],ok[:-1]]; c=r6[4].copy(); p=r6[5].copy(); c[:,:4]&=ok[:,None]; p[:,:4]&=pk[:,None]; return [*r6[:4],c,p]
floor=lambda m,h:np.maximum(m,np.minimum(1,.25/h))
def lay(r6,m): g,w,f,u=r6[:4]; return aw.follow(m,g,w,f,u)
def rules(r1,r6,h,names=('today','P1','D','L1','L2')):
    o={}
    for k in names:
        if k=='today': q=jl0.run(r1); F=np.stack([np.where(q[2]==2*i,(1-q[5])/.5,0.) for i in range(4)],1); m=q[1]
        elif k in('P1','P1w','D','P1f'): q=soft2.run(r1,nu=4 if k=='P1w' else 0,dl=1 if k=='D' else 30,**P1); F=q[2]; m=floor(q[1],h) if k=='P1f' else q[1]
        else: q=soft2.run(r6 if k in('L1','L1D') else room(r6,h,.75),nu=4 if k=='W' else 0,dl=1 if k=='L1D' else 30,**P1); F=q[2]; m=q[1] if k in('L1','L1D') else floor(q[1],h)
        o[k]=(m,F,q[3])
    return o
def eq(x,ge,a=0,z=None): q=(ge+x)[a:z]; p=ge[a:z]; return 100*Y*(q.mean()/q.std()-p.mean()/p.std())*p.std()
if __name__=='__main__':
    q=lambda x:np.round(x,2); w,f=R6[1],RF; on=w>0; ge=R6[0]-w*R6[2]; print('real v6: points',q(100*365*ge.mean()),'sharpe',q(ge.mean()/ge.std()*365**.5),'held',q(on.mean()),'halved while held',q((f[on]<=.75).mean()),'by situation',q([(f[on&R6[4][:,k]]<=.75).mean() for k in range(4)]))
    import time
    for b in 'ABC':
        t=time.time(); Z=[]
        for s in range(40): r1,r6,h,*_=world(b,'none',18500+s); g,w=r6[:2]; ge=g-w*r6[2]; on=w>0; Z.append([100*365*ge.mean(),ge.mean()/ge.std()*365**.5,on.mean(),(h[on]<=.75).mean(),*[(h[on&r6[4][:,k]]<=.75).mean() for k in range(4)],*[r6[4][on,k].mean() for k in range(4)],100*365*(-.5*ge*(1-ge.sum()/(ge**2).sum()*ge)*r6[4][:,0]).mean()])
        print(b,'points sharpe held halved | halved by situation | share of situation | natural worth stormy',q(np.mean(Z,0)),round((time.time()-t)/40,3),'s a world',BT[b][1].round(4))
