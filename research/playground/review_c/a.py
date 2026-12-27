"""Reviewer: own compact learner (soft use + 80% no worth + change detection) and own world R, against the unchanged learner and the frozen P1."""
import sys,os; sys.dont_write_bytecode=True; os.environ['NUMBA_CACHE_DIR']='/tmp/pg_revc'; H='/home/user/mint/research/playground/learn'; sys.path[:0]=[H,H+'/../../academy/learn']
import numpy as np,pandas as pd,json,math,time
from numba import njit
import jl0,soft
Y=365
@njit(cache=True)
def mine(g,w,u,c,ppy,hz,p0,sp):
    """g excess gain, w weight, u unit cost, c situations of the row (known before). Fine grid; beliefs b = yearly worth of half size at equal risk."""
    n=len(g); K=4; gr=np.arange(-40,41)*.01; pr=1/(1+(gr/sp)**2); pr=pr/pr.sum()*(1-p0); pr[40]+=p0; B=np.zeros((K,81)); m=np.ones(n); F=np.zeros((n,K))
    for k in range(K): B[k]=pr
    G=G2=0.; held=0; q=np.zeros(K); a=np.zeros(K); f=np.zeros(K); use=np.zeros(K)
    for j in range(n):
        for k in range(K):
            F[j,k]=use[k]
            if use[k]!=0 and c[j,k]: m[j]=1-.5*use[k]
        # yesterday's row is learned now, used from tomorrow: size of j knows rows to j-2
        i=j-1
        if i<1: continue
        A=max(G,0.)/G2 if held>=100 else 0.; yrs=(i+1)/ppy
        for k in range(K):
            B[k]=(1-hz/ppy)*B[k]+hz/ppy*pr
            on=c[i,k] and w[i]>0; pv=c[i-1,k] and w[i-1]>0; x=(-.5*g[i] if on else 0.)-(.5*u[i]*abs(w[i]*on-w[i-1]*pv) if w[i]>0 and w[i-1]>0 else 0.)
            if x==0: continue
            e=x-A*x*g[i]; q[k]+=e*e; a[k]+=on
            if held<60 or a[k]<20: continue
            v=q[k]/a[k]; mu=gr*(yrs+100/ppy)/(a[k]+30) if on else gr*0.; l=-(e-mu)**2/2/v; l-=l.max(); B[k]*=np.exp(np.maximum(l,-30.)); B[k]/=B[k].sum()
        if w[i]>0: G+=g[i]; G2+=g[i]**2; held+=1
        if held<100: continue
        A=max(max(G,0.)/G2,.052/math.sqrt(G2/held)); best=0.; use[:]=0.; bk=-1
        for k in range(K):
            if a[k]<20: continue
            E=(B[k]*gr).sum(); full=A*q[k]/yrs; z=min(1.,E/full) if E>0 else -min(.3,-E/full); st=.25 if z>0 else .075
            if abs(z-f[k])>.8*st or z*f[k]<0: f[k]=np.floor(z/st+.5)*st
            U=f[k]*E-.5*f[k]**2*full
            if f[k]!=0 and (bk<0 or U>best): best=U; bk=k
        if bk>=0: use[bk]=f[bk]
    return m,F
@njit(cache=True)
def pay(m,g,w,u):
    x=np.zeros(len(g))
    for j in range(1,len(g)): x[j]=(m[j]-1)*g[j]-(abs(m[j]-m[j-1])*w[j]*u[j] if w[j]>0 and w[j-1]>0 else 0.)
    return x
def spell(r,n,lo,hi,share):
    """on/off spells, gamma lengths"""
    o=np.zeros(n,bool); i=0; s=r.random()<share
    while i<n: L=int(r.gamma(1.5,(lo if s else lo*(1-share)/share)))+1; o[i:i+L]=s; i+=L; s=not s
    return o
KIND=['none','none, sluggish','weak 5','random size','drifting','jumpy','reverses','late 20','late 5']
def world(kind,seed,yrs=20):
    """R: gamma trades, swing = slow wave + jumps, t(4) days, book Sharpe about .8; situations: two overlap, one follows the swing. Worth in points a year of half size"""
    r=np.random.default_rng([90210,KIND.index(kind),seed]); n=yrs*Y; t=np.arange(n)/Y; on=spell(r,n,20,0,.55); h=np.zeros(n); e=r.standard_normal(n); J=r.random(n)<.006
    for i in range(1,n): h[i]=.975*h[i-1]+.06*e[i]+.5*J[i]
    v=.028*np.exp(h-h.mean()); w=np.where(on,np.minimum(.4/(v*Y**.5),.85),0.); z=np.clip(r.standard_t(4,n)/2**.5,-9,9)
    if kind=='none, sluggish': # results persist: each trade has its own drift
        id_=np.cumsum(np.diff(np.r_[0,on.astype(int)])==1); z=z+r.normal(0,.12,id_.max()+1)[id_]
    c=np.zeros((n,5),bool); c[:,4]=1; c[:,0]=np.r_[False,(h>np.median(h))[:-1]]; c[:,1]=spell(r,n,9,0,.3); c[:,2]=spell(r,n,25,0,.4); c[:,3]=np.where(r.random()<.5,c[:,2]&spell(r,n,30,0,.7)|spell(r,n,30,0,.15),spell(r,n,40,0,.35))
    g=w*v*z; risk=(w*v).mean(); g=g+on*(w*v)**2*.8/((w*v)**2)[on].mean()**.5/Y**.5*(1/on.mean())**.5; u=.0008+.02*v; k=int(r.integers(0,4)); ch=None
    if kind.startswith('none'): b=0*t
    elif kind=='weak 5': b=0*t+5
    elif kind=='random size': b=0*t+r.exponential(8)*r.choice([1,1,1,-1])
    elif kind=='drifting': b=np.cumsum(r.normal(0,4/Y**.5,n)); b=b-b[0]+r.normal(4,4)     # a small move every day, 4 points a year
    elif kind=='jumpy': q=np.cumsum(r.random(n)<1/(1.25*Y)); b=r.normal(3,7,q.max()+1)[q]      # new size every 15 months
    elif kind=='reverses': s=r.uniform(8,25); ch=r.uniform(4,14); b=np.where(t<ch,s,-s)
    else: s=float(kind.split()[1]); b=np.where(t<9,0.,s)
    q=w*c[:,k]; g=g+w*np.where(c[:,k],-1,q.sum()/(w-q).sum())*2*b/100/Y/q.mean()
    f=np.full(n,.03/Y); dw=np.where((w>0)!=(np.r_[0,w[:-1]]>0),np.abs(np.diff(np.r_[0,w])),0); g=g-dw*u
    return [g+w*f,w,f,u,c,np.r_[c[:1],c[:-1]]],k,b,ch
P1=json.load(open(H+'/FROZEN.json'))['P1']
def eq(x,g,a=0,z=None): q=(g+x)[a:z]; p=g[a:z]; return 100*Y*(q.mean()/q.std()-p.mean()/p.std())*p.std()
def look(k,F): return F[:,k]
def notice(F,a):
    lo=np.convolve((F[a:]<.249).astype(int),np.ones(120,int),'valid'); i=np.flatnonzero(lo==120); return i[0]/Y*12 if len(i) else 999
def three(r,k):
    g=r[0]-r[1]*r[2]; o={}; a=jl0.run(r); o['today']=(a[0],np.where(a[2]==2*k,(1-a[5])/.5,0.),a[3]); b=soft.run(r,**P1); o['P1']=(b[0],b[2][:,k],b[3]); m,F=mine(g,r[1],r[3],r[4],365.,1/20,.8,.02); o['mine']=(pay(m,g,r[1],r[3]),F[:,k],np.zeros((0,3))); return g,o
if __name__=='__main__':
    # look-ahead test of the frozen P1 and of mine
    L=[]
    for q in range(60):
        r,k,b,_=world('random size',q); r2=[x.copy() for x in r]; T=2000+70*q; r2[0][T:]=r2[0][T:]*-3-.2*(r[1][T:]>0); z=np.flatnonzero(soft.run(r,**P1)[1]!=soft.run(r2,**P1)[1]); L.append(z[0]-T if len(z) else 9999)
    print('look-ahead P1, 60 cuts: earliest size that moves, rows after the changed row',min(L))
    R=[]; n=int(sys.argv[1]); t0=time.time()
    for kd in KIND:
        for s in range(n*(2 if kd.startswith('none') else 1)):
            r,k,b,ch=world(kd,s); g,o=three(r,k); wr=lambda ev:any(e[2]==3 and not((int(e[1])==2*k and b[int(e[0])]>0) or (int(e[1])==2*k+1 and b[int(e[0])]<0)) for e in ev)
            for nm,(x,F,ev) in o.items():
                d=dict(kind=kd,seed=s,rule=nm,sharpe=g.mean()/g.std()*Y**.5,money=eq(x,g),on10=F[3649]>=.249,wrong=wr(ev),right=any(e[2]==3 and int(e[1])==2*k and b[int(e[0])]>0 for e in ev),notice=np.nan,had=np.nan,m3=np.nan,on12=np.nan,p12=np.nan,plain3=np.nan)
                if ch: a=int(ch*Y); d['had']=float(F[a]>=.249); d['notice']=notice(F,a) if d['had'] else np.nan
                if kd.startswith('late') or kd=='none': a=9*Y; d['m3']=eq(x,g,a,a+3*Y); d['on12']=float(F[12*Y-1]>=.249); d['p12']=float(any(e[2]==3 and e[0]<12*Y and e[0]>=a for e in ev))
                R.append(d)
    D=pd.DataFrame(R); D.to_pickle('/tmp/pg_revc_a.pkl'); pd.set_option('display.width',220); print(round(time.time()-t0),'s')
    T=D.groupby(['kind','rule'],sort=False).agg(n=('seed','size'),sharpe=('sharpe','mean'),money=('money','mean'),se=('money','sem'),on10=('on10','mean'),wrong=('wrong','mean'),right=('right','mean'),had=('had','mean'),notice=('notice','median'),m3=('m3','mean'),sd3=('m3','std'),on12=('on12','mean'),p12=('p12','mean')); print(T.round(3).to_string())
    P=D.pivot(index=['kind','seed'],columns='rule',values='money'); q=(P.P1-P.today).groupby('kind',sort=False).agg(['mean','sem']).round(2); q[['mine_less_today','se2']]=(P.mine-P.today).groupby('kind',sort=False).agg(['mean','sem']).round(2); print(q); P=D.dropna(subset=['m3']).pivot(index=['kind','seed'],columns='rule',values='m3'); print('3 years, P1 less today',(P.P1-P.today).groupby('kind').agg(['mean','std'])); T.round(4).to_csv('a.csv')
