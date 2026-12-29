"""HIDDEN BANK 4, study FUSION-1. Not to be opened by the coordinator before the candidates are frozen. Paper research.
from exam4 import WORLDS,make; M,x=make(world,h); then preserve/rules2.py's one3(M,x,version,switches,cache).
Mechanism MECH[h % 3]: use a multiple of 3 histories a world. make(world,h,mech) picks one.
S splitting tree: the whole span is cut again and again, swing and move are shared out       N news stories, each spreading at its own speed and starting a dispute
T traders with thresholds, followers and contrarians, who work their orders slowly.          Real data only through gen, cut at 30 June 2025.
A planned phase lasts 5 to 400 days (even on the log scale); its move lies over all its days by a smooth random profile that is neutral on average."""
import sys; sys.dont_write_bytecode=True
for _p in('/home/user/mint/research/academy',):
    if _p not in sys.path: sys.path.insert(0,_p)
import zlib,numpy as np,pandas as pd,base,gen
from gen import PRE,DT,LT,S0,W0,CAL,RD,REAL,DROP,a0,finish
from numba import njit
assert RD[-1]<pd.Timestamp('2025-07-01')
SEED=1958264107; N=LT-W0; MECH='SNT'; ln=np.log
SES=np.asarray(pd.date_range(CAL[0]-pd.Timedelta(days=PRE),CAL[-1]).isin(REAL.g.index)); WE=gen.WE; HF=gen.HF; WD=np.arange(LT)%7
DUP,DDN,HUP,HDN=.225,-.40,.145,-.19                       # native limits by day and by hour (log); planned events may go further
# ================================================= tools
@njit(cache=True)
def ar1(e,phi):
    o=np.empty(len(e)); x=e[0]; s=(1-phi*phi)**.5
    for i in range(len(e)):
        if i: x=phi*x+s*e[i]
        o[i]=x
    return o
def slow(g,n,*parts):
    """sum of slow waves (half-life in days, weight), unit variance"""
    w=np.array([p[1] for p in parts]); w=w/np.sqrt((w**2).sum()); return sum(q*ar1(g.standard_normal(n),.5**(1/p[0])) for q,p in zip(w,parts))
def stu(g,nu,n,cap=10.): return np.clip(g.standard_t(nu,n)*((nu-2)/nu)**.5,-cap,cap)
def ew(x,h): return _ew(np.asarray(x,float),.5**(1/h))
@njit(cache=True)
def _ew(x,L):
    o=np.empty(len(x)); s=w=0.
    for i in range(len(x)): s=L*s+x[i]; w=L*w+1; o[i]=s/w
    return o
def wander(g,n): return np.exp(.40*ar1(g.standard_normal(24*n),.88)-.08).reshape(n,24)
@njit(cache=True)
def back(r,k,k1):
    """dealers hand back a small part of the moves of the last days"""
    m=0.; y=0.
    for d in range(len(r)):
        a=-(k*m+k1*y)/24
        for h in range(24): r[d,h]+=a
        y=r[d].sum(); m=.82*m+y
    return r
# ================================================= S splitting tree
@njit(cache=True)
def _tree(C,u,z,w,z2,s,kap,lev,root,root2):
    """spans are cut at random hours; the budget of swing is shared unevenly, the move is shared by budget plus a random shift; a second, slow move is shared by time alone, with shifts at spans of 5 to 400 days"""
    H=len(C)-1; r=np.empty(H); q=np.empty(H); A=np.empty(400,np.int64); B=np.empty(400,np.int64); V=np.empty(400); X=np.empty(400); Y=np.empty(400); Y[0]=root2; A[0]=0; B[0]=H; V[0]=H/24.; X[0]=root; t=1; k=0
    while t>0:
        t-=1; a=A[t]; b=B[t]; v=V[t]; x=X[t]; g=Y[t]
        if b-a==1: r[a]=x+g; q[a]=v**.5; continue
        m=min(max(a+int((.2+.6*u[k])*(b-a)),a+1),b-1); L=(b-a)/24.; f=(C[m]-C[a])/(C[b]-C[a]); fl=(m-a)/(b-a); xi=s*w[k]+lev*z[k]; e=f*np.exp(xi); f=e/(e+(1-f)*np.exp(-xi))
        y=np.log(max(L,.05)); c=kap*(1/(1+np.exp(-(y-3.9)*2.)))*(1/(1+np.exp((y-6.6)*2.5))); d=z[k]*(v*f*(1-f))**.5; e=c*z2[k]*(L*fl*(1-fl))**.5; k+=1
        A[t]=a; B[t]=m; V[t]=v*f; X[t]=x*f+d; A[t+1]=m; B[t+1]=b; V[t+1]=v*(1-f); X[t+1]=x*(1-f)-d; Y[t]=g*fl+e; Y[t+1]=g*(1-fl)-e; t+=2
    return r,q
def mS(g,n):
    H=24*n; C=np.r_[0,np.cumsum((HF*WE[np.arange(n)%7][:,None]).ravel()**2)]; r,q=_tree(C,g.random(H),np.clip(g.standard_t(6,H)*(4/6)**.5,-5,5),g.standard_normal(H),g.standard_normal(H),g.uniform(.30,.42),KAP*np.exp(g.normal(0,.3)),.05,g.normal(0,.7)*n**.5,g.normal(0,.3)*n**.5); s0=.0365
    r=(r*s0).reshape(n,24)+.0006/24; return back(r,.036,.03),(q*s0).reshape(n,24)
KAP=1.38
# ================================================= N news that spreads
@njit(cache=True)
def _news(t0,T,x,a,b,heat,tau,n):
    m=np.zeros(n); v=np.zeros(n)
    for j in range(len(t0)):
        i0=int(np.floor(t0[j])); k=int(np.ceil(T[j])); s=0.
        for i in range(k): p=(i+.5)/k; s+=p**a[j]*(1-p)**b[j]
        for i in range(max(0,-i0),min(k,n-i0)): p=(i+.5)/k; m[i0+i]+=x[j]*p**a[j]*(1-p)**b[j]/s
        for i in range(max(0,-i0),min(int(tau[j]*25)+2,n-i0)): v[i0+i]+=heat[j]*(1+i/tau[j])**-1.1
    return m,v
CN=.0073
def mN(g,n):
    k=int(g.poisson(.45*(n+700))); t0=g.uniform(-700,n,k); T=np.exp(g.uniform(ln(4),ln(450),k)); c=CN*np.exp(g.normal(0,.2)); size=c*stu(g,5,k,5.)*T**.62; a,b=g.uniform(-.45,1.6,(2,k)); heat=np.exp(np.minimum(g.normal(1.2,1.2,k),4.))*(g.random(k)<.075); tau=np.exp(g.uniform(ln(.7),ln(250),k)); heat*=(tau/4)**-.42
    m,v=_news(t0,T,size,a,b,heat,tau,n); s=.0180*np.sqrt(.30+v)*np.exp(.22*slow(g,n,(25,.8),(400,1.)))*WE[np.arange(n)%7]; sh=(s[:,None]*HF)*wander(g,n); r=sh*stu(g,4.5,24*n,8.).reshape(n,24)+(m/24)[:,None]+.0007/24
    j=np.flatnonzero((t0>=0)&(t0<n)&(heat>.45)); i=(t0[j]*24).astype(int); np.add.at(r.reshape(-1),i,.6*s[i//24]*np.sqrt(np.minimum(heat[j],6.))*g.standard_normal(len(j))-.0006); return back(r,.031,.02),sh
# ================================================= T traders with thresholds
@njit(cache=True)
def _thr(e,hs,U,K,fol,imp,s0,c,mu,big):
    """each trader turns when price has moved by the own threshold from the last extreme, then works the order over the own time; the squares of thresholds hit tell how busy the market is"""
    n=len(e); r=np.empty(n); sg=np.empty(n); pos=np.empty(K); ext=np.zeros(K); th=np.empty(K); left=np.zeros(K); dec=np.empty(K); typ=np.empty(K); own=np.empty(K); k=0; m=len(U); A=np.full(4,1.); ph=np.array([.5**(1/10.),.5**(1/96.),.5**(1/840.),.5**(1/6000.)]); p=0.
    for j in range(K): pos[j]=1. if U[k%m]<.5 else -1.; own[j]=np.exp(np.log(.03)+U[(k+2)%m]*np.log(big/.03)); typ[j]=1. if U[(k+1)%m]<fol+.35*(U[(k+2)%m]-.5) else -1.; th[j]=own[j]; dec[j]=1/(72*np.exp(U[(k+3)%m]*np.log(100.))); k+=4
    for i in range(n):
        f=0.; hit=0.
        for j in range(K):
            z=pos[j]*(p-ext[j])
            if z>0: ext[j]=p
            elif z<-th[j]:
                pos[j]=-pos[j]; ext[j]=p; hit+=min(th[j],.25)**2; left[j]+=typ[j]*pos[j]*th[j]**.5; th[j]=own[j]*np.exp(.7*(U[k%m]-.5)); dec[j]=1/(72*np.exp(U[(k+1)%m]*np.log(100.))); k+=2
            y=left[j]*dec[j]; f+=y; left[j]-=y
        hit=hit/K/(s0*s0/24.)
        for q in range(4): A[q]=ph[q]*A[q]+(1-ph[q])*min(hit,60.)
        s=s0*min(c[0]+c[1]*A[0]+c[2]*A[1]+c[3]*A[2]+c[4]*A[3],9.)**.5*hs[i]; x=s*e[i]+imp*f+mu; r[i]=x; sg[i]=s; p+=x
    return r,sg
IT=.0195; FOL=.88
def mT(g,n):
    H=24*n; hs=(HF*WE[np.arange(n)%7][:,None]*np.exp(.22*slow(g,n,(25,1.),(300,1.)))[:,None]).ravel(); r,s=_thr(stu(g,4.2,H,9.),hs,g.random(200003),80,FOL+g.uniform(-.06,.06),IT*np.exp(g.normal(0,.2)),.067,np.array([.08,.26,.24,.20,.14]),.0006/24,g.uniform(.6,1.1)); r=r.reshape(n,24); return back(r,.031,.02),s.reshape(n,24)
GEN=dict(S=mS,N=mN,T=mT)
# ================================================= limits and wicks
@njit(cache=True)
def limits(r,free,hup,hdn,dup,ddn):
    """no hour and no day beyond the limits (a day's own limit is drawn, so that they do not pile up at one number); what is cut off is spread over other hours and the next days"""
    n=len(r); car=0.
    for d in range(n):
        if free[d]: continue
        t=r[d].sum(); x=t+car; c=min(max(x,ddn[d]),dup[d]); car=(x-c)*.85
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
def caps(g,n): return DUP*g.uniform(.70,1.08,n),DDN*g.uniform(.50,1.10,n)
def wicks(r,sh,u):
    a=r*r; w=1.5*sh*sh+1e-10; return .5*(r+np.sqrt(a-w*ln(u[0]+1e-12))),.5*(r-np.sqrt(a-w*ln(u[1]+1e-12)))
# ================================================= gold, bills, funding, crash orders
def bills(g):
    k=int(g.integers(2,7)); t=np.r_[0,np.sort(g.choice(np.arange(30,LT-30),k,replace=False)),LT]; v=np.clip(np.cumsum(np.r_[g.uniform(.002,.05),g.normal(0,.013,k+1)]),.0005,.055); return np.interp(np.arange(LT),t,v)/365
def funding(g,D,base):
    c=np.r_[np.zeros(61),np.cumsum(D)]; a=c[61:]-c[31:-30]; b=c[61:]-c[54:-7]; h=ew(a,6); q=base*np.exp(.35*slow(g,LT,(40,1.),(200,.8))-.06)+.24*np.maximum(h,0)+.12*np.minimum(h,0)+.10*b+.045*ar1(g.standard_normal(LT),.80); return np.clip(q,-.6,1.2)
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
    """planned falls: resting bids under the top of the last hours on the made-up hours a..b; sold when part of the way back is made, else at the market after `keep` hours. Result by day, worst mark by day"""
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
# ================================================= one history; days count 0..N-1 from the first counted day
class Hist:
    def __init__(s,g,m):
        r,q=GEN[m](g,LT); s.m=m; k=(.0365/max(np.sqrt(np.mean(np.minimum(np.abs(r[W0-200:].sum(1)),.2)**2)),.005))**.6; r=r*k; q=q*k; s.r=r; s.free=np.zeros(LT,bool); s.cu,s.cd=caps(g,LT); limits(s.r,s.free,HUP,HDN,s.cu,s.cd); s.h,s.l=wicks(s.r,q,g.random((2,LT,24)))
        s.add=np.zeros(LT); s.fset=np.full(LT,np.nan); s.bad=None; s.hurt=None; s.mult=1.; s.late=0; s.ev={}; s.crash=[]; s.stale=[]; s.ses=SES.copy(); s.kfix={}; s.plan=[]
        s.rho=np.clip(g.normal(.17,.07)+.13*slow(g,LT,(70,1.),(350,1.)),-.5,.7); s.gv=.0088*np.exp(.28*slow(g,LT,(60,1.),(300,.7))-.04+g.normal(0,.08)); s.gm=(g.normal(.09,.05)+.16*slow(g,LT,(90,1.),(300,.8)))/252; s.gz=stu(g,4.2,LT,6.); s.gx=np.zeros(LT); s.goals=[]
def dur(g,a,b): return max(int(round(np.exp(g.uniform(ln(a),ln(b))))),1)
def span(g): return dur(g,5,400)                                                          # length of every planned phase
def ab(a,b): return max(W0+a,0),W0+min(b,N)
def swing(o,a,b,k): A,B=ab(a,b); o.r[A:B]*=k; o.h[A:B]*=k; o.l[A:B]*=k
def usual(o,a,b): A,B=ab(a,b); return max(np.sqrt(np.mean(np.minimum(np.abs(o.r[A:B].sum(1)),.15)**2)),.008) if B>A else .03
def prof(g,n):
    """smooth random share by day: early, late, humped or hollow; a profile and its mirror image are equally likely"""
    u=np.pi*(np.arange(n)+.5)/n; p=np.exp(g.normal(0,.75)*np.cos(u)+g.normal(0,.5)*np.cos(2*u)+g.normal(0,.35)*np.cos(3*u)); return p/p.sum()
def lay(o,a,b,x,keep=.7):
    """days a..b move by log x plus `keep` times their own move, by a smooth profile over all their days, somewhat more on days and hours with more swing; returns the end"""
    b2=min(b,N); a2=max(a,-W0)
    if b2<=a2: return b2
    A,B=W0+a2,W0+b2; R=o.r[A:B]; p=prof(o.g,b-a)[a2-a:b2-a]; own=R.sum(); v=np.abs(R).sum(1)+1e-4; v=v/v.mean(); v=.6+.4*np.convolve(np.pad(v,4,'edge'),np.ones(9)/9,'valid'); y=p*v*(p.sum()/(p*v).sum()); y=x*y+(keep-1)*own*y/y.sum(); w=np.abs(R)+.004; w/=w.sum(1)[:,None]; o.r[A:B]+=y[:,None]*w; o.plan.append((a,b,x)); return b2
def rel(o,a,b,z,keep=.7): return lay(o,a,b,z*usual(o,a,b)*max(b-a,1)**.5,keep)             # size in usual swings of that time
def pace(o,a,b,yearly,keep=1.):
    """an even drift a year for the whole stretch; `keep` of the stretch's own total stays"""
    A,B=ab(a,b)
    if B>A: o.r[A:B]+=yearly/365/24+(keep-1)*o.r[A:B].mean()
def phases(o,a,b,x,z,keep=.8,own=.35):
    """a..b moves by about x (log) in phases of 5 to 400 days whose speeds differ: each has its part of x and z usual swings of its own length, up or down"""
    g=o.g; t=a-int(g.integers(0,60)); L=[]
    while t<b: n=span(g); L.append((max(t,a),min(t+n,b),n)); t+=n
    L=[q for q in L if q[1]>q[0]]; y=np.array([z*g.standard_normal()*usual(o,c,d)*(d-c)**.5 for c,d,_ in L]); n=np.array([d-c for c,d,_ in L],float); A,B=ab(a,b); y+=n/n.sum()*(x-y.sum()+(own-keep)*o.r[A:B].sum())
    for (c,d,_),q in zip(L,y): lay(o,c,d,q,keep)
    return b
def goldgoal(o,a,b,x,keep=.4): o.goals.append((a,b,x,keep))                                 # gold's log move over a..b
def untrend(o,a,b,q):
    """takes the share q of the slow part of the path away, with a window that changes at irregular dates: what goes one way for weeks was handed back"""
    g=o.g; A,B=ab(a,b); d=o.r[A:B].sum(1); c=np.r_[0,np.cumsum(d-d.mean())]; n=B-A; out=np.zeros(n+1); W=np.zeros(n+1); t=-dur(g,5,60)
    while t<n:
        L=dur(g,30,300); k=dur(g,14,150); u=np.arange(max(t-15,0),min(t+L+15,n+1)); w=np.minimum(np.minimum(u-(t-16),t+L+16-u)/31.,1.); lo=np.maximum(u-k//2,0); hi=np.minimum(u+k//2,n); cs=np.r_[0,np.cumsum(c)]; out[u]+=w*q*g.uniform(.75,1.2)*(cs[hi+1]-cs[lo])/(hi+1-lo); W[u]+=w; t+=L
    s=out/np.maximum(W,1e-9); o.r[A:B]-=np.diff(s)[:,None]/24
def costs(o,d,n,k):
    """dearer trading from counted day d for n days; k a number or an array"""
    o.hurt=np.ones(DT) if o.hurt is None else o.hurt; A=S0+max(d,0); B=min(A+n,DT)
    if B>A: o.hurt[A:B]=np.maximum(o.hurt[A:B],np.broadcast_to(k,(n,))[:B-A])
def slowpoke(o,d,n,p):
    """orders late on a share p of the days"""
    o.bad=np.zeros(DT,bool) if o.bad is None else o.bad; A=S0+max(d,0); B=min(A+n,DT)
    if B>A: o.bad[A:B]|=o.g.random(B-A)<p
def trouble(o,d,n,sev=1.): g=o.g; costs(o,d,n,1+g.uniform(.4,5.,n)*sev); slowpoke(o,d,n,.55*sev); A=W0+d; o.add[A:min(A+n+dur(g,5,40),LT)]-=g.uniform(.03,.35)
def fall(g,lo=.12,top=.44): return ln(1-min(lo+g.exponential(.10),top))                   # mostly 12 to 35%
def sudden(o,d,x,back=0.,gold=0.):
    """from day d the price moves by x (log), up or down, within one to twenty hours; the share `back` is given back over the next hours or days; gold falls by `gold` in its next session"""
    if d>=N-4 or d<0: return
    g=o.g; D=W0+d; k=dur(g,1,20); i=24*D+int(g.integers(0,24)); R=o.r.reshape(-1); T_=24*LT; e=min(i+48,T_); R[i:e]*=.6; R[i:i+k]+=(x-R[i:i+k].sum())*g.dirichlet(np.full(k,1.))
    if back: q=np.arange(i+k,min(i+k+dur(g,3,120),T_)); R[q]-=x*back*g.dirichlet(np.full(len(q),1.))
    j=(i+k-1)//24; o.free[D:min(j+2,LT)]=True; S=o.l.reshape(-1); U=o.h.reshape(-1); S[i:e]=np.maximum(S[i:e],-.12); U[i:e]=np.minimum(U[i:e],.12)
    if x<0: S[i:i+k]=np.minimum(S[i:i+k],np.minimum(R[i:i+k],0)*1.08); o.crash.append((i,k))
    if gold>0:
        t=D+int(np.argmax(SES[D:D+7]))
        if t<LT: o.gx[t]+=ln(1-gold); u=np.arange(t+1,min(t+1+dur(g,3,25),LT)); o.gx[u]+=g.uniform(-.004,.002)
def alive(o,d):
    """a livelier market after an event, fading as a power of time"""
    n=dur(o.g,10,130); A=W0+d+2; B=min(A+n,LT)
    if B>A: k=1+o.g.uniform(.2,1.2)*(1+np.arange(B-A)/6.)**-.7; o.r[A:B]*=k[:,None]; o.h[A:B]*=k[:,None]; o.l[A:B]*=k[:,None]
def dates(g,k,a=12,b=N-15,gap=10):
    t=np.sort(g.integers(a,b,k)); out=[]
    for v in t:
        if not out or v-out[-1]>=gap: out.append(int(v))
    return out
def fakeout(o,a):
    """price climbs just over its high of the last weeks or months and then falls back under where it stood"""
    g=o.g; A=W0+a; k=dur(g,20,200); c=np.cumsum(o.r[A-k:A].sum(1)); gap=c.max()-c[-1]; n=dur(g,4,70); s=usual(o,a-30,a+n); x=min(gap,2.6*s*n**.5)+g.uniform(.4,1.8)*s*min(n,25)**.5; b=lay(o,a,a+n,x,.35)
    return lay(o,b,b+dur(g,3,110),-x*g.uniform(.6,1.4),.4) if b<N else b
# ================================================= the worlds
P={}
def world(w,fam): return lambda f:(P.__setitem__(w,(fam,f)),f)[1]
@world('f01','sustained strong bull')
def _(o,g): phases(o,-40,N,g.uniform(.65,1.35)*(N+40)/365,g.uniform(.4,.9))
@world('f02','slow bull')
def _(o,g): swing(o,-60,N,g.uniform(.50,.85)); phases(o,-40,N,g.uniform(.10,.32)*(N+40)/365,g.uniform(.1,.6)); o.base*=.8
@world('f03','sustained bear')
def _(o,g):
    a=int(g.integers(-60,120)); b=min(a+dur(g,450,1100),N); phases(o,a,b,ln(1-g.uniform(.60,.87)),g.uniform(.3,.8))
    if b<N-10: pace(o,b,N,g.uniform(-.25,.15),.5)
    o.base*=.6
@world('f04','gradual decline')
def _(o,g): swing(o,-60,N,g.uniform(.50,.85)); phases(o,-40,N,-g.uniform(.14,.48)*(N+40)/365,g.uniform(.1,.5)); o.base*=.6
@world('f05','sideways')
def _(o,g): swing(o,0,N,g.uniform(.65,1.05)); untrend(o,0,N,g.uniform(.15,.55)); phases(o,0,N,g.uniform(-.25,.25),g.uniform(0,.35),.8,0.)
@world('f06','repeated false breakouts')
def _(o,g):
    a=dur(g,2,70)
    while a<N-8:
        if g.random()<.10: a=rel(o,a,a+span(g),g.uniform(.4,1.5),.6)
        else: a=fakeout(o,a)
        a=rel(o,a,a+dur(g,3,130),g.normal(-.05,.3),.5) if a<N-8 else a
    pace(o,0,N,g.uniform(-.2,.3),.3)
@world('f07','sudden crashes')
def _(o,g):
    phases(o,-40,N,g.uniform(.0,.65)*(N+40)/365,g.uniform(.2,.7))
    for d in dates(g,1+int(g.poisson(2.))): sudden(o,d,fall(g),g.uniform(.2,.8)*(g.random()<.35),g.uniform(.01,.04)*(g.random()<.3)); trouble(o,d,dur(g,1,14),g.uniform(.2,.9)); alive(o,d)
@world('f08','sudden recoveries')
def _(o,g):
    a=dur(g,2,60)
    while a<N-20:
        n=span(g); x=g.uniform(.2,.95)*min((n/80)**.5,1.4); a=lay(o,a,a+n,-x,.6)
        for _ in range(int(g.integers(1,4))): 
            if a<N-8: sudden(o,a,g.uniform(.12,.33),g.uniform(-.1,.4)); a+=dur(g,2,16)
        if a<N: alive(o,a); a=lay(o,a,a+span(g),x*g.uniform(-.1,.8),.7)
@world('f09','V-shaped recoveries')
def _(o,g):
    a=dur(g,5,250)
    while a<N-20:
        x=-ln(1-g.uniform(.30,.60)); a=lay(o,a,a+dur(g,5,110),-x,.4); a=lay(o,a,a+dur(g,5,110),x*g.uniform(.75,1.3),.4) if a<N else a; a=rel(o,a,a+span(g),g.normal(.2,.6),.8) if a<N else a
@world('f10','repeated crash-and-recovery cycles')
def _(o,g):
    a=dur(g,3,80)
    while a<N-12:
        x=-ln(1-g.uniform(.25,.55))
        if g.random()<.5: q=g.uniform(.4,.8); sudden(o,a,-min(x*q,.42)); alive(o,a); a=lay(o,a+2,a+2+dur(g,5,70),-x*(1-q),.5)
        else: a=lay(o,a,a+dur(g,5,120),-x,.45)
        a=lay(o,a,a+dur(g,8,300),x*g.uniform(.7,1.3),.5) if a<N else a
        a=rel(o,a,a+dur(g,3,120),g.normal(0,.4),.7) if a<N else a
@world('f11','extremely volatile')
def _(o,g): swing(o,-30,N,g.uniform(1.45,1.90)); o.wide=1.15; phases(o,-20,N,g.uniform(-.5,.6)*N/365,g.uniform(.0,.6)); o.base*=g.uniform(.8,1.6); o.edge*=.6
@world('f12','exceptionally calm then crash')
def _(o,g):
    a=dur(g,3,200)
    while a<N-40:
        n=min(dur(g,35,300),N-15-a); swing(o,a,a+n,g.uniform(.30,.60)); b=rel(o,a,a+n,g.normal(.6,.7),.6)
        if g.random()<.8:
            x=fall(g); sudden(o,b,x,g.uniform(.3,.8)*(g.random()<.3),g.uniform(.01,.06)*(g.random()<.4)); d=b+2
            while g.random()<.4 and d<N-20: d+=dur(g,1,18); sudden(o,d,ln(1-g.uniform(.06,.18))); d+=2
            trouble(o,b,min(d-b+dur(g,1,12),N-b),g.uniform(.3,1.)); alive(o,d-2); a=lay(o,d,d+dur(g,5,200),-x*g.uniform(-.6,1.1),.8) if d<N else d
        else: a=rel(o,b,b+span(g),g.normal(.3,1.),.8)
        a+=dur(g,15,400)
@world('f13','long period without profitable trends')
def _(o,g): n=dur(g,650,1400); a=int(g.integers(0,max(N-n,0)+1)); b=min(a+n,N); untrend(o,a,b,g.uniform(.65,1.)); pace(o,a,b,g.uniform(-.30,.15),.1)
@world('f14','rapidly changing regimes')
def _(o,g):
    a=-30
    while a<N:
        n=dur(g,5,110); swing(o,a,a+n,np.exp(g.normal(-.05,.42))); b=rel(o,a,a+n,g.normal(.05,1.),.6); A,B=ab(a,b); o.rho[A:B]=g.uniform(-.4,.7); o.gv[A:B]*=np.exp(g.normal(0,.25)); o.add[A:B]+=g.normal(0,.07); a=b
@world('f15','Bitcoin up gold down')
def _(o,g): phases(o,-20,N,g.uniform(.35,.95)*N/365,g.uniform(.1,.7)); goldgoal(o,int(g.integers(-120,30)),N,-g.uniform(.12,.50)); o.rho-=g.uniform(.0,.35)
@world('f16','gold up Bitcoin down')
def _(o,g): phases(o,-20,N,-g.uniform(.15,.65)*N/365,g.uniform(.1,.7)); goldgoal(o,int(g.integers(-120,30)),N,g.uniform(.25,.85)); o.rho-=g.uniform(.0,.35); o.base*=.6
@world('f17','both up')
def _(o,g): phases(o,-20,N,g.uniform(.35,.90)*N/365,g.uniform(.1,.7)); goldgoal(o,int(g.integers(-120,30)),N,g.uniform(.25,.80)); o.rho+=g.uniform(0,.25)
@world('f18','both crash together')
def _(o,g):
    for d in dates(g,1+int(g.poisson(1.2)),30,N-40,50):
        goldgoal(o,d-dur(g,20,200),d,g.uniform(.0,.18),.6); A,B=ab(d-3,d+dur(g,15,150)); o.rho[A:B]=g.uniform(.5,.85); o.gv[A:B]*=g.uniform(1.3,2.2); x=fall(g); sudden(o,d,x,0.,g.uniform(.03,.09)); trouble(o,d,dur(g,2,18),g.uniform(.4,1.)); alive(o,d)
        e=d+2+dur(g,8,300); lay(o,d+2,e,x*g.uniform(-.5,1.1),.7); goldgoal(o,d+3,e,-g.uniform(.03,.20),.5)
@world('f19','correlations change unexpectedly')
def _(o,g):
    a=-60
    while a<N: n=span(g); A,B=ab(a,a+n); o.rho[A:B]=g.choice([-1,1],p=(.4,.6))*g.uniform(.3,.88); o.gv[A:B]*=np.exp(g.normal(.05,.25)); a+=n
@world('f20','negative funding for long')
def _(o,g):
    a=dur(g,5,300); pace(o,0,N,g.uniform(-.25,.4),.7)
    while a<N-30: n=dur(g,120,800); A,B=ab(a,a+n); o.fset[A:B]=-g.uniform(.02,.30)*np.exp(.5*slow(g,B-A,(8,1.),(40,1.))-.12); a+=n+dur(g,40,500)
    o.base*=.6; o.resk=g.uniform(-.2,.6)
@world('f21','abrupt increase in trading costs')
def _(o,g):
    a=dur(g,20,600)
    while a<N-10: n=N-a if g.random()<.45 else min(dur(g,60,700),N-a); costs(o,a,n,g.uniform(1.8,6.)*np.exp(.2*slow(g,n,(10,1.),(60,1.)))); a+=n+dur(g,30,400)
    pace(o,0,N,g.uniform(-.1,.5),.8)
@world('f22','liquidity shortage and wide spreads')
def _(o,g):
    for d in dates(g,3+int(g.poisson(5)),5,N-8):
        n=min(dur(g,3,100),N-d); swing(o,d,d+n,g.uniform(1.,1.45)); costs(o,d,n,1+g.uniform(.8,7.)*g.uniform(.4,1.3,n)); slowpoke(o,d,n,g.uniform(.2,.9))
        if g.random()<.4: sudden(o,d+int(g.integers(0,n)),ln(1-g.uniform(.08,.25))if g.random()<.75 else g.uniform(.08,.2),g.uniform(0,.8))
    o.edge*=g.uniform(.1,.7); o.late=int(g.random()<.25)
@world('f23','exchange failure')
def _(o,g):
    d=int(g.integers(20,N-40)); d+=int(np.argmax(SES[W0+d:W0+d+7])); x=ln(1-g.uniform(.10,.36))
    if g.random()<.75: sudden(o,d,x,0.,g.uniform(.005,.05)*(g.random()<.4))
    phi=g.uniform(.15,.60); K=g.uniform(.1,.45); o.kfix[W0+d]=(-g.uniform(.05,.30),); o.ev=dict(ev=24*(S0+d)+int(g.integers(0,24)),phi=phi,evK=K,delay=int(dur(g,30,240))); costs(o,d,dur(g,4,45),g.uniform(2.,6.)); slowpoke(o,d,dur(g,2,30),.7); o.add[W0+d:W0+d+dur(g,5,60)]-=g.uniform(.1,.5); alive(o,d); lay(o,d+3,d+3+span(g),x*g.uniform(-.8,1.3),.8)
@world('f24','forced liquidation and collateral shortage')
def _(o,g):
    for d in dates(g,2+int(g.poisson(2.5)),10,N-12,12):
        lay(o,d-dur(g,5,90),d,-g.uniform(.05,.40),.7); x=ln(1+min(.12+g.gamma(2.,.075),.50)); sudden(o,d,x,g.uniform(0,.9))
        if g.random()<.5: sudden(o,d+dur(g,2,9),x*g.uniform(.3,.8),g.uniform(0,.8))
        n=dur(g,5,80); A,B=ab(d-3,d+n); o.add[A:B]-=g.uniform(.15,.8)*np.linspace(1,.2,B-A); costs(o,d,dur(g,1,9),g.uniform(1.5,5.)); alive(o,d)
        if g.random()<.4: sudden(o,d+3+dur(g,1,30),ln(1-g.uniform(.10,.32)),g.uniform(0,.4))
@world('f25','missing data and delayed decisions')
def _(o,g):
    for d in dates(g,5+int(g.poisson(9)),3,N-8,4): o.stale.append((24*(W0+d)+int(g.integers(0,24)),dur(g,2,48)))
    for d in dates(g,2+int(g.poisson(3)),3,N-30,20): slowpoke(o,d,dur(g,5,160),g.uniform(.4,1.))
    for d in dates(g,2+int(g.poisson(4)),3,N-20,10): o.ses[W0+d:W0+d+dur(g,2,12)]=False
    o.late=int(g.random()<.4)
@world('f26','several severe conditions at once')
def _(o,g):
    d=int(g.integers(20,N-160)); n=dur(g,60,500); e=min(d+n,N); x=ln(1-g.uniform(.45,.78)); swing(o,d+2,e,g.uniform(1.,1.3)); phases(o,d+2,e,x*.65,g.uniform(.2,.7)); sudden(o,d,fall(g),0.,g.uniform(.02,.08)); goldgoal(o,d+3,d+n,-g.uniform(.05,.30),.5); A,B=ab(d,d+n); o.rho[A:B]=g.uniform(.3,.75); trouble(o,d,dur(g,10,120),g.uniform(.4,1.))
    if g.random()<.7: o.fset[A:B]=-g.uniform(.03,.35)
    if g.random()<.6: sudden(o,d+dur(g,10,n),ln(1-g.uniform(.10,.28)),0.,g.uniform(0,.04))
    if g.random()<.5: sudden(o,d+dur(g,8,n),ln(1+g.uniform(.12,.40)),g.uniform(.3,1.))
    costs(o,d,min(n+dur(g,10,300),N-d),g.uniform(1.5,4.))
    if g.random()<.4: q=int(g.integers(d,min(d+n,N-10))); o.ev=dict(ev=24*(S0+q)+int(g.integers(0,24)),phi=g.uniform(.15,.55),evK=g.uniform(.1,.45),delay=int(dur(g,30,160)))
    if g.random()<.5:
        for _ in range(int(g.integers(1,4))): e=fakeout(o,e) if e<N-8 else e
    if g.random()<.4: o.stale.append((24*(W0+d+dur(g,1,40)),dur(g,3,60)))
@world('o1','ordinary, like the past')
def _(o,g): pace(o,0,N,g.normal(.28,.15),.70)
@world('o2','ordinary, mature and slower')
def _(o,g): swing(o,-W0,N,g.uniform(.52,.78)); pace(o,0,N,g.normal(.10,.08),.55); o.base*=.75; o.edge*=.6
WORLDS={w:dict(family=P[w][0]) for w in P}
def history(w,h,mech=None):
    m=mech or MECH[h%3]; s=[SEED,zlib.crc32(('fourth bank '+w).encode()),h,ord(m)]; o=Hist(np.random.default_rng(s),m); g=o.g=np.random.default_rng(s+[41]); o.base=float(np.clip(g.lognormal(ln(.090),.40),.03,.22)); o.edge=float(np.clip(g.lognormal(-.22,.40),.2,1.8)); o.resk=1.; o.wide=1.; P[w][1](o,g)
    limits(o.r,o.free,HUP*o.wide,HDN*o.wide,o.cu*o.wide,o.cd*o.wide); R=o.r.reshape(-1); true=R.reshape(LT,24).sum(1)
    for i,n in o.stale: e=min(i+n,24*LT-1); R[e]+=R[i:e].sum(); R[i:e]=0.; o.h.reshape(-1)[i:e]=0.; o.l.reshape(-1)[i:e]=0.
    o.h=np.maximum(np.clip(o.h,0,.22),o.r); o.l=np.minimum(np.clip(o.l,-.22,0),o.r); D=true; c=np.r_[0,np.cumsum(R)]; L,U=o.l.ravel(),o.h.ravel()
    o.kd,o.km=income(g,drops(c,L),o.edge); last=-1
    for i,k in sorted(o.crash):
        i0=max(i-6,last,0); b=min(i+k+40,24*LT)
        if b<=i0: continue
        q,p=ladder(R,L,U,i0,b,int(g.choice([8,14,24,36],p=(.2,.35,.3,.15))),g.uniform(.2,.5),g.uniform(.3,.7)); z=g.uniform(.35,1.); q*=z; p*=z; d=np.arange(i//24,(b-1)//24+1); z=(q[d]!=0)|(p[d]!=0); o.kd[d[z]]=q[d[z]]; o.km[d[z]]=p[d[z]]; last=b
    for d,(v,) in o.kfix.items(): o.kd[d]=min(o.kd[d],v); o.km[d]=min(o.km[d],1.2*v)
    o.kd=np.clip(o.kd,-.9,None); o.km=np.minimum(o.km,o.kd)
    v=np.sqrt(ew(np.minimum(np.abs(D),.2)**2,8)); z=np.clip(D/np.r_[v[0],v[:-1]],-3.5,3.5); G=np.where(SES,o.gm+o.gv*(o.rho*z+np.sqrt(1-o.rho**2)*o.gz),0.)
    for a,b,x,keep in o.goals:
        A,B=ab(a,b); y=np.flatnonzero(SES[A:B])+A
        if len(y): f=G[y]**2+.00002; f*=g.standard_gamma(1.5,len(y)); f/=f.sum(); G[y]+=(x*(B-A)/max(b-a,1)+(keep-1)*G[y].sum())*f*.6+(x*(B-A)/max(b-a,1)+(keep-1)*G[y].sum())*.4/len(y)
    G=np.clip(G,-.055,.05)+o.gx
    if not np.array_equal(o.ses,SES):                                                      # closed sessions: the move comes at the next open one
        j=np.flatnonzero(o.ses); e=np.minimum(np.searchsorted(j,np.arange(LT)),len(j)-1); G=np.bincount(j[e],G,LT)
    else: j=np.flatnonzero(SES); e=np.minimum(np.searchsorted(j,np.arange(LT)),len(j)-1); G=np.bincount(j[e],G,LT)
    o.g=G; o.hh,o.ll=o.h,o.l; o.ir=bills(g); q=g.standard_normal(LT+1); o.res=o.ir+o.resk*.007/365+.00074*(q[1:]-.27*q[:-1]); o.glow=np.where(o.ses,np.maximum(np.minimum(o.g,0)-.0052*g.exponential(.6,LT),-.14),0.)
    f=funding(g,np.clip(D,-.3,.3),o.base); f=np.clip(np.where(np.isnan(o.fset),f,o.fset+.03*ar1(g.standard_normal(LT),.8))+o.add,-1.,1.4); return o,dict(fund=f[PRE:],mult=o.mult,late=o.late,bad=o.bad,ev=o.ev,hurt=o.hurt)
def make(world,h,mech=None): o,x=history(world,h,mech); return finish(o,x),x
