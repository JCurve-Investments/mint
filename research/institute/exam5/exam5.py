"""HIDDEN BANK 5. Sealed: not to be opened before the candidates are frozen. Paper research.
from exam5 import WORLDS,make; M,x=make(world,h); then preserve/rules2.py's one3(M,x,version,switches,cache).
Mechanism MECH[h % 3]: use a multiple of 3 histories a world. make(world,h,mech) picks one.
W waves of random length and phase, for drift and for swing      V hidden value, price with inertia, overshoot and broken confidence
K ledger of owners' purchase prices: winners are sold sooner than losers, turnover makes the swing.
Gold has its own path from the same mechanism at its own scale, plus irregular trends and false starts. Real data only through gen, cut at 30 June 2025.
Ten-year histories: exam5long.py. Tools for limits, wicks, bills, funding and crash orders are copied from bank 4."""
import sys; sys.dont_write_bytecode=True
for _p in('/home/user/mint/research/academy',):
    if _p not in sys.path: sys.path.insert(0,_p)
import zlib,numpy as np,pandas as pd,base,gen
from gen import PRE,DT,LT,S0,W0,CAL,RD,REAL,DROP,a0,finish
from numba import njit
assert RD[-1]<pd.Timestamp('2025-07-01'); assert gen.N3==1092 or 'exam5long' in sys.modules,'AC_N3 is set: three-year histories need the usual calendar'
SEED=1306694283; N=LT-W0; MECH='WVK'; ln=np.log
SES=np.asarray(pd.date_range(CAL[0]-pd.Timedelta(days=PRE),CAL[-1]).isin(REAL.g.index)); WE=gen.WE; HF=gen.HF; WD=np.arange(LT)%7
DUP,DDN,HUP,HDN=.225,-.42,.145,-.20                       # native limits by day and by hour (log); planned events may go further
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
def back(r,k,k1,f):
    """dealers hand back a small part of the moves of the last days"""
    m=0.; y=0.
    for d in range(len(r)):
        a=-f[d]*(k*m+k1*y)/24
        for h in range(24): r[d,h]+=a
        y=r[d].sum(); m=.82*m+y
    return r
# ================================================= the three mechanisms. Each gives slow drift m and swing s by day, at Bitcoin's scale, from the day's shock Z (unit) and jump J; `tr` multiplies the predictable slow part only
@njit(cache=True)
def _waves(n,P,ph,A,wob,env):
    """sum of waves; each wave's frequency wanders with `wob` (two shared wanderers), groups swell and fade with `env`"""
    o=np.zeros(n)
    for j in range(len(P)):
        a=ph[j]; f=2*np.pi/P[j]; w=j%2
        for i in range(n): a+=f*wob[w,i]; o[i]+=A[j]*env[w,i]*np.cos(a)
    return o
def waves(g,n,k,lo,hi,beta,wb,ev):
    P=np.exp(g.uniform(ln(lo),ln(hi),k)); A=P**beta*np.exp(g.normal(0,.4,k)); A/=np.sqrt((A*A).sum()/2); wob=np.exp(wb*np.stack([slow(g,n,(12,1.),(60,1.)) for _ in(0,1)])); env=np.exp(ev*np.stack([slow(g,n,(30,1.),(150,1.)) for _ in(0,1)])-ev*ev); return _waves(n,P,g.uniform(0,2*np.pi,k),A,wob,env)
CW=.0050
def mW(g,n,Z,J,tr):
    m=CW*np.exp(g.normal(0,.25))*waves(g,n,34,18,1300,.18,.45,.5)*tr+.0006; s=.0325*np.exp(waves(g,n,46,3,2600,.02,.5,.0)*g.uniform(.38,.56)-.12); return m,s
@njit(cache=True)
def _value(Z,J,e,st,U,tr,al,ka,c,s0,bar,sl):
    n=len(Z); m=np.empty(n); s=np.empty(n); p=v=u=0.; q=.0; left=0; push=0.; heat=0.
    for d in range(n):
        v+=.0006+.010*e[d]+st[d]; gap=p-v; k=.0006-.0028*np.tanh(gap/.5)*.5; 
        if left>0: k+=push; left-=1
        elif abs(gap)>bar and U[0,d]<.035: left=int(3*np.exp(U[1,d]*3.)); push=-gap*(.35+.6*U[2,d])/left; u*=.2; heat+=1.2
        m[d]=k+tr[d]*u; s[d]=s0*sl[d]*min(.30+.95*abs(gap)/.4+30.*abs(u)+heat,5.)**.55; r=m[d]+s[d]*Z[d]+J[d]; p+=r; q=.93*q+.07*min(max(r,-.10),.10); u=(1-c)*u-ka*np.tanh(gap/.6)*.6+al*q; u=min(max(u,-.02),.02); heat=.93*heat+3.*min(abs(J[d]),.3)
    return m,s
CV=.0235
def mV(g,n,Z,J,tr):
    st=np.where(g.random(n)<8/365,g.normal(0,.13,n),0.); return _value(Z,J,g.standard_normal(n),st,g.random((3,n)),tr,CV*np.exp(g.normal(0,.2)),.00012*np.exp(g.normal(0,.4)),.045,.0335,g.uniform(.35,.8),np.exp(.24*slow(g,n,(14,1.),(200,1.))))
@njit(cache=True)
def _ledger(Z,J,tr,kd,s0,sl,act,pin):
    """w coins bought on day j at log price c. Winners are sold faster; the rate falls with the age of a coin"""
    n=len(Z); m=np.empty(n); s=np.empty(n); w=np.zeros(n+60); c=np.zeros(n+60); w[:60]=1/60.; p=0.; T0=.03; T1=.03; S0_=0.; rate=np.empty(n+60)
    for j in range(60): c[j]=Z[j]*.12
    for a in range(n+60): rate[a]=.12*(a+1.)**-.62+.0004
    for d in range(n):
        T=0.; A=0.; B=0.; near=0.; N_=d+60
        for j in range(N_):
            if w[j]<1e-7: continue
            g=p-c[j]; f=1+2.2*g/(.25+g) if g>0 else .35+.65/(1-9*g); y=w[j]*min(rate[N_-1-j]*f*act[d],.6); T+=y; w[j]-=y; h=min(max(g,-.4),.4); q=w[j]*rate[N_-1-j]; A+=q*h; B+=q
            if 0<=-g<.05: near+=q
        w[N_]=T; S=A/B; near/=B; S0_=.996*S0_+.004*S; T0=.75*T0+.25*T; T1=.995*T1+.005*T
        m[d]=.0006+kd*tr[d]*np.tanh((S-S0_)/.07)-pin*(near-.18); s[d]=s0*sl[d]*min(max(T0/T1,.15),6.)**.62; r=m[d]+s[d]*Z[d]+J[d]; p+=r; c[N_]=p-.5*r
    return m,s
CK=.0039
def mK(g,n,Z,J,tr): return _ledger(Z,J,tr,CK*np.exp(g.normal(0,.2)),.0345,np.exp(.25*slow(g,n,(9,.8),(260,1.))),np.exp(.30*slow(g,n,(20,1.),(120,1.))),.0015)
GEN=dict(W=mW,V=mV,K=mK); BACK=dict(W=(.024,.02),V=(.026,.03),K=(.030,.03))
def jumps(g,n,year=1.7): return np.where(g.random(n)<year*g.uniform(.4,1.6)/365,np.clip(.105*g.standard_t(4,n)*.7-.012,-.40,.24),0.)
def hand(tr): return .4+.6*np.minimum(tr,1.)                 # with a dead slow part less is handed back too, so that the path is near a random walk
def bitcoin(g,m,tr):
    n=LT; sh=(WE[np.arange(n)%7][:,None]*HF)*wander(g,n); E=sh*stu(g,4.1,24*n,9.).reshape(n,24); J=jumps(g,n); a,s=GEN[m](g,n,E.sum(1),J,tr); q=s[:,None]*sh; r=s[:,None]*E+(a/24)[:,None]; d=np.flatnonzero(J)
    for i in d: k=int(g.integers(1,9)); h=int(g.integers(0,25-k)); r[i,h:h+k]+=J[i]*g.dirichlet(np.full(k,1.))
    return back(r,*BACK[m],hand(tr)),q
@njit(cache=True)
def backg(x,on,k,k1,f):
    m=0.; y=0.
    for d in range(len(x)):
        if on[d]: x[d]-=f[d]*(k*m+k1*y); y=x[d]; m=.90*m+y
    return x
GS,GD=.0089,.34                                             # gold: swing of a session, size of its slow drift against Bitcoin's
def goldpath(g,m,tr):
    """gold's own drift and swing by day (session scale) from the same mechanism; the shocks are mixed with Bitcoin's later"""
    Z=stu(g,4.8,LT,6.); a,s=GEN[m](g,LT,Z,np.zeros(LT),tr); s=s/np.sqrt(np.mean(s*s)); k=GS*np.exp(g.normal(0,.09)); return (a-.0006)*GD*k/.0365*(7/5)**.5,k*s**.85*1.02,Z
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
    def __init__(s,g,m,tr,trg):
        r,q=bitcoin(g,m,tr); s.m=m; k=(.0365/max(np.sqrt(np.mean(np.minimum(np.abs(r[W0-200:].sum(1)),.2)**2)),.005))**.65; r=r*k; q=q*k; s.r=r; s.free=np.zeros(LT,bool); s.cu,s.cd=caps(g,LT); limits(s.r,s.free,HUP,HDN,s.cu,s.cd); s.h,s.l=wicks(s.r,q,g.random((2,LT,24)))
        s.add=np.zeros(LT); s.fset=np.full(LT,np.nan); s.bad=None; s.hurt=None; s.mult=1.; s.late=0; s.ev={}; s.crash=[]; s.stale=[]; s.ses=SES.copy(); s.kfix={}; s.plan=[]; s.tr=tr; s.trg=trg
        s.rho=np.clip(g.normal(.20,.07)+.14*slow(g,LT,(70,1.),(350,1.)),-.5,.7); s.gm,s.gv,s.gz=goldpath(g,m,trg); s.gd=g.normal(.115,.04)/252; s.gx=np.zeros(LT); s.goals=[]; s.glegs=[]; s.gtrend=1.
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
def shocks_in(o,p=.12,lo=.06,hi=.18):
    """each phase laid so far may hold one jump, up or down with equal chance, on any of its days; some of it may be given back"""
    g=o.g
    for a,b,_ in list(o.plan):
        if b-a>=8 and g.random()<p: sudden(o,int(g.integers(a,b)),float(g.choice([-1,1]))*g.uniform(lo,hi),max(g.uniform(-.6,.6),0.))
def levels(o,a,b,sd=.33,lo=5,hi=160):
    """the level of swing changes at once and stays for an irregular spell"""
    t=a-int(o.g.integers(0,40))
    while t<b: n=dur(o.g,lo,hi); swing(o,max(t,a),min(t+n,b),np.exp(o.g.normal(-sd*sd,sd))); t+=n
def corrections(o,a,b,yearly=.8,pbear=.17,deep=(.50,.78)):
    """falls inside a longer rise; most are made good in part or whole, about one in six becomes a bear market"""
    g=o.g; t=a+dur(g,10,400)
    while t<b-10:
        if g.random()<pbear: x=ln(1-g.uniform(*deep)); e=lay(o,t,t+dur(g,80,420),x,.5); e=lay(o,e,e+dur(g,60,400),-x*g.uniform(.1,.9),.8) if e<N-5 else e
        else: x=ln(1-g.uniform(.15,.38)); e=lay(o,t,t+dur(g,2,70),x,.4); e=lay(o,e,e+dur(g,10,220),-x*g.uniform(.3,1.2),.8) if e<N-5 else e
        t=e+int(g.exponential(365/yearly))+5
def goldlegs(o,G):
    """gold: trends of irregular length and sign, idle stretches, and false starts just over an old high; acts on the sessions"""
    g=o.g; S=np.flatnonzero(SES); y=G[S]; n=len(y); t=-int(g.integers(0,120)); u=.0085; tr=o.trg[S]
    while t<n-3:
        a=max(t,0); k=g.random(); s=max(y[max(a-60,0):a+20].std(),.004)
        if k<.44: L=dur(g,15,300); b=min(t+L,n); x=[(a,b,g.normal(.10,.50)*s*L**.5*(b-a)/L*tr[a],.85)]
        elif k<.74 and a>30:
            w=dur(g,20,250); c=np.cumsum(y[max(a-w,0):a]); gap=c.max()-c[-1]; L=dur(g,5,50); b=min(a+L,n); z=min(gap,2.2*s*L**.5)+g.uniform(.2,1.3)*s*min(L,20)**.5; e=min(b+dur(g,4,70),n); x=[(a,b,z,.5),(b,e,-z*g.uniform(.5,1.3),.5)]
        else: L=dur(g,10,160); b=min(t+L,n); x=[(a,b,0.,.75)]
        for p,q,z,keep in x:
            if q>p: f=prof(g,q-p); own=y[p:q].sum(); y[p:q]+=(z+(keep-1)*own)*f; o.glegs.append((p,q,z)); t=q
    G[S]=y; return G
# ================================================= the worlds
P={}
def world(w,fam): return lambda f:(P.__setitem__(w,(fam,f)),f)[1]
YR=N/365
@world('f01','sustained strong bull')
def _(o,g): phases(o,-40,N,g.uniform(.80,1.45)*(N+40)/365,g.uniform(.3,.8)); corrections(o,0,N,.7,.06,(.42,.60)); shocks_in(o)
@world('f02','slow bull')
def _(o,g): swing(o,-60,N,g.uniform(.48,.82)); phases(o,-40,N,g.uniform(.13,.36)*(N+40)/365,g.uniform(.1,.5)); corrections(o,0,N,.35,.10,(.40,.60)); shocks_in(o,.06,.04,.12); o.base*=.8
@world('f03','sustained bear')
def _(o,g):
    a=int(g.integers(-90,140)); b=min(a+dur(g,420,1090),N); x=ln(1-g.uniform(.60,.88)); phases(o,a,b,x,g.uniform(.3,.9)); shocks_in(o); levels(o,a,b,.22)
    if b<N-10: pace(o,b,N,g.uniform(-.25,.20),.6)
    o.base*=.6
@world('f04','gradual decline')
def _(o,g): swing(o,-60,N,g.uniform(.48,.85)); phases(o,-40,N,-g.uniform(.13,.50)*(N+40)/365,g.uniform(.1,.5)); shocks_in(o,.06,.04,.12); o.base*=.6
@world('f05','sideways')
def _(o,g): swing(o,0,N,g.uniform(.60,1.05)); untrend(o,0,N,g.uniform(.15,.55)); phases(o,0,N,g.uniform(-.28,.28),g.uniform(0,.35),.8,0.); shocks_in(o,.06)
@world('f06','repeated false breakouts')
def _(o,g):
    a=dur(g,2,90)
    while a<N-8:
        k=g.random()
        if k<.13: a=rel(o,a,a+span(g),g.uniform(.4,1.6),.6)
        elif k<.80:
            b=fakeout(o,a)
            if g.random()<.2 and b<N: sudden(o,int(g.integers(a,b)),float(g.choice([-1,1]))*g.uniform(.06,.17),g.uniform(0,.5))
            a=b
        else: a=rel(o,a,a+dur(g,5,150),g.normal(-.05,.5),.6)
        a=rel(o,a,a+dur(g,3,110),g.normal(0.,.3),.5) if a<N-8 else a
    pace(o,0,N,g.uniform(-.2,.3),.3)
@world('f07','sudden crashes')
def _(o,g):
    phases(o,-40,N,g.uniform(-.05,.65)*(N+40)/365,g.uniform(.2,.7))
    for d in dates(g,1+int(g.poisson(2.1))): sudden(o,d,fall(g),g.uniform(.1,.9)*(g.random()<.4),g.uniform(.01,.04)*(g.random()<.3)); trouble(o,d,dur(g,1,14),g.uniform(.2,.9)); alive(o,d)
    shocks_in(o,.06)
@world('f08','sudden recoveries')
def _(o,g):
    a=dur(g,2,120)
    while a<N-20:
        n=span(g); x=g.uniform(.2,.95)*min((n/80)**.5,1.4); a=lay(o,a,a+n,-x,.6)
        for _ in range(int(g.integers(1,4))):
            if a<N-8: sudden(o,a,g.uniform(.10,.32),g.uniform(-.1,.5)); a+=dur(g,2,20)
        if a<N: alive(o,a); a=lay(o,a,a+span(g),x*g.uniform(-.2,.8),.7)
@world('f09','V-shaped recoveries')
def _(o,g):
    a=dur(g,5,300)
    while a<N-20:
        x=-ln(1-g.uniform(.28,.60)); a=lay(o,a,a+dur(g,5,120),-x,.45); a=lay(o,a,a+dur(g,5,120),x*g.uniform(.7,1.3),.45) if a<N else a; a=rel(o,a,a+span(g),g.normal(.15,.6),.8) if a<N else a
@world('f10','repeated crash-and-recovery cycles')
def _(o,g):
    a=dur(g,3,100)
    while a<N-12:
        x=-ln(1-g.uniform(.24,.55))
        if g.random()<.5: q=g.uniform(.4,.8); sudden(o,a,-min(x*q,.40)); alive(o,a); a=lay(o,a+2,a+2+dur(g,5,80),-x*(1-q),.5)
        else: a=lay(o,a,a+dur(g,5,130),-x,.5)
        a=lay(o,a,a+dur(g,8,320),x*g.uniform(.65,1.35),.55) if a<N else a
        a=rel(o,a,a+dur(g,3,140),g.normal(.05,.5),.7) if a<N else a
@world('f11','extremely volatile')
def _(o,g): swing(o,-30,N,g.uniform(1.45,1.85)); o.wide=1.12; levels(o,0,N,.25); phases(o,-20,N,g.uniform(-.5,.65)*YR,g.uniform(.0,.6)); shocks_in(o,.15,.08,.24); o.base*=g.uniform(.8,1.6); o.edge*=.6
@world('f12','exceptionally calm then crash')
def _(o,g):
    a=dur(g,3,220)
    while a<N-40:
        n=min(dur(g,30,320),N-15-a); swing(o,a,a+n,g.uniform(.30,.58)); b=rel(o,a,a+n,g.normal(.5,.8),.6)
        if g.random()<.78:
            x=fall(g); sudden(o,b,x,g.uniform(.2,.9)*(g.random()<.35),g.uniform(.01,.06)*(g.random()<.4)); d=b+2
            while g.random()<.4 and d<N-20: d+=dur(g,1,20); sudden(o,d,ln(1-g.uniform(.06,.18))); d+=2
            trouble(o,b,min(d-b+dur(g,1,12),N-b),g.uniform(.3,1.)); alive(o,d-2); a=lay(o,d,d+dur(g,5,220),-x*g.uniform(-.7,1.1),.8) if d<N else d
        else: a=rel(o,b,b+span(g),g.normal(.2,1.),.8)
        a+=dur(g,15,400)
@world('f13','long period without profitable trends')
def _(o,g): n=dur(g,600,1400); a=int(g.integers(0,max(N-n,0)+1)); b=min(a+n,N); untrend(o,a,b,g.uniform(.6,1.)); pace(o,a,b,g.uniform(-.30,.18),.1)
@world('f14','rapidly changing regimes')
def _(o,g):
    a=-30
    while a<N:
        n=dur(g,5,120); swing(o,a,a+n,np.exp(g.normal(-.08,.45))); b=rel(o,a,a+n,g.normal(.05,1.),.6); A,B=ab(a,b); o.rho[A:B]=g.uniform(-.4,.7); o.gv[A:B]*=np.exp(g.normal(0,.28)); o.add[A:B]+=g.normal(0,.07); a=b
    shocks_in(o,.10)
@world('f15','Bitcoin up gold down')
def _(o,g): phases(o,-20,N,g.uniform(.38,1.)*YR,g.uniform(.1,.7)); corrections(o,0,N,.5,.10); shocks_in(o,.08); goldgoal(o,int(g.integers(-150,40)),N,-g.uniform(.12,.48)); o.rho-=g.uniform(.0,.35)
@world('f16','gold up Bitcoin down')
def _(o,g): phases(o,-20,N,-g.uniform(.15,.65)*YR,g.uniform(.1,.7)); shocks_in(o,.08); goldgoal(o,int(g.integers(-150,40)),N,g.uniform(.22,.85)); o.rho-=g.uniform(.0,.35); o.base*=.6
@world('f17','both up')
def _(o,g): phases(o,-20,N,g.uniform(.38,.95)*YR,g.uniform(.1,.7)); corrections(o,0,N,.5,.10); shocks_in(o,.08); goldgoal(o,int(g.integers(-150,40)),N,g.uniform(.22,.80)); o.rho+=g.uniform(0,.25)
@world('f18','both crash together')
def _(o,g):
    for d in dates(g,1+int(g.poisson(1.2)),30,N-40,50):
        goldgoal(o,d-dur(g,20,220),d,g.uniform(-.02,.18),.6); A,B=ab(d-3,d+dur(g,15,170)); o.rho[A:B]=g.uniform(.45,.85); o.gv[A:B]*=g.uniform(1.3,2.2); x=fall(g); sudden(o,d,x,0.,g.uniform(.025,.09)); trouble(o,d,dur(g,2,18),g.uniform(.4,1.)); alive(o,d)
        e=d+2+dur(g,8,320); lay(o,d+2,e,x*g.uniform(-.6,1.1),.7); goldgoal(o,d+3,e,-g.uniform(.00,.20),.5)
@world('f19','correlations change unexpectedly')
def _(o,g):
    a=-60
    while a<N: n=span(g); A,B=ab(a,a+n); o.rho[A:B]=g.choice([-1,1],p=(.42,.58))*g.uniform(.25,.88); o.gv[A:B]*=np.exp(g.normal(.05,.25)); a+=n
@world('f20','negative funding for long')
def _(o,g):
    a=dur(g,5,320); pace(o,0,N,g.uniform(-.25,.4),.7)
    while a<N-30: n=dur(g,110,800); A,B=ab(a,a+n); o.fset[A:B]=-g.uniform(.02,.30)*np.exp(.5*slow(g,B-A,(8,1.),(40,1.))-.12); a+=n+dur(g,40,500)
    o.base*=.6; o.resk=g.uniform(-.2,.6)
@world('f21','abrupt increase in trading costs')
def _(o,g):
    a=dur(g,20,650)
    while a<N-10: n=N-a if g.random()<.45 else min(dur(g,50,700),N-a); costs(o,a,n,np.maximum(g.uniform(1.8,6.)*np.exp(.2*slow(g,n,(10,1.),(60,1.))),1.)); a+=n+dur(g,30,400)
    pace(o,0,N,g.uniform(-.1,.5),.8)
@world('f22','liquidity shortage and wide spreads')
def _(o,g):
    for d in dates(g,3+int(g.poisson(5)),5,N-8):
        n=min(dur(g,3,110),N-d); swing(o,d,d+n,g.uniform(1.,1.45)); costs(o,d,n,1+g.uniform(.8,7.)*g.uniform(.4,1.3,n)); slowpoke(o,d,n,g.uniform(.2,.9))
        if g.random()<.4: sudden(o,d+int(g.integers(0,n)),ln(1-g.uniform(.08,.25))if g.random()<.7 else g.uniform(.08,.2),g.uniform(0,.8))
    o.edge*=g.uniform(.1,.7); o.late=int(g.random()<.25)
@world('f23','exchange failure')
def _(o,g):
    d=int(g.integers(20,N-40)); d+=int(np.argmax(SES[W0+d:W0+d+7])); x=ln(1-g.uniform(.08,.36))
    if g.random()<.75: sudden(o,d,x,0.,g.uniform(.005,.05)*(g.random()<.4))
    o.kfix[W0+d]=(-g.uniform(.05,.30),); o.ev=dict(ev=24*(S0+d)+int(g.integers(0,24)),phi=g.uniform(.15,.60),evK=g.uniform(.1,.45),delay=int(dur(g,30,240))); costs(o,d,dur(g,4,45),g.uniform(2.,6.)); slowpoke(o,d,dur(g,2,30),.7); o.add[W0+d:W0+d+dur(g,5,60)]-=g.uniform(.1,.5); alive(o,d); lay(o,d+3,d+3+span(g),x*g.uniform(-.8,1.3),.8)
@world('f24','forced liquidation and collateral shortage')
def _(o,g):
    for d in dates(g,2+int(g.poisson(2.5)),10,N-12,12):
        lay(o,d-dur(g,5,100),d,-g.uniform(.03,.40),.7); x=ln(1+min(.12+g.gamma(2.,.075),.50)); sudden(o,d,x,g.uniform(0,.9))
        if g.random()<.5: sudden(o,d+dur(g,2,9),x*g.uniform(.3,.8),g.uniform(0,.8))
        n=dur(g,5,90); A,B=ab(d-3,d+n); o.add[A:B]-=g.uniform(.15,.8)*np.linspace(1,.2,B-A); costs(o,d,dur(g,1,9),g.uniform(1.5,5.)); alive(o,d)
        if g.random()<.45: sudden(o,d+3+dur(g,1,30),ln(1-g.uniform(.10,.32)),g.uniform(0,.4))
@world('f25','missing data and delayed decisions')
def _(o,g):
    for d in dates(g,5+int(g.poisson(9)),3,N-8,4): o.stale.append((24*(W0+d)+int(g.integers(0,24)),dur(g,2,48)))
    for d in dates(g,2+int(g.poisson(3)),3,N-30,20): slowpoke(o,d,dur(g,5,170),g.uniform(.4,1.))
    for d in dates(g,2+int(g.poisson(4)),3,N-20,10): o.ses[W0+d:W0+d+dur(g,2,12)]=False
    o.late=int(g.random()<.4)
@world('f26','several severe conditions at once')
def _(o,g):
    d=int(g.integers(20,N-160)); n=dur(g,60,520); e=min(d+n,N); corrections(o,0,d,.6,.1); x=ln(1-g.uniform(.45,.78)); swing(o,d+2,e,g.uniform(1.,1.3)); phases(o,d+2,e,x*.65,g.uniform(.2,.7)); sudden(o,d,fall(g),0.,g.uniform(.0,.08)); goldgoal(o,d+3,d+n,-g.uniform(.0,.30),.5); A,B=ab(d,d+n); o.rho[A:B]=g.uniform(.3,.75); trouble(o,d,dur(g,10,120),g.uniform(.4,1.))
    if g.random()<.7: o.fset[A:B]=-g.uniform(.03,.35)
    if g.random()<.6: sudden(o,d+dur(g,10,n),ln(1-g.uniform(.10,.28)),0.,g.uniform(0,.04))
    if g.random()<.5: sudden(o,d+dur(g,8,n),ln(1+g.uniform(.12,.40)),g.uniform(.3,1.))
    costs(o,d,min(n+dur(g,10,300),N-d),g.uniform(1.5,4.))
    if g.random()<.4: q=int(g.integers(d,min(d+n,N-10))); o.ev=dict(ev=24*(S0+q)+int(g.integers(0,24)),phi=g.uniform(.15,.55),evK=g.uniform(.1,.45),delay=int(dur(g,30,160)))
    if g.random()<.5:
        for _ in range(int(g.integers(1,4))): e=fakeout(o,e) if e<N-8 else e
    if g.random()<.4: o.stale.append((24*(W0+d+dur(g,1,40)),dur(g,3,60)))
@world('o1','ordinary, like the past')
def _(o,g): pace(o,0,N,g.normal(.30,.15),.70)
@world('o2','ordinary, mature and slower')
def _(o,g): swing(o,-W0,N,g.uniform(.52,.78)); pace(o,0,N,g.normal(.10,.08),.60); o.base*=.75; o.edge*=.6
WORLDS={w:dict(family=P[w][0]) for w in P}
def history(w,h,mech=None,tr=None,trg=None,body=None):
    """tr, trg: strength of the predictable slow part by day, Bitcoin and gold (1 = usual); only exam5long uses them"""
    m=mech or MECH[h%3]; s=[SEED,zlib.crc32(('fifth bank '+w).encode()),h,ord(m)]; one=np.ones(LT); o=Hist(np.random.default_rng(s),m,one if tr is None else tr,one if trg is None else trg); g=o.g=np.random.default_rng(s+[53]); o.base=float(np.clip(g.lognormal(ln(.090),.40),.03,.22)); o.edge=float(np.clip(g.lognormal(-.22,.40),.2,1.8)); o.resk=1.; o.wide=1.; (body or P[w][1])(o,g)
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
    v=np.sqrt(ew(np.minimum(np.abs(D),.2)**2,8)); z=np.clip(D/np.r_[v[0],v[:-1]],-3.5,3.5); G=np.where(SES,o.gd+o.gm+o.gv*(o.rho*z+np.sqrt(1-np.minimum(o.rho**2,.95))*o.gz),0.); G=backg(G,SES,.015,.06,hand(o.trg)); G=goldlegs(o,G)
    for a,b,x,keep in o.goals:
        A,B=ab(a,b); y=np.flatnonzero(SES[A:B])+A
        if len(y): f=G[y]**2+.00002; f*=g.standard_gamma(1.5,len(y)); f/=f.sum(); X=x*(B-A)/max(b-a,1)+(keep-1)*G[y].sum(); G[y]+=X*(.4*f+.6*prof(g,len(y)))
    G=np.clip(G,-.056,.05)+o.gx
    j=np.flatnonzero(o.ses); e=np.minimum(np.searchsorted(j,np.arange(LT)),len(j)-1); G=np.bincount(j[e],G,LT)                                                      # closed sessions: the move comes at the next open one
    o.g=G; o.hh,o.ll=o.h,o.l; o.ir=bills(g); q=g.standard_normal(LT+1); o.res=o.ir+o.resk*.007/365+.00074*(q[1:]-.27*q[:-1]); o.glow=np.where(o.ses,np.maximum(np.minimum(o.g,0)-.0052*g.exponential(.6,LT),-.14),0.)
    f=funding(g,np.clip(D,-.3,.3),o.base); f=np.clip(np.where(np.isnan(o.fset),f,o.fset+.03*ar1(g.standard_normal(LT),.8))+o.add,-1.,1.4); return o,dict(fund=f[PRE:],mult=o.mult,late=o.late,bad=o.bad,ev=o.ev,hurt=o.hurt)
def make(world,h,mech=None): o,x=history(world,h,mech); return finish(o,x),x
