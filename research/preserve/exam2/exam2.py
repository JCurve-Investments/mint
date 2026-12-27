"""HIDDEN BANK 2, study PRESERVE-1. Not to be opened by the coordinator before the candidates are frozen. Paper research.
from exam2 import WORLDS,make; M,x=make(world,h); then playground/rules.py's one2(M,x,version,switches,cache).
Mechanism MECH[h % 4]: use a multiple of 4 histories a world. make(world,h,mech) picks one.
H shocks that set off shocks (hourly, echo of many lengths)      K look-alike days: each next real day follows a day in a similar state
P swing made by the path itself at many time scales + growth that changes slowly      A herd: traders copy one another between three camps
Real days only through gen, cut at 30 June 2025."""
import sys; sys.dont_write_bytecode=True
for _p in('/home/user/mint/research/academy',):
    if _p not in sys.path: sys.path.insert(0,_p)
import zlib,numpy as np,pandas as pd,base,gen
from gen import PRE,DT,LT,S0,W0,CAL,RD,REAL,hR,hH,hL,DROP,a0,finish
from numba import njit
from types import SimpleNamespace as NS
assert RD[-1]<pd.Timestamp('2025-07-01')
SEED=907351846; N=LT-W0; MECH='HKPA'; ln=np.log
SES=np.asarray(pd.date_range(CAL[0]-pd.Timedelta(days=PRE),CAL[-1]).isin(REAL.g.index)); WE=gen.WE; HF=gen.HF
DUP,DDN,HUP,HDN=.225,-.36,.145,-.19                       # native limits by day and by hour (log); planned crashes may go further down
# ================================================= tools
@njit(cache=True)
def ar1(e,phi):
    o=np.empty(len(e)); x=e[0]; s=(1-phi*phi)**.5
    for i in range(len(e)):
        if i: x=phi*x+s*e[i]
        o[i]=x
    return o
def stu(g,nu,n,cap=10.): return np.clip(g.standard_t(nu,n)*((nu-2)/nu)**.5,-cap,cap)
def slow(g,n,*parts):
    """sum of slow waves (half-life in days, weight), unit variance"""
    w=np.array([p[1] for p in parts]); w=w/np.sqrt((w**2).sum()); return sum(q*ar1(g.standard_normal(n),.5**(1/p[0])) for q,p in zip(w,parts))
def fill(g,s,D,nu=4.):
    """hours of a day whose move is D: busy and dull hours, then the law of a walk whose end is given"""
    n=len(D); v=np.exp(.42*ar1(g.standard_normal(24*n),.84)-.09).reshape(n,24); sh=s[:,None]*HF*v; e=sh*stu(g,nu,(n,24),8.); w=sh**2+.8*e**2; w/=w.sum(1)[:,None]; return e+w*(D-e.sum(1))[:,None],sh
# ================================================= H
_JM=float((np.minimum(np.abs(stu(np.random.default_rng(3),3.6,400000,9.)),6.)**2).mean())      # mean push of one shock, so that WT adds up to the number of children
@njit(cache=True)
def _H(u,z,m,k,hf,we,mu,tau,wt,im,part):
    """hourly number of shocks from a rate that every shock lifts; echoes fade over tau hours, together nearly as a power of time"""
    n=len(u); E=np.zeros(len(tau)); r=np.empty(n); s=np.empty(n); ph=1-np.exp(-1/tau); q=0.; f=0.
    for i in range(n):
        lam=mu[i//24]; 
        for j in range(len(tau)): lam+=wt[j]*E[j]
        lam=min(lam,14.); a=lam*hf[i%24]*we[(i//24)%7]; sf=(lam/(6.*mu[i//24]))**.5
        c=0; p=np.exp(-a); F=p; t=u[i]
        while t>F and c<60: c+=1; p*=a/c; F+=p
        x=0.; J=0.
        for l in range(min(c,k.shape[1])): y=k[i,l]*m; x+=y*sf; J+=min(abs(y)/m,6.)**2
        s[i]=m*sf*(.35+1.*a)**.5; e=x+.25*m*z[i]; f=.93*f+e; r[i]=e+im[i//24]/24-part*f*.07
        for j in range(len(tau)): E[j]+=ph[j]*(J/_JM-E[j])
    return r,s
TAU=np.array([4.,30.,200.,1100.]); WT=np.array([.08,.22,.36,.28])*.935/.94
def mH(g,n):
    H=24*n; mu=.02*np.exp(.35*slow(g,n,(400,1.))); im=.0013+.0052*slow(g,n,(10,1.),(50,1.),(200,.45))
    r,s=_H(g.random(H),g.standard_normal(H),.0109*np.exp(g.normal(0,.08)),stu(g,3.6,(H,14),9.),HF*24**.5,WE,mu,TAU,WT,im,.22); return r.reshape(n,24),s.reshape(n,24)
# ================================================= K
_d=hR.sum(1); _a=RD.get_loc(pd.Timestamp('2015-11-20')); _q=np.minimum(np.abs(_d),.2)**2
def _ew(x,h): return pd.Series(x).ewm(halflife=h).mean().values
_F=np.c_[.5*ln(_ew(_q,4)),.5*ln(_ew(_q,40)),np.r_[np.zeros(30),(lambda c:c[30:]-c[:-30])(np.r_[0,np.cumsum(_d)])][:len(_d)]/np.sqrt(30*_ew(_q,40)),np.r_[np.zeros(120),(lambda c:c[120:]-c[:-120])(np.r_[0,np.cumsum(_d)])][:len(_d)]/np.sqrt(120*_ew(_q,40))][_a:-1]; _N=np.arange(_a+1,len(_d))
FW=np.array([1.,1.5,.75,.7])
@njit(cache=True)
def _K(F,D,wd,ok,W,u,n,k,lev):
    """draws the day after a day that looks like today; k nearest, one of them at random"""
    m=len(F); out=np.empty(n,np.int64); sc=np.empty(n); c=np.zeros(n+1); q1=q2=.038**2; L1=.5**(1/4.); L2=.5**(1/40.); dist=np.empty(m)
    for i in range(n):
        a=.5*np.log(q1); b=.5*np.log(q2); s=np.exp(b); z=(c[i]-c[max(i-30,0)])/(s*30**.5); y=(c[i]-c[max(i-120,0)])/(s*120**.5)
        for j in range(m): dist[j]=1e9 if not ok[j] else W[0]*abs(F[j,0]-a)+W[1]*abs(F[j,1]-b)+W[2]*abs(F[j,2]-z)+W[3]*abs(F[j,3]-y)+(.25 if (wd[j]>=5)!=(i%7>=5) else 0.)
        p=np.partition(dist,k)[k]; t=int(u[i,0]*k); g=0
        for j in range(m):
            if dist[j]<=p:
                if g==t: break
                g+=1
        out[i]=j; sc[i]=np.exp(.6*(b-F[j,1])); x=D[j]*sc[i]*lev; c[i+1]=c[i]+x; e=min(abs(x),.2)**2; q1=L1*q1+(1-L1)*e; q2=L2*q2+(1-L2)*e
    return out,sc
def mK(g,n):
    m=len(_F); ok=np.repeat(g.random(m//45+1)<.75,45)[:m]; lev=1.; i,sc=_K(_F,_d[_N],RD[_N].weekday.values,ok,FW,g.random((n,1)),n,30,lev); d=_N[i]; sc=sc[:,None]*np.exp(g.normal(0,.05)); r=hR[d]*sc; o=np.maximum(np.abs(hH[d]*sc),np.abs(hL[d]*sc))*.6+.001; r=r-.0005/24; f=.0014*slow(g,n,(60,1.),(250,1.)); return r+(f/24)[:,None],(hH[d]*sc,hL[d]*sc)
# ================================================= P
@njit(cache=True)
def _P(z,g,s0,hl,w,lv,sh,a):
    n=len(z); D=np.empty(n); s=np.empty(n); q=np.full(len(hl),s0*s0); R=0.; L=.5**(1/hl); J=0.
    for i in range(n):
        v=a*s0*s0
        for j in range(len(hl)): v+=w[j]*q[j]
        x=v**.5*(1+lv*np.tanh(-R/(4*s0)))*sh[i]; s[i]=x; D[i]=g[i]+x*z[i]; e=min(D[i]*D[i],30*s0*s0); R=.93*R+D[i]
        for j in range(len(hl)): q[j]=L[j]*q[j]+(1-L[j])*e
    return D,s
def mP(g,n):
    s0=.0365*np.exp(g.normal(0,.12)); gr=.0016+.0062*slow(g,n,(10,1.),(50,1.),(200,.45)); sh=np.exp(.20*slow(g,n,(600,1.),(100,.8))+.20*g.standard_normal(n)-.03)*WE[np.arange(n)%7]
    D,s=_P(stu(g,4.2,n,9.),gr,s0,np.array([1.,6.,35.,220.]),np.array([.12,.27,.27,.14]),.12,sh,.19); D[1:]-=.05*D[:-1]; return fill(g,s,np.clip(D,DDN,DUP))
# ================================================= A
@njit(cache=True)
def _A(e,n,b,s0):
    """x share of restless traders, y their mood; copying makes both wander and jump between camps"""
    x=.35; y=.1; f=0.; mu=np.empty(n); s=np.empty(n)
    for i in range(n):
        x+=b*(.62*(1-x)-1.25*x)+(2*b*x*(1-x))**.5*e[i,0]; x=min(max(x,.02),.93)
        y+=b*3.6*(.13-y)+b*11.*y*(1-y*y)*x+(2*b*4.2*(1-y*y)*max(x,.1))**.5*e[i,1]; y=min(max(y,-.97),.97)
        f=.93*f+(1-.93**2)**.5*e[i,2]
        s[i]=s0*(.50+.72*x/(1-.72*x)); mu[i]=.0008+.0115*y*(x+.15)+.0034*f
    return mu,s
def mA(g,n):
    s0=.0335*np.exp(g.normal(0,.10)); mu,s=_A(g.standard_normal((n,3)),n,np.exp(g.uniform(ln(.006),ln(.014))),s0); s=s*np.exp(.30*slow(g,n,(3,.8),(15,.8))+.16*slow(g,n,(500,1.))-.05)*WE[np.arange(n)%7]
    D=mu+s*stu(g,4.,n,9.); D[1:]-=.05*D[:-1]; return fill(g,s,np.clip(D,DDN,DUP))
GEN=dict(H=mH,K=mK,P=mP,A=mA)
# ================================================= limits and wicks
@njit(cache=True)
def limits(r,free,hup,hdn,dup,ddn):
    """no hour and no day beyond the limits; what is cut off is spread over other hours and the next eight days"""
    n=len(r); car=0.; 
    for d in range(n):
        if free[d]: continue
        t=r[d].sum(); x=t+car; c=min(max(x,ddn),dup); car=(x-c)*.85+0.; 
        if abs(c-t)>1e-12: r[d]+=(c-t)/24
        for _ in range(8):
            e=0.; k=0
            for h in range(24):
                if r[d,h]>hup: e+=r[d,h]-hup; r[d,h]=hup
                elif r[d,h]<hdn: e+=r[d,h]-hdn; r[d,h]=hdn
                else: k+=1
            if abs(e)<1e-10 or k==0: break
            for h in range(24):
                if hdn<r[d,h]<hup: r[d,h]+=e/k
def wicks(r,sh,u):
    a=r*r; w=1.5*sh*sh+1e-10; hi=.5*(r+np.sqrt(a-w*ln(u[0]+1e-12))); lo=.5*(r-np.sqrt(a-w*ln(u[1]+1e-12))); return hi,lo
# ================================================= gold, bills, funding, crash orders
def goldmove(g,z,rho,n,ses):
    s=.0088*np.exp(.28*slow(g,n,(60,1.),(300,.7))-.04+g.normal(0,.08)); mu=(g.normal(.10,.055)+.16*slow(g,n,(90,1.),(300,.8)))/252; return np.where(ses,mu+s*(rho*np.clip(z,-3.5,3.5)+(1-rho*rho)**.5*stu(g,4.2,n,6.)),0.)
def bills(g):
    k=int(g.integers(2,7)); t=np.r_[0,np.sort(g.choice(np.arange(30,LT-30),k,replace=False)),LT]; v=np.clip(np.cumsum(np.r_[g.uniform(.002,.05),g.normal(0,.013,k+1)]),.0005,.055); return np.interp(np.arange(LT),t,v)/365
def funding(g,D,base):
    c=np.r_[np.zeros(61),np.cumsum(D)]; a=c[61:]-c[31:-30]; b=c[61:]-c[54:-7]; h=_ew(a,6); q=base*np.exp(.35*slow(g,LT,(40,1.),(200,.8))-.06)+.24*np.maximum(h,0)+.12*np.minimum(h,0)+.10*b+.045*ar1(g.standard_normal(LT),.80); return np.clip(q,-.6,1.2)
_o=np.argsort(DROP); _SD=DROP[_o]; _KD=REAL.kd[a0:][_o]; _KM=REAL.km[a0:][_o]
@njit(cache=True)
def drops(c,lo):
    """deepest fall under the top of the last four hours, by day"""
    n=len(lo)//24; o=np.zeros(n)
    for i in range(len(lo)):
        t=c[i]
        for k in range(1,4): t=max(t,c[max(i-k,0)])
        o[i//24]=max(o[i//24],1-np.exp(c[i]+lo[i]-t))
    return o
def income(g,dr,edge):
    """ordinary days: what the real book earned on a day with a fall of about the same depth"""
    i=np.searchsorted(_SD,dr); w=np.where(dr<.03,150,np.where(dr<.08,14,np.where(dr<.15,5,2))); j=np.clip(i+np.rint(g.uniform(-1,1,LT)*w).astype(int),0,len(_SD)-1); kd=_KD[j]; return np.where(kd>0,kd*edge,kd),_KM[j].copy()
STEP=np.array([.07,.11,.16,.22,.30]); SHARE=np.array([.12,.18,.22,.24,.24])
@njit(cache=True)
def ladder(r,lo,hi,a,b,keep,back,win):
    """planned crashes: resting bids under the top of the last hours on the made-up hours a..b; sold when a part of the way back is made, else at the market after `keep` hours. Result by day, worst mark by day"""
    D=len(r)//24; kd=np.zeros(D); km=np.zeros(D); m=len(STEP); st=np.zeros(m); F=np.zeros(m); X=np.zeros(m); age=np.zeros(m); c=np.zeros(b-a+1); val=0.; old=0.; low=0.
    for i in range(a,b):
        j=i-a; p=c[j]; top=p
        for k in range(1,5): top=max(top,c[max(j-k,0)])
        L=p+min(lo[i],r[i],0.); U=p+max(hi[i],r[i],0.); q=p+r[i]; c[j+1]=q; mk=val
        for k in range(m):
            if st[k]==1:
                age[k]+=1
                if U>=X[k]: val+=SHARE[k]*win*(np.exp(X[k]-F[k])-1.003); st[k]=2
                elif age[k]>=keep: y=np.exp(q-F[k])-1.004; val+=SHARE[k]*(y if y<0 else win*y); st[k]=2
                else: mk+=SHARE[k]*(np.exp(L-F[k])-1)
            elif st[k]==0 and L<top+np.log(1-STEP[k]): st[k]=1; F[k]=min(top+np.log(1-STEP[k]),p); X[k]=F[k]+back*(top-F[k]); age[k]=0; mk+=SHARE[k]*(np.exp(L-F[k])-1)
        low=min(low,mk-old)
        if i%24==23 or i==b-1:
            o=val
            for k in range(m):
                if st[k]==1: o+=SHARE[k]*(np.exp(q-F[k])-1)
            kd[i//24]=max(o-old,-.9); km[i//24]=max(min(low,kd[i//24]),-.95); old=o; low=0.
    return kd,km
# ================================================= one history and what the worlds do to it; days count 0..N-1 from the first counted day
class Hist:
    def __init__(s,g,m):
        r,q=GEN[m](g,LT); s.m=m; k=(.036/max(np.sqrt(np.mean(np.minimum(np.abs(r[W0-200:].sum(1)),.2)**2)),.005))**.5; r=r*k; q=(q[0]*k,q[1]*k) if m=='K' else q*k; s.r=r; s.free=np.zeros(LT,bool); limits(s.r,s.free,HUP,HDN,DUP,DDN)
        if m=='K': s.h,s.l=q
        else: s.h,s.l=wicks(s.r,q,g.random((2,LT,24)))
        D=s.r.sum(1); v=np.sqrt(_ew(np.minimum(np.abs(D),.2)**2,8)); s.gold=goldmove(g,D/np.r_[v[0],v[:-1]],g.uniform(.08,.30),LT,SES); s.add=np.zeros(LT); s.bad=None; s.hurt=None; s.mult=1.; s.late=0; s.crash=[]; s.base=.105; s.edge=1.
def dur(g,a,b): return max(int(round(np.exp(g.uniform(ln(a),ln(b))))),1)
def swing(o,a,b,k): A,B=max(W0+a,0),W0+min(b,N); o.r[A:B]*=k; o.h[A:B]*=k; o.l[A:B]*=k
def usual(o,a,b): A,B=max(W0+a,0),W0+min(b,N); return max(np.sqrt(np.mean(np.minimum(np.abs(o.r[A:B].sum(1)),.15)**2)),.008) if B>A else .03
def tilt(o,a,b,x,keep=.5):
    """days a..b move by log x plus `keep` times their own move; each day moves in proportion to its own variance, unevenly"""
    b2=min(b,N); a=max(a,-W0)
    if b2<=a: return b2
    A,B=W0+a,W0+b2; n=b2-a; d=o.r[A:B].sum(1); v=.5*np.convolve(np.pad(np.minimum(d*d,.03),3,'edge'),np.ones(7)/7,'valid')+.5*np.minimum(d*d,.03)+1e-6; v*=o.g.standard_gamma(1.2,n); t=x*n/(b-a)+(keep-1)*d.sum(); y=t*v/v.sum(); lim=max(.10,1.4*abs(t)/n)
    for _ in range(4): z=np.clip(y,-lim,lim); y=z+(t-z.sum())/n
    w=np.abs(o.r[A:B])+1e-5; w/=w.sum(1)[:,None]; o.r[A:B]+=y[:,None]*w; return b2
def rel(o,a,b,z,keep=.5):
    """as tilt, the size given in usual swings of that time"""
    return tilt(o,a,b,z*usual(o,a,b)*max(min(b,N)-a,1)**.5,keep)
def pace(o,a,b,yearly,keep=1.):
    A,B=W0+a,W0+b; o.r[A:B]+=yearly/365/24+(keep-1)*o.r[A:B].mean()
def level(o,a,b,wide):
    """a level that pulls the price back; the level and the strength change at irregular dates"""
    A,B=W0+a,W0+b; d=o.r[A:B].sum(1); o.r[A:B]+=(_level(d-d.mean(),o.g.random((B-A,3)),wide)-d.mean())[:,None]/24
@njit(cache=True)
def _level(d,u,k):
    n=len(d); o=np.empty(n); x=lv=0.; q=.03
    for i in range(n):
        if u[i,0]<1/70.: lv+=2.4*k*(u[i,1]-.5); q=.006*np.exp(2.4*u[i,2])
        y=(x-lv)/k; o[i]=-q*k*(y+.35*y*y*y) if abs(y)<3 else -q*k*y*4; x+=d[i]+o[i]
    return o
@njit(cache=True)
def _answer(d,a,b,u,pf,z):
    """some upward crossings of the 30-day move are followed by a slide after a random wait; later part of it is won back"""
    n=len(d); add=np.zeros(n); c=np.zeros(n+1); was=True; free=a; v=.03**2; j=0
    for i in range(n):
        if i>=a and i<b and i>=free:
            on=c[i]>c[i-30]
            if on and not was and j<len(u):
                q=u[j]; j+=1
                if q[0]<pf:
                    w=int(np.exp(q[1]*np.log(25.))); m=int(np.exp(np.log(2.)+q[2]*np.log(20.))); x=z*(.5+1.2*q[3])*v**.5*30**.5; k=int(np.exp(np.log(8.)+q[4]*np.log(14.)))
                    for t in range(i+w,min(i+w+m,b)): add[t]-=x/m
                    for t in range(i+w+m,min(i+w+m+k,b)): add[t]+=.75*x/k
                    free=i+w+m
            was=on
        x=d[i]+add[i]; c[i+1]=c[i]+x; v=.97*v+.03*min(x*x,.02)
    return add
def trouble(o,d,n,sev=1.):
    """thin and dear markets for some days: some orders late, funding under its level"""
    g=o.g; A=S0+d; B=min(A+n,DT); o.bad=np.zeros(DT,bool) if o.bad is None else o.bad; o.hurt=np.ones(DT) if o.hurt is None else o.hurt; o.bad[A:B]|=g.random(B-A)<.5*sev; o.hurt[A:B]=np.maximum(o.hurt[A:B],1+g.uniform(.5,5,B-A)*sev); o.add[PRE+A:PRE+min(B+15,DT)]-=g.uniform(.05,.35)
def fallsize(g):
    """log size of a one-day fall: mostly 15 to 35%, seldom up to 47%"""
    return ln(1-min(.14+g.gamma(2.2,.060),.47))
def black(o,d,x,back,gold):
    """day d falls by x (log) within some hours, wherever they begin; `back` is the share won back within hours (0 or less: it goes on falling)"""
    g=o.g; D=W0+d; k=dur(g,1,12); h=int(g.integers(0,24)); i=24*D+h; R=o.r.reshape(-1); e=min(i+48,24*LT); R[i:e]*=.6; R[i:i+k]+=(x-R[i:i+k].sum())*g.dirichlet(np.full(k,.8))
    if back>0: m=dur(g,2,9); q=np.arange(i+k,min(i+k+m,24*LT)); R[q]+=-x*back*g.dirichlet(np.full(len(q),1.))
    else:
        z=g.uniform(.2,.5) if g.random()<.35 else 0.                                      # sometimes a short bounce that does not last
        if z: m=dur(g,2,7); q=np.arange(i+k,min(i+k+m,24*LT)); R[q]+=-x*z*g.dirichlet(np.full(len(q),1.)); k+=len(q)
        m=dur(g,8,30); q=np.arange(i+k,min(i+k+m,24*LT)); R[q]+=x*(z+g.uniform(.0,.22))*g.dirichlet(np.full(len(q),.8)) if len(q) else 0.
    j=(i+k-1)//24; o.free[D:min(j+2,LT)]=True; S=o.l.reshape(-1); S[i:i+k]=np.minimum(S[i:i+k],np.minimum(R[i:i+k],0)*1.10); S[i+k:e]=np.maximum(S[i+k:e],-.12); o.h.reshape(-1)[i:e]=np.minimum(o.h.reshape(-1)[i:e],.10); o.crash.append((i,k))
    if gold:
        t=D+int(np.argmax(SES[D:D+7])); 
        if t<LT: o.gold[t]=ln(1-min(.012+g.gamma(2.,.014),.09)); u=np.arange(t+1,min(t+1+dur(g,3,20),LT)); o.gold[u]-=np.where(SES[u],g.uniform(-.001,.005),0)
def aftershock(o,d):
    g=o.g; n=dur(g,15,100); A=W0+d+2; B=min(A+n,LT)
    if B>A: k=1+g.uniform(.4,1.4)*(1+np.arange(B-A)/5.)**-.7; o.r[A:B]*=k[:,None]; o.h[A:B]*=k[:,None]; o.l[A:B]*=k[:,None]
# ================================================= the worlds
P={}
def world(fam): return lambda f:(P.__setitem__(f.__name__,(fam,f)),f)[1]
@world('ordinary')
def ord_1(o,g): pass
@world('ordinary')
def ord_2(o,g): pace(o,0,N,g.normal(.12,.12),.55)
@world('ordinary')
def ord_3(o,g): swing(o,-W0,N,g.uniform(.58,.80)); o.base=.085; o.edge*=.6
@world('ordinary')
def ord_4(o,g): swing(o,-W0,N,g.uniform(1.05,1.22)); pace(o,0,N,g.uniform(-.15,.15),.8); o.base=.14
@world('ordinary')
def ord_5(o,g):
    a=dur(g,150,650); n=dur(g,120,420); tilt(o,0,a,g.uniform(.3,1.2)*a/365,.7); b=tilt(o,a,a+n,-g.uniform(.45,1.25),.6)
    if b<N: tilt(o,b,N,g.uniform(.1,.7)*(N-b)/365,.8)
@world('ordinary')
def ord_6(o,g):
    a=-60
    while a<N: n=dur(g,50,500); swing(o,a,a+n,np.exp(g.uniform(-.40,.22))); rel(o,a,a+n,g.normal(.35,.75),.7); a+=n
    o.base*=g.uniform(.5,1.2); o.edge*=g.uniform(.2,1.)
def start(o,a,back,z=(.9,2.0)):
    """a short rise and its failure"""
    g=o.g; n=dur(g,4,45); x=g.uniform(*z)*usual(o,a,a+n)*n**.5; b=tilt(o,a,a+n,x,.4); m=dur(g,2,60); return tilt(o,b,b+m,-x*g.uniform(*back),.4)
@world('false_starts')
def fal_1(o,g):
    a=dur(g,3,60)
    while a<N-8:
        if g.random()<.22: n=dur(g,40,260); a=rel(o,a,a+n,g.uniform(.6,1.7),.4)
        else: a=start(o,a,(.5,1.15))
        a=rel(o,a,a+dur(g,8,150),g.normal(-.05,.3),.4)
    y=o.r[W0:].mean()*8760; pace(o,0,N,min(g.uniform(.0,.5)-y,0.))
@world('false_starts')
def fal_2(o,g):
    swing(o,-40,N,g.uniform(.45,.80)); a=0
    while a<N-8:
        a=rel(o,a,a+dur(g,40,260),g.normal(-.05,.25),.35)
        for _ in range(int(g.integers(1,4))): a=start(o,a,(.6,1.2)) if a<N-8 else a; a=rel(o,a,a+dur(g,3,40),g.normal(0,.3),.5)
@world('false_starts')
def fal_3(o,g):
    a=dur(g,3,90); p=-g.uniform(.05,.45)
    while a<N-8: a=start(o,a,(.7,1.4)); n=dur(g,10,170); a=tilt(o,a,a+n,p*n/365,.5)
@world('false_starts')
def fal_4(o,g):
    swing(o,0,N,g.uniform(.7,1.05)); pace(o,0,N,g.uniform(.0,.25),.6); D=o.r.sum(1); o.r+=(_answer(D,W0,LT,g.random((300,5)),g.uniform(.45,.75),g.uniform(.6,1.0))/24)[:,None]
@world('false_starts')
def fal_5(o,g):
    d=int(g.integers(250,900)) if g.random()<.7 else 2*N; a=dur(g,3,60)
    while a<min(d,N)-8: a=start(o,a,(.6,1.25)); a=rel(o,a,a+dur(g,6,140),g.normal(-.05,.3),.45)
    if a<N-30: n=dur(g,70,330); a=tilt(o,a,a+n,g.uniform(.5,1.5)*(n/150)**.5,.6); rel(o,a,a+dur(g,15,200),-g.uniform(0,1.2),.6) if a<N else None
@world('false_starts')
def fal_6(o,g): swing(o,0,N,g.uniform(.85,1.12)); level(o,0,N,g.uniform(.12,.38))
HOW=dict(cal_1=(False,0),cal_2=(False,1),cal_3=(True,0),cal_4=(True,1),cal_5=(None,None),cal_6=(None,None))
def calm(o,g,w):
    gold,back=HOW[w]; k=int(g.choice(4,p=(.12,.45,.30,.13))) if w!='cal_6' else int(g.choice(4,p=(.35,.40,.20,.05))); a=dur(g,5,160); spells=max(k,1)+int(g.random()<.45); hit=set(g.choice(spells,k,replace=False).tolist()) if k else set(); o.edge*=g.uniform(.5,1.1)
    for i in range(spells):
        n=dur(g,28,230)
        if a+n>N-12: n=N-12-a
        if n<15: break
        q=g.uniform(.38,.68); swing(o,a,a+n,q); b=rel(o,a,a+n,g.normal(.75,.65),.45); m=min(n,dur(g,12,45)); rel(o,b-m,b,g.normal(.55,.55),.6)
        if i in hit:
            B=(back if back is not None else int(g.random()<.5)); G=gold if gold is not None else g.random()<.5; f=1
            if w=='cal_5': f=int(g.integers(2,5))
            big=int(g.integers(0,f)); d=b
            for j in range(f):
                if d>N-4: break
                x=fallsize(g) if j==big else ln(1-g.uniform(.07,.17)); y=g.uniform(.35,.90) if (B and (j==f-1 or g.random()<.5)) else 0.; black(o,d,x,y,G and (j==big or g.random()<.3)); d+=2+int(min(g.pareto(1.2)*1.5,20))
            trouble(o,b,min(dur(g,2,12)+d-b,N-b-1),g.uniform(.3,1.)); aftershock(o,d-2); e=d
            if e<N-3: m=dur(g,5,120); e=tilt(o,e,e+m,-x*g.uniform(.2,1.1) if B else x*g.uniform(-.25,.55),.7)
        elif g.random()<.5: n=dur(g,20,150); swing(o,b,b+n,g.uniform(1.,1.3)); e=rel(o,b,b+n,g.normal(.6,.9),.8)
        else: e=b
        a=e+dur(g,15,330)
        if a>N-45: break
for _w in HOW: P[_w]=('calm_crash',(lambda w:lambda o,g:calm(o,g,w))(_w))
def plunge(o,g,lo,hi,early=True):
    """a deep fall that begins before or soon after the first counted day"""
    a=int(g.integers(-190,50)); n=dur(g,35,320); x=ln(1-g.uniform(lo,hi)); 
    if a>-60: tilt(o,a-dur(g,30,150),a,g.uniform(0,.5),.8)
    return tilt(o,a,a+n,x,.4),x
def rest(o,g,a):
    if a<N-20: pace(o,a,N,g.uniform(-.25,.05),.9)
@world('recovery')
def rec_1(o,g):
    a,x=plunge(o,g,.45,.75); T=dur(g,300,1000); t=-x*g.uniform(.5,1.1); e=min(a+T,N)
    while a<e: n=min(dur(g,20,220),e-a); a=tilt(o,a,a+n,t*n/T+g.normal(0,.6)*usual(o,a,a+n)*n**.5,.5)
    rest(o,g,a)
@world('recovery')
def rec_2(o,g):
    a,x=plunge(o,g,.40,.70); a=tilt(o,a,a+dur(g,15,170),-x*g.uniform(.6,1.2),.4)
    if g.random()<.4 and a<N-200: a+=dur(g,60,300); y=ln(1-g.uniform(.3,.5)); a=tilt(o,a,a+dur(g,15,120),y,.5) if a<N else a; a=tilt(o,a,a+dur(g,10,150),-y*g.uniform(.6,1.2),.5) if a<N else a
    rest(o,g,a)
@world('recovery')
def rec_3(o,g):
    a,x=plunge(o,g,.40,.60)
    for _ in range(int(g.integers(2,6))):
        if a>N-15: break
        z=g.uniform(.16,.45); a=tilt(o,a,a+dur(g,6,90),z,.4); a=tilt(o,a,a+dur(g,10,140),-z*g.uniform(.7,1.6),.4) if a<N else a
    if a<N-60 and g.random()<.6: a=tilt(o,a,a+dur(g,80,350),g.uniform(.4,1.2),.5)
    rest(o,g,a)
@world('recovery')
def rec_4(o,g):
    a,x=plunge(o,g,.50,.78); n=dur(g,60,360); swing(o,a,a+n,g.uniform(.5,.85)); a=rel(o,a,a+n,g.normal(0,.35),.4)
    if a<N: a=tilt(o,a,a+dur(g,40,400),-x*g.uniform(.45,1.1),.5)
    rest(o,g,a)
@world('recovery')
def rec_5(o,g):
    a,x=plunge(o,g,.40,.65); z=-x*g.uniform(.35,.75); a=tilt(o,a,a+dur(g,12,150),z,.4); a=tilt(o,a,a+dur(g,8,140),-z*g.uniform(.75,1.25),.4); a=tilt(o,a,a+dur(g,20,300),-x*g.uniform(.5,1.1),.5) if a<N else a; rest(o,g,a)
@world('recovery')
def rec_6(o,g):
    a,x=plunge(o,g,.35,.60); z=-x*g.uniform(.45,.95); a=tilt(o,a,a+dur(g,25,280),z,.5)
    if a<N: a=tilt(o,a,a+dur(g,20,300),-z*g.uniform(1.,1.9),.5)
    while a<N-10: a=rel(o,a,a+dur(g,25,300),g.normal(.0,.7),.5)
WORLDS={w:dict(family=v[0]) for w,v in P.items()}
def history(w,h,mech=None):
    m=mech or MECH[h%4]; s=[SEED,zlib.crc32(('second bank '+w).encode()),h,ord(m)]; o=Hist(np.random.default_rng(s),m); g=o.g=np.random.default_rng(s+[77]); o.base=float(np.clip(g.lognormal(ln(.095),.40),.03,.22)); o.edge=float(np.clip(g.lognormal(-.22,.40),.2,1.8)); b0=o.base; P[w][1](o,g)
    limits(o.r,o.free,HUP,HDN,DUP,DDN); R=o.r.reshape(-1); o.h=np.minimum(np.maximum(np.maximum(o.h,o.r),0.),.22); o.l=np.maximum(np.minimum(np.minimum(o.l,o.r),0.),np.minimum(o.r*1.12,-.20)); D=R.reshape(LT,24).sum(1); c=np.r_[0,np.cumsum(R)]; L,U=o.l.ravel(),o.h.ravel()
    o.kd,o.km=income(g,drops(c,L),o.edge); last=-1
    for i,k in sorted(o.crash):
        i0=max(i-6,last,0); b=min(i+k+40,24*LT); q,p=ladder(R,L,U,i0,b,int(g.choice([8,14,24,36],p=(.2,.35,.3,.15))),g.uniform(.2,.5),g.uniform(.3,.7)); z=g.uniform(.35,1.); q*=z; p*=z; d=np.arange(i//24,(b-1)//24+1); z=(q[d]!=0)|(p[d]!=0); o.kd[d[z]]=q[d[z]]; o.km[d[z]]=p[d[z]]; last=b
    o.kd=np.clip(o.kd,-.9,None); o.km=np.minimum(o.km,o.kd); o.ses=SES.copy(); o.g=o.gold; o.hh,o.ll=o.h,o.l; o.ir=bills(g); q=g.standard_normal(LT+1); o.res=o.ir+.007/365+.00074*(q[1:]-.27*q[:-1]); o.glow=np.where(SES,np.maximum(np.minimum(o.g,0)-.0052*g.exponential(.6,LT),-.14),0.)
    f=np.clip(funding(g,np.clip(D,-.3,.3),o.base)+o.add,-1.,1.4); return o,dict(fund=f[PRE:],mult=o.mult,late=o.late,bad=o.bad,ev={},hurt=o.hurt)
def make(world,h,mech=None): o,x=history(world,h,mech); return finish(o,x),x
