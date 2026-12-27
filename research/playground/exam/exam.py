"""HIDDEN EXAM, PLAYGROUND-1. Not to be opened by the coordinator before the corrections are frozen. Paper research.
from exam import WORLDS,make; M,x=make(world,h); then academy/run.py's one(M,x,version,switches,cache).
History h uses mechanism MECH[h % 5]: take a multiple of 5 histories. make(world,h,mech) picks one.
V two-valley mood: a mood variable jumps between two stable states over a barrier whose height itself wanders; swing answers past moves of 1, 5, 25 and 150 days (threshold, leverage)
W wavelet trees: real daily moves since October 2015 taken apart into ten scales, the coefficient trees re-drawn, then re-ranked to the real spread of daily moves
Q order flow: hidden large orders with Pareto lifetimes push a price through a book whose depth is eaten by its own moves
L learning: investors learn an unseen growth rate from irregular news; prices answer with a power-law delay; swing is fractional noise; a liquidity factor shared with gold
S stories: buying waves that spread and die out like an epidemic (new believers buy, tired ones sell)
Real data only through gen, cut at 30 June 2025."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/academy')
import zlib,numpy as np,pandas as pd,base,gen
from gen import PRE,DT,LT,S0,W0,CAL,RD,REAL,hR,finish
from numba import njit
from types import SimpleNamespace as NS
SEED=640231; N=LT-W0; MECH='VWQLS'; ln=np.log; H=24*LT
FULL=pd.date_range(CAL[0]-pd.Timedelta(days=PRE),CAL[-1]); SES=np.asarray(FULL.isin(REAL.g.index)); WD=np.array([1.07,1.04,1.06,1.05,1.04,.80,.88])[np.arange(LT)%7]
_h=np.array([86,84,81,70,70,66,69,70,74,73,82,72,84,89,94,85,88,78,73,77,79,84,80,85.]); HF=_h/np.sqrt((_h**2).sum())
# ------------------------------------------------ small tools
@njit(cache=True)
def ou(e,phi):
    o=np.empty(len(e)); x=e[0]; s=(1-phi*phi)**.5
    for i in range(len(e)):
        if i: x=phi*x+s*e[i]
        o[i]=x
    return o
_K=np.fft.rfftfreq(4096); _K[0]=_K[1]
def frac(rng,h):
    """long-memory noise, unit variance, spectrum f^(1-2h)"""
    a=_K**(.5-h); z=(rng.standard_normal(len(_K))+1j*rng.standard_normal(len(_K)))*a; z[0]=0; x=np.fft.irfft(z,4096); return x[:LT]*np.sqrt(4096**2/(4*(a[1:]**2).sum()))
def tt(rng,nu,n,cap=12.): return np.clip(rng.standard_normal(n)/np.sqrt(rng.standard_gamma(nu/2,n)*2/(nu-2)),-cap,cap)
def hours(rng,s,mu,nu=3.6,hv=.45,day=5.):
    """hour moves for day swings s and day drifts mu; busy and dull hours, busy and dull days"""
    q=np.exp(hv*ou(rng.standard_normal(H),.86).reshape(LT,24)-hv*hv); f=np.sqrt((day-2)/(2*rng.standard_gamma(day/2,LT))); sh=(s*WD*np.minimum(f,2.5))[:,None]*HF*q; return sh*tt(rng,nu,(LT,24))+(mu/24)[:,None],sh
@njit(cache=True)
def hilo(r,s,u,v):
    n=len(r); hi=np.empty(n); lo=np.empty(n)
    for i in range(n): a=r[i]*r[i]; w=1.6*s[i]*s[i]+1e-10; hi[i]=.5*(r[i]+np.sqrt(a-w*np.log(u[i]+1e-12))); lo[i]=.5*(r[i]-np.sqrt(a-w*np.log(v[i]+1e-12)))
    return hi,lo
# ------------------------------------------------ V two-valley mood
@njit(cache=True)
def _V(e,z,a,u,s0):
    n=len(e); y=.9 if u<.6 else -.9; mu=np.empty(n); s=np.empty(n); v0=s0*s0; m1=m2=m3=m4=v0; j=0.
    for i in range(n):
        y0=y; y+=.055*a[i]*(y-y*y*y)+.0024+.155*e[i]; y=min(max(y,-1.7),1.7)
        x=.13*v0+.09*m1+.25*m2+.24*m3+.21*m4; x*=1+.25*(1-min(y*y,1.)); j*=.75
        if y0>0 and y<=0: j=.8
        s[i]=np.sqrt(x*(1+j)); mu[i]=.0049*y+.0001; d=mu[i]+s[i]*z[i]; w=min(d*d,25*v0)*(1.18 if d<0 else .78)
        m1=w; m2+=(w-m2)*.25; m3+=(w-m3)*.055; m4+=(w-m4)*.0085
    return mu,s
def mV(rng):
    a=np.exp(.75*ou(rng.standard_normal(LT),.996)); z=tt(rng,4.2,LT,8.); mu,s=_V(rng.standard_normal(LT),z,a,rng.random(),.0410*np.exp(rng.normal(0,.12))); q=np.exp(.33*ou(rng.standard_normal(H),.86).reshape(LT,24)-.11); sh=s[:,None]*HF*q*WD[:,None]; n=sh*tt(rng,4.8,(LT,24)); w=sh*sh; r=n+(w/w.sum(1)[:,None])*((s*z*WD+mu)-n.sum(1))[:,None]; return r,sh,s*z/.0365,.20
# ------------------------------------------------ W wavelet trees of real days
_c=np.array([.6830127,1.1830127,.3169873,-.1830127])/2**.5; _g=np.array([_c[3],-_c[2],_c[1],-_c[0]]); LV=9
_rd=hR.sum(1)[RD.get_loc(pd.Timestamp('2015-10-05')):]; _rd=_rd-_rd.mean(); SORT=np.sort(_rd)
def _dwt(x):
    D=[]
    for _ in range(LV): n=len(x); i=(2*np.arange(n//2)[:,None]+np.arange(4))%n; D.append(x[i]@_g); x=x[i]@_c
    return x,D
_TR=[_dwt(_rd[k:k+2048]) for k in np.linspace(0,len(_rd)-2048,7).astype(int)]; TD=[np.array([t[1][l] for t in _TR]).ravel() for l in range(LV)]; TA=np.array([t[0] for t in _TR]).ravel()   # level l has 7 x 2048/2^(l+1) coefficients
@njit(cache=True)
def _idwt(a,d,c,g):
    n=len(a); x=np.zeros(2*n)
    for i in range(n):
        for k in range(4): x[(2*i+k)%(2*n)]+=a[i]*c[k]+d[i]*g[k]
    return x
def mW(rng):
    x=rng.choice(TA,4)*1.; src=rng.integers(0,28,4)
    for l in range(LV-1,-1,-1):
        n=2048>>(l+1); m=len(TD[l])
        if l<LV-1: src=(2*np.repeat(src,2)+np.tile([0,1],len(src))); u=rng.random(n)<(.18 if l>4 else .03); src=np.where(u,rng.integers(0,m,n),src)
        d=TD[l][src]*(1.30 if l>=6 else 1.12 if l>=4 else 1.)*(rng.choice([-1.,1.],n) if l<4 else np.where(rng.random(n)<.8,1.,-1.)); x=_idwt(x,d,_c,_g)
    d=x[100:100+LT]; e=d+rng.normal(0,.003,LT); k=np.argsort(np.argsort(e)); amp=np.interp((k+.5)/LT,np.linspace(0,1,len(SORT)),SORT); y=.35*d+.65*amp; y=y*np.exp(rng.normal(-.02,.12))+.00115+rng.normal(0,.0005)
    v=np.sqrt(ou2(np.abs(y)**2)); q=np.exp(.33*ou(rng.standard_normal(H),.86).reshape(LT,24)-.11); sh=v[:,None]*HF*q; n=sh*tt(rng,4.8,(LT,24)); w=sh*sh; w/=w.sum(1)[:,None]; r=n+w*(y-n.sum(1))[:,None]; return r,sh,y/.036,.17
@njit(cache=True)
def ou2(q):
    n=len(q); a=q.copy(); b=q.copy()
    for i in range(1,n): a[i]=.75*a[i-1]+.25*q[i]
    for i in range(n-2,-1,-1): b[i]=.75*b[i+1]+.25*q[i]
    return .5*(a+b)+1e-6
# ------------------------------------------------ Q order flow and depth
@njit(cache=True)
def _Q(t0,life,size,sg,z,e,hf,c1,sv):
    n=len(z); F=np.zeros(n+1); A=np.zeros(n+1)
    for k in range(len(t0)):
        a=max(t0[k],0); b=min(t0[k]+life[k],n)
        if b>a: F[a]+=sg[k]*size[k]; F[b]-=sg[k]*size[k]; A[a]+=size[k]; A[b]-=size[k]
    r=np.empty(n); s=np.empty(n); f=0.; a=0.; dep=1.; slow=0.; Am=0.
    for i in range(n): a+=A[i]; Am+=a/n
    a=0.; q=0.
    for i in range(n):
        f+=F[i]; a+=A[i]; act=a/Am; s[i]=sv*hf[i%24]*np.sqrt(.18+.82*act)/dep; x=c1*f/Am/max(dep,.55)+s[i]*z[i]-.10*q; q=.9*q+x-c1*f/Am/max(dep,.55) if abs(x)>5*s[i] else .9*q; r[i]=x
        slow=.9997*slow+.0085*e[(i*7)%n]; slow=min(max(slow,-.40),.6); base=np.exp(slow); dep+=.010*(base-dep)+.012*e[i]*dep; dep-=.9*dep*min(max(abs(x)-.012,0.)*2.8,.35); dep=min(max(dep,.33*base),2.2*base)
    return r,s
def mQ(rng):
    m=5200; t0=rng.integers(-24*500,H,m); life=np.minimum(30*rng.random(m)**(-1/1.22),24*420).astype(np.int64); size=np.exp(.7*rng.standard_normal(m)); sg=np.where(rng.random(m)<.528+rng.normal(0,.012),1.,-1.)
    r,s=_Q(t0,life,size,sg,tt(rng,3.2,H,14.),rng.standard_normal(H),HF,.00058,.0300*np.exp(rng.normal(0,.10))); r=r.reshape(LT,24)*WD[:,None]; s=s.reshape(LT,24)*WD[:,None]; return r,s,r.sum(1)/.036,.17
# ------------------------------------------------ L learning about unseen growth
_ker=(np.arange(1,121)+3.)**-1.25; _ker/=_ker.sum()
def mL(rng):
    n=LT+120; news=rng.random(n)<1/9.; big=rng.random(n)<1/110.; g=np.zeros(n); lvl=rng.normal(0,1)
    for i in np.flatnonzero(big): g[i]=1
    lv=np.r_[lvl,rng.normal(.10,1.05,int(big.sum()))][np.cumsum(big)]                      # the unseen growth rate, one level until it changes
    sup=np.where(news,.0190*lv+.022*tt(rng,3.5,n,7.),0.)                                     # what each piece of news says about it
    slow=np.convolve(sup,_ker)[120:n]; f=ou(tt(rng,5.,LT),.12); s=.0325*np.exp(.60*frac(rng,.95)-.26+rng.normal(0,.10))*np.where(news[120:],1.35,1.); mu=.0008+.95*slow+.0016*frac(rng,.80)
    r,sh=hours(rng,s,mu,5.5,.30,5.5); i=np.flatnonzero(news[120:]); r[i,rng.integers(6,22,len(i))]+=.55*sup[120:][i]; return r+(.30*s*f)[:,None]*HF**2,sh,1.6*f+.35*r.sum(1)/.036,.17
# ------------------------------------------------ S spreading stories
@njit(cache=True)
def _S(t0,b,gm,w,sg,n,u):
    F=np.zeros(n); A=np.zeros(n)
    for k in range(len(t0)):
        S=1.; I=.012; j=0.
        for i in range(t0[k],n):
            x=b[k]*gm[k]*S*I*u[i]; y=gm[k]*I; S-=x; I+=x-y; 
            if i>=0: F[i]+=sg[k]*w[k]*(x-.72*y); A[i]+=w[k]*(I+3*x)
            if I<1e-4: break
    return F,A
def mS(rng):
    t=[];a=-500
    while a<LT: t.append(a); a+=int(rng.exponential(48))+1
    k=len(t); gm=np.exp(rng.uniform(ln(1/110),ln(1/5),k)); b=rng.uniform(1.5,4.5,k); w=.50*np.exp(.55*rng.standard_normal(k)); sg=np.where(rng.random(k)<.66,1.,-1.); F,A=_S(np.array(t),b,gm,w,sg,LT,np.exp(.35*rng.standard_normal(LT)))
    s=.0250*np.sqrt(.55+3.2*A)*np.exp(.30*ou(rng.standard_normal(LT),.985)+.20*ou(rng.standard_normal(LT),.85)-.065+rng.normal(0,.08)); r,sh=hours(rng,s,F*.72+.0004,5.5,.30,5.); return r,sh,r.sum(1)/.036,.17
@njit(cache=True)
def spring(r,thr,k,part,u):
    """thin books: a fast fall overshoots and most of the overshoot is back within hours"""
    q=0.; o=np.empty(len(r))
    for i in range(len(r)):
        b=.32*q; q-=b; x=0.
        if r[i]<-thr: x=k*(r[i]+thr); q-=x*(part if u[i]<.85 else 0.)
        o[i]=r[i]+x+b
    return o
GEN=dict(V=mV,W=mW,Q=mQ,L=mL,S=mS)
# ------------------------------------------------ gold, bills, funding, crash orders
def goldmove(rng,zb,rho):
    s=.0084*np.exp(.30*frac(rng,.9)-.05+rng.normal(0,.08)); mu=rng.normal(.105,.05)/252+.00062*ou(rng.standard_normal(LT),.990); return np.where(SES,mu+s*(rho*np.clip(zb,-3.5,3.5)+(1-rho*rho)**.5*tt(rng,4.6,LT,6.)),0.)
def bills(rng):
    k=int(rng.integers(3,9)); t=np.r_[0,np.sort(rng.integers(1,LT,k)),LT]; v=np.r_[rng.choice([.0005,.01,.025,.045,.053]),rng.uniform(.0005,.055,k+1)]; v[1:]=.5*v[1:]+.5*v[:-1]; return np.interp(np.arange(LT),t,v)/365
def funding(rng,d):
    c=np.r_[np.zeros(31),np.cumsum(np.clip(d,-.5,.5))]; m30=c[31:]-c[1:-30]; m5=c[31:]-c[26:-5]; b=np.clip(rng.lognormal(ln(.085),.55),.015,.28); return np.clip(b+.30*m30+.30*m5+.05*ou(rng.standard_normal(LT),.94),-.9,1.6)
@njit(cache=True)
def bids(r,ll,hh,step,wt,keep):
    """own model of the crash orders: resting bids under the highest hour of the last six; sold two fifths of the way back up or at the market after `keep` hours. kd day result, km worst mark, per crash dollar"""
    n=len(r); D=n//24; kd=np.zeros(D); km=np.zeros(D); m=len(step); inn=np.zeros(m); F=np.zeros(m); X=np.zeros(m); t=np.zeros(m); c=0.; last=np.zeros(6); cash=0.; old=0.; low=0.; fil=False
    for i in range(n):
        last[i%6]=c; top=last.max(); L=c+min(ll[i],r[i],0.); U=c+max(hh[i],r[i],0.); mk=0.; act=False
        for k in range(m):
            if inn[k]==1:
                t[k]+=1; mk+=wt[k]*(np.exp(L-F[k])-1); act=True
                if U>=X[k]: cash+=wt[k]*(np.exp(X[k]-F[k])-1.0015); inn[k]=0; t[k]=-18
                elif t[k]>=keep: cash+=wt[k]*(np.exp(c+r[i]-F[k])-1.003); inn[k]=0; t[k]=-18
            elif t[k]<0: t[k]+=1
            elif L<top-step[k]: inn[k]=1; F[k]=min(top-step[k],c); X[k]=F[k]+.5*(top-F[k]); t[k]=0; mk+=wt[k]*(np.exp(L-F[k])-1); act=fil=True
        if act: low=min(low,mk+cash-old)
        c+=r[i]
        if i%24==23:
            v=cash; o=0.
            for k in range(m):
                if inn[k]==1: v+=wt[k]*(np.exp(c-F[k])-1); o+=wt[k]
            d=i//24; kd[d]=max(v-old,-.9); km[d]=min(kd[d],max(1.4*low-(.04 if fil or o>0 else 0.),-.95)); old=v; low=0.; fil=False
    return kd,km
ST=np.array([.055,.09,.14,.21,.32]); WT=np.array([.12,.18,.22,.24,.24])
# ------------------------------------------------ tools for the worlds; days count 0..N-1 from the first counted day
class Hist:
    def __init__(s,rng,m):
        s.g=rng; s.m=m; r,sh,zb,rho=GEN[m](rng); s.r=np.clip(spring(r.ravel(),.028,.50,1.75,rng.random(H)).reshape(LT,24),-.5,.45); D=s.r.sum(1); s.r*=(np.clip(D,-.45,.26)/np.where(D==0,1.,D))[:,None]; s.h,s.l=[q.reshape(LT,24) for q in hilo(s.r.ravel(),sh.ravel(),rng.random(H),rng.random(H))]; s.gold=goldmove(rng,zb,rho); s.k=np.ones(LT); s.addf=np.zeros(LT); s.bad=None; s.hurt=None; s.mult=1.; s.late=0; s.ev={}; s.kcut=None; s.wrong=[]
def dur(g,a,b): return max(int(round(np.exp(g.uniform(ln(a),ln(b))))),1)
def fair(o,a=0,b=N,drift=0.):
    """every block of six hours (the grid on which the books look) is kept or turned upside down by a coin toss, then the convexity is taken out: the expected simple move of each block, given all before it, is drift/4 (drift by the day)"""
    A,B=W0+a,W0+b; n=4*(B-A); f=o.g.random(n)<.5; r=o.r[A:B].reshape(n,6); h=o.h[A:B].reshape(n,6).copy(); l=o.l[A:B].reshape(n,6).copy(); r[f]*=-1; h[f],l[f]=-l[f],-h[f]; r-=((ln(np.cosh(r.sum(1)))-drift/4)/6)[:,None]; o.r[A:B]=r.reshape(-1,24); o.h[A:B]=h.reshape(-1,24); o.l[A:B]=l.reshape(-1,24)
def swing(o,a,b,k): A,B=W0+a,W0+min(b,N); o.r[A:B]*=k; o.h[A:B]*=k; o.l[A:B]*=k
def lead(o,a,b,x,w=.6):
    """the days a..b together move by log x plus w times their own; a few days carry much of it, more so in some legs than in others"""
    b2=min(b,N)
    if b2<=a: return b2
    A,B=W0+a,W0+b2; n=b2-a; S=o.r[A:B].sum(); k=np.exp(o.g.uniform(ln(.15),ln(1.5))); q=np.repeat(o.g.standard_gamma(.9,n//9+1)+.2,9)[:n]*(o.g.standard_gamma(k,n)/k+.1); t=x*n/(b-a)+(w-1)*S; y=t*q/q.sum(); c=max(.13,1.3*abs(t)/n)
    for _ in range(4): z=np.clip(y,-c,c); y=z+(t-z.sum())/n
    o.r[A:B]+=(y/24)[:,None]; return b2
def lumps(o,d,h,hrs,x,al=.5):
    i=24*(W0+d)+h+np.arange(hrs); i=i[i<H]; o.r.reshape(-1)[i]+=x*o.g.dirichlet(np.full(len(i),al))
def black(o,d,x,gold=True,gap=None):
    """day d falls by log x in all, part of it in a single hour"""
    g=o.g; D=W0+d; o.r[D]*=.5; x=x-o.r[D].sum(); p=g.uniform(.3,.6) if gap is None else gap; h=int(g.integers(0,20)); o.r[D,h]+=p*x; o.r[D,h:]+=(1-p)*x*g.dirichlet(np.full(24-h,.5)); o.l[D]=np.minimum(o.l[D],np.minimum(o.r[D],0)*1.12); 
    if gold:
        j=D+int(np.argmax(SES[D:D+7])); o.gold[j]=ln(1-g.uniform(.02,.09)); o.gold[j+1:j+15]-=np.where(SES[j+1:j+15],g.uniform(0,.006),0)
def after(o,d,g,n=None):
    """aftershocks: bigger moves that die away as a power of time"""
    n=n or dur(g,15,90); t=np.arange(1,n+1); k=1+g.uniform(.7,1.8)*(1+t/4.)**-.8; A=W0+d+1; B=min(A+n,LT); k=np.maximum(np.minimum(k[:B-A],2.6/o.k[A:B]),1.); o.k[A:B]*=k; k=k[:,None]; o.r[A:B]*=k; o.h[A:B]*=k; o.l[A:B]*=k
def trouble(o,d,n,g):
    """thin markets: late, dear, funding under zero"""
    A=S0+d; B=min(A+n,DT); o.bad=np.zeros(DT,bool) if o.bad is None else o.bad; o.hurt=np.ones(DT) if o.hurt is None else o.hurt; o.bad[A:B]|=g.random(B-A)<.6; o.hurt[A:B]=np.maximum(o.hurt[A:B],g.uniform(2,9,B-A)); o.addf[PRE+A:PRE+B]-=g.uniform(.1,.6)
def wrong(o,k,g): o.wrong+=[(int(g.integers(5,N-5))*24+6*int(g.integers(0,4)),g.choice([-1,1])*g.uniform(.08,.40)) for _ in range(k)]      # a false price at one decision hour, gone an hour later
def goldpace(o,a,b,x): A,B=W0+a,W0+min(b,N); s=SES[A:B]; o.gold[A:B]+=np.where(s,x/252,0.)
def wander(o,a,b,k):
    """a level that pulls the price back, itself moving; k = how wide"""
    A,B=W0+a,W0+b; d=o.r[A:B].sum(1); o.r[A:B]+=((_pull(d-d.mean(),o.g.standard_normal(B-A),k,o.g.uniform(.006,.022),o.g.random(B-A))-d.mean())/24)[:,None]
@njit(cache=True)
def _pull(d,e,k,p,u):
    n=len(d); o=np.empty(n); x=0.; lv=0.; q=p
    for i in range(n):
        if u[i]<1/90.: q=p*np.exp(2.2*(u[i]*90-.5)); lv+=k*e[i]                             # the pull and the level change at irregular dates
        y=x-lv; o[i]=-q*y-.25*q*y*y*y/(k*k); x+=d[i]+o[i]
    return o
# ---- events that answer the 30-day signal
@njit(cache=True)
def _false(d,a,b,pf,need,size,u,mode,wt):
    """d day moves of the whole history (changed in place). After each upward crossing of the 30-day signal: a failure with chance pf (pull back after a wait), which is regained later while the signal is off.
    mode 1: after need[k] failures in a row the next crossing starts a real trend. Returns the day shifts."""
    n=len(d); add=np.zeros(n); c=np.zeros(n+1)
    for i in range(n): c[i+1]=c[i]+d[i] if i<a else 0.
    k=0; cnt=0; free=a; debt=0.; j=0; was=True; rp=0.
    for i in range(a,b):
        sig=c[i]>c[i-30]
        if sig and not was and i>=free and j<len(u)-1:
            q=u[j]; j+=1
            if mode==1 and cnt>=need[k]:
                L=np.exp(np.log(55.)+q[0]*np.log(420./55.)); L=int(L); x=np.log(1.7)+q[1]*np.log(5.5/1.7); g=.5+q[2]
                for t in range(i,min(i+L,b)): add[t]+=x/L*(g+2*(1-g)*(t-i)/L)
                free=i+L+int(10+80*q[3]); y=x*(.10+.55*q[4]); m=int(6+60*q[5]**2)
                for t in range(i+L,min(i+L+m,b)): add[t]-=y/m
                cnt=0; k+=1; debt=0.
            elif q[0]<pf:
                w=int(np.exp(q[1]*np.log(14.))); m=int(np.exp(np.log(2.)+q[2]*np.log(14.))); x=size*(.35+1.5*q[3]**1.5)
                for t in range(i,min(i+w,b)): add[t]+=.18*x/w
                for t in range(i+w,min(i+w+m,b)): add[t]-=1.10*x/m
                free=i+w+m; debt+=x*(.75+.45*q[4]); rp=.02+.10*q[5]*q[5]; cnt+=1
            else: cnt=0; free=i+5
        if i>=free and not sig and debt>0: y=min(rp*debt+.001,debt); add[i]+=y; debt-=y
        add[i]=min(max(add[i]*wt[i],-.15),.13); was=sig; c[i+1]=c[i]+d[i]+add[i]
    return add
def false_starts(o,a,b,pf,size,mode=0,need=(3,9)):
    g=o.g; A=_false(o.r.sum(1),W0+a,W0+b,pf,g.integers(need[0],need[1]+1,40).astype(np.float64),size,g.random((400,6)),mode,np.minimum(g.standard_gamma(.4,LT)/.4,5.)*.93+.1); o.r+=(A/24)[:,None]
@njit(cache=True)
def _lott(d,a,b,q,J,u,e):
    """fair but lopsided: for a random time after a crossing each day carries either a small loss or, seldom, a jump; its expected simple move is zero every day"""
    n=len(d); add=np.zeros(n); c=np.zeros(n+1); hv=np.zeros(n); on=0; was=True
    for i in range(n): c[i+1]=c[i]+d[i] if i<a else 0.
    for i in range(a,b):
        sig=c[i]>c[i-30]
        if sig and not was: on=int(np.exp(np.log(6.)+u[i]*np.log(12.)))
        if on>0:
            x=J*(.4+1.2*e[i,1]); on-=1; low=np.log((1-q*np.exp(x))/(1-q)); hv[i]=1.; add[i]=x if e[i,0]<q else low        # x is drawn before and does not depend on the outcome
        was=sig; c[i+1]=c[i]+d[i]+add[i]
    return add
# ------------------------------------------------ worlds
def fair_walk(o,g): fair(o)
def fair_lopsided(o,g): swing(o,0,N,g.uniform(.65,.9)); fair(o); q=g.uniform(.03,.08); o.r[np.arange(LT),g.integers(0,24,LT)]+=_lott(o.r.sum(1),W0,LT,q,g.uniform(.09,.17),g.random(LT),g.random((LT,2)))
def fade_hostile(o,g): swing(o,0,N,g.uniform(.6,1.)); fair(o,0,N,.0004); false_starts(o,0,N,g.uniform(.65,.92),g.uniform(.10,.22))
def false_then_great(o,g): swing(o,0,N,g.uniform(.6,1.)); fair(o,0,N,0.); false_starts(o,0,N,1.,g.uniform(.09,.18),1)
def old_peak(o,g):
    a=lead(o,0,dur(g,25,160),g.uniform(.2,.7)); b=lead(o,a,a+dur(g,90,360),ln(1-g.uniform(.62,.84)))
    while b<N:                                                                                # a new market, far under the old top
        n=dur(g,40,400); b=lead(o,b,b+n,g.uniform(.1,.85)*np.sqrt(n/170),.8)
        if b<N: n=dur(g,8,150); b=lead(o,b,b+n,-g.uniform(.1,.45)*np.sqrt(n/50),.8)
def quick_back(o,g):
    a=dur(g,10,160)
    while a<N-15:
        x=ln(1-g.uniform(.25,.60)); a=lead(o,a,a+dur(g,3,110),x)
        if g.random()<.3: a=lead(o,a,a+dur(g,5,50),-x*g.uniform(.3,.6)); a=lead(o,a,a+dur(g,3,40),x*g.uniform(.2,.6))
        a=lead(o,a,a+dur(g,6,170),-x*g.uniform(.7,1.4)); a+=dur(g,20,420)
def slow_back(o,g):
    a=dur(g,5,90); x=ln(1-g.uniform(.45,.72)); a=lead(o,a,a+dur(g,12,200),x); t=-x*g.uniform(.6,1.2); left=N-a; 
    while a<N: n=dur(g,20,300); a=lead(o,a,a+n,t*n/left+g.normal(0,.09),.7)
def dead_bounce(o,g):
    a=dur(g,5,160)
    while a<N:
        for _ in range(int(g.integers(1,4))): x=ln(1-g.uniform(.28,.55)); a=lead(o,a,a+dur(g,5,200),x); a=lead(o,a,a+dur(g,8,180),-x*g.uniform(.25,.8))
        a=lead(o,a,a+dur(g,40,420),g.normal(.35,.45),.6)
def day_size(g): return ln(1-g.uniform(.40,.56))
def crash_no_return(o,g):
    d=int(g.integers(60,900)); lead(o,max(d-dur(g,20,250),0),d,g.uniform(.0,.7),.7); black(o,d,day_size(g)); after(o,d,g); trouble(o,d,dur(g,3,30),g); a=d+1
    while a<N: a=lead(o,a,a+dur(g,20,250),g.normal(-.07,.14),.4)
    o.kcut=(d,3)
def crash_chain(o,g):
    d=int(g.integers(50,700))
    for _ in range(int(g.integers(1,3))):
        if d>N-60: break
        lead(o,max(d-dur(g,15,120),0),d,g.uniform(.1,.55),.6); k=int(g.integers(3,8)); w=int(g.integers(0,k)); e=d; after(o,d,g)
        for j in range(k):
            if e>=N-3: break
            black(o,e,day_size(g) if j==w else ln(1-g.uniform(.07,.22)),j==w or g.random()<.4); e+=1+int(min(g.pareto(1.1)*1.2,25))
        trouble(o,d,min(e-d+dur(g,4,40),N-d),g); a=lead(o,e,e+dur(g,20,260),g.uniform(-.35,.45),.6); d=a+dur(g,60,500)
def calm_gap(o,g):
    a=0; done=False
    while a<N-20:
        n=dur(g,60,520); n=min(n,int(.85*N)-a) if not done and a+n>.9*N else n; n=max(n,20); swing(o,a,a+n,g.uniform(.4,.65)); b=lead(o,a,a+n,g.uniform(-.05,.75)*n/200,.8)
        if b>=N-6: break
        black(o,b,day_size(g) if not done else ln(1-g.uniform(.15,.42)),g.random()<.7,g.uniform(.65,.95)); done=True; after(o,b,g); a=lead(o,b+1,b+1+dur(g,5,90),g.uniform(-.35,.25),.6)
def crash_and_failure(o,g):
    d=int(g.integers(60,850)); black(o,d,day_size(g)); after(o,d,g); trouble(o,d,dur(g,10,80),g); o.ev=dict(ev=24*(S0+d)+int(g.integers(4,24)),phi=float(g.uniform(.15,.7)),evK=float(g.uniform(.1,.6)),delay=int(g.integers(36,240))); o.kcut=(d,4); lead(o,d+1,d+1+dur(g,20,200),g.uniform(-.7,.1),.4); o.mult=float(g.uniform(1.,1.8))
def still(o,g): swing(o,0,N,g.uniform(.35,.65)); wander(o,0,N,g.uniform(.05,.12))
def wide_range(o,g): swing(o,0,N,g.uniform(.95,1.35)); wander(o,0,N,g.uniform(.18,.40))
def leak(o,g):
    fair(o); swing(o,0,N,g.uniform(.6,.95)); a=0
    while a<N: a=lead(o,a,a+dur(g,15,350),g.normal(-.05,.10),.45)
def drift_away(o,g):
    a=0
    while a<N: b=min(a+dur(g,45,500),N); swing(o,a,b,g.uniform(.4,1.1)); (wander(o,a,b,g.uniform(.06,.25)) if b-a>20 else None); a=b
    o.addf+=g.uniform(.02,.12)
def traps_then_crash(o,g):
    swing(o,0,N,g.uniform(.65,1.)); fair(o,0,N,.0003); d=int(g.integers(200,800)); false_starts(o,0,d,g.uniform(.6,.95),g.uniform(.09,.20)); black(o,d,day_size(g)); after(o,d,g); trouble(o,d,dur(g,5,40),g); wrong(o,int(g.integers(2,7)),g); a=lead(o,d+1,d+1+dur(g,10,150),g.uniform(-.3,.1)); a=lead(o,a,a+dur(g,80,400),g.uniform(.4,1.5),.6)
def range_and_faults(o,g):
    swing(o,0,N,g.uniform(.7,1.2)); wander(o,0,N,g.uniform(.10,.30)); wrong(o,int(g.integers(6,22)),g); o.mult=float(g.uniform(1.3,2.8)); o.late=int(g.random()<.4); trouble(o,int(g.integers(0,700)),dur(g,10,150),g); d=int(g.integers(30,N-60)); o.ev=dict(ev=24*(S0+d)+int(g.integers(0,24)),phi=float(g.uniform(.1,.6)),evK=float(g.uniform(0,.4)),delay=int(g.integers(24,200)))
def fall_return_squeeze(o,g):
    a=dur(g,20,250); x=ln(1-g.uniform(.45,.75)); b=lead(o,a,a+dur(g,15,250),x); n=dur(g,30,400); e=lead(o,b,b+n,-x*g.uniform(.5,1.3)); goldpace(o,a,e,-g.uniform(.05,.25)); o.addf[W0+b:W0+e]-=g.uniform(.15,.5)
    if e<N-5: d=b+int(g.integers(0,max(e-b,1))); lumps(o,d,int(g.integers(0,20)),int(g.integers(2,30)),g.uniform(.2,.5)); lumps(o,d+2,0,int(g.integers(20,200)),-g.uniform(.1,.35)); trouble(o,d,dur(g,4,30),g)
    if e<N-40: fair(o,e,N); false_starts(o,e,N,g.uniform(.5,.9),g.uniform(.08,.18))
def everything_moves(o,g):
    a=0; crash=False; k0=-1
    while a<N-10:
        b=min(a+dur(g,25,480),N); k=int(g.integers(0,6)); k=(k+1)%6 if k==k0 else k; k0=k
        if k==0 and b-a>12: fair(o,a,b); false_starts(o,a,b,g.uniform(.5,1.),g.uniform(.08,.2))
        elif k==1: lead(o,a,b,g.uniform(.2,1.3)*np.sqrt((b-a)/200),.7)
        elif k==2: lead(o,a,b,-g.uniform(.2,1.0)*np.sqrt((b-a)/200),.7)
        elif k==3 and b-a>20: swing(o,a,b,g.uniform(.35,.7)); wander(o,a,b,g.uniform(.05,.12))
        elif k==4: black(o,a,ln(1-g.uniform(.25,.56))); after(o,a,g); trouble(o,a,dur(g,3,25),g); lead(o,a+1,b,g.normal(0,.35),.6)
        elif k==5: goldpace(o,a,b,g.normal(-.1,.15)); swing(o,a,b,g.uniform(1.1,1.5))
        a=b
    wrong(o,int(g.integers(0,8)),g); o.mult=float(g.uniform(1.,1.8))
def plain(o,g): pass
def sober(o,g): o.r[W0:]-=(o.r[W0:].mean()*1.-g.normal(ln(1.08),.12)/365/24)*1.
def grown_up(o,g): swing(o,0,N,g.uniform(.55,.78)); o.r[W0:]+=.0003/24
def young_wild(o,g): swing(o,0,N,g.uniform(1.08,1.30))
_W=dict(false_breakouts=(fair_walk,fair_lopsided,fade_hostile,false_then_great),recovery=(old_peak,quick_back,slow_back,dead_bounce),crash=(crash_no_return,crash_chain,calm_gap,crash_and_failure),sideways=(still,wide_range,leak,drift_away),combined=(traps_then_crash,range_and_faults,fall_return_squeeze,everything_moves),ordinary=(plain,sober,grown_up,young_wild))
WORLDS={f.__name__:dict(family=k) for k,v in _W.items() for f in v}; _F={f.__name__:f for v in _W.values() for f in v}
def history(world,h,mech=None):
    m=mech or MECH[h%len(MECH)]; s=[SEED,zlib.crc32(world.encode()),h,ord(m)]; o=Hist(np.random.default_rng(s),m); g=o.g=np.random.default_rng(s+[1]); _F[world](o,g); R=o.r.reshape(-1); f=funding(g,o.r.sum(1))+o.addf
    o.h=np.maximum(np.maximum(o.h,o.r),0.); o.l=np.minimum(np.minimum(o.l,o.r),0.); o.kd,o.km=bids(R,o.l.ravel(),o.h.ravel(),ST,WT,14.); o.kd=np.where(o.kd>0,.8*o.kd,o.kd)
    if o.kcut: a=W0+o.kcut[0]; b=a+o.kcut[1]; o.kd[a:b]=np.minimum(o.kd[a:b],0)
    for i,J in o.wrong: i+=24*W0; R[i-1]+=J; R[i]-=J; o.h.reshape(-1)[i-1]=max(o.h.reshape(-1)[i-1],R[i-1]); o.l.reshape(-1)[i-1]=min(o.l.reshape(-1)[i-1],R[i-1]); o.h.reshape(-1)[i]=max(R[i],0); o.l.reshape(-1)[i]=min(R[i],0)
    o.ses=SES.copy(); o.g=o.gold; o.hh=o.h; o.ll=o.l; o.ir=bills(g); q=g.standard_normal(LT+1); o.res=o.ir+.007/365+.00073*(q[1:]-.27*q[:-1]); o.glow=np.where(SES,np.maximum(np.minimum(o.g,0)-.0055*g.exponential(.55,LT),-.15),0.)
    return o,dict(fund=np.clip(f,-1.5,2.)[PRE:],mult=o.mult,late=o.late,bad=o.bad,ev=o.ev,hurt=o.hurt)
def make(world,h,mech=None): o,x=history(world,h,mech); return finish(o,x),x
