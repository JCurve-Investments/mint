"""Playground markets. Four own mechanisms (raw days), then scripts of irregular length poured in lumps. bank 11001 training, 12001 development (wider ranges).
make(world,h,bank,sev) -> (M,x) for rules.one2; mechanism = h % 4. Paper research; real days up to 30 June 2025 are only raw material."""
from rules import *
import zlib
from gen import hR,hH,hL,hG,hS,ar,crashmodel,finish as _fin,GV
ln=np.log; RVd=np.sqrt((hR**2).sum(1)); OKD=np.flatnonzero(RVd>.004); DR=hR.sum(1); GD=np.flatnonzero(hS); GP=hG[GD]; DM=DR[OKD].mean(); MECH='ABCD'
def blocks_(g,n,L):
    out=[]
    while len(out)<n: k=max(int(g.geometric(1/L)),1); s=int(g.integers(0,len(OKD)-1)); out+=[OKD[(s+i)%len(OKD)] for i in range(k)]
    return np.array(out[:n])
@njit(cache=True)
def _garch(z,lv,jz,jt,mode):
    """mode 0 fast swing memory; returns daily moves in units of the usual day"""
    n=len(z); o=np.zeros(n); s=1.; lam=0.
    for i in range(n):
        a=np.exp(lv[i])*s; o[i]=a*z[i]
        if mode==1:
            if jt[i]<(6/365+lam): o[i]+=jz[i]; lam+=.12
            lam*=.8
        s=(.12+.76*s*s+.12*min(z[i]*z[i],12)*s*s)**.5 if mode==0 else 1.
    return o
@njit(cache=True)
def _crowd(z,u,dv):
    """trend followers, value buyers, borrowed longs that are sold by force"""
    n=len(z); r=np.zeros(n); p=v=0.; L=.3; m=0.; s=.03; f=1.
    for i in range(n):
        v+=dv; a=f*s*z[i]*(.75+.7*L)+.012*np.tanh(m/(2.2*s))*.22+.006*(v-p)*.5
        if a<-.055*(1.2-.6*min(L,1.)) and u[i]<.8: a-=.45*L*abs(a)**.5*.30; L*=.35
        L=min(max(L+.012+.35*max(a,0)-.10*max(-a,0),.05),1.2)*.985; m+=a-m/14; s=(.94*s*s+.06*min(a*a,.012))**.5; s=max(min(s,.09),.012); r[i]=a; p+=a
    return r
def raw(g,m,wide):
    """o with hours, gold, T-bills; no drift beyond the mechanism's own; returns o,s (usual swing by day)"""
    n=LT; ixb=gen.blocks(g,n); o=gen.dayset(ixb); lvl=.036*np.exp(g.uniform(-.35,.25)*(1.3 if wide else 1)); t=lambda nu:g.standard_t(nu,n)*((nu-2)/nu)**.5
    if m==0: ix=blocks_(g,n,np.exp(g.uniform(ln(3),ln(120)))); D=DR[ix]-DM; s=RVd[ix]
    else:
        ix=g.choice(OKD,n); 
        if m==1:
            lv=np.zeros(n); mu=np.zeros(n); i=0
            while i<n: d=max(int(np.exp(g.uniform(ln(2),ln(700)))),2); lv[i:i+d]=g.uniform(-.45,.45); mu[i:i+d]=g.normal(0,1.2)/365**.5*np.exp(lv[i:i+d]); i+=d
            q=_garch(t(3.5),lv+.25*ar(g.standard_normal(n),.95),np.zeros(n),np.ones(n),0)+mu
        elif m==2:
            lv=np.zeros(n)
            for f in 2.**-np.arange(1,9): c=np.cumsum(g.random(n)<f); lv+=.5*ln(np.where(g.random(n+1)<.5,1.38,.62))[c]
            mu=sum(ar(g.standard_normal(n),.5**(1/h)) for h in(5,20,80,320))*.55/365**.5; q=_garch(t(6),lv,-g.exponential(2.2,n)*np.where(g.random(n)<.65,1,-1),g.random(n),1)+mu
        else: q=_crowd(t(4),g.random(n),g.normal(0,.6)/365*.5)/.034
        q=q/np.sqrt(np.mean(np.minimum(q*q,40)))*1.; D=np.clip(q*lvl,-.6,.45); w=np.abs(q); s=lvl*np.sqrt(pd.Series(np.minimum(q*q,40)).ewm(halflife=6).mean().shift(1).fillna(1.).values*.6+.4*np.minimum(w*w,60))
    sc=(s/RVd[ix])[:,None]; o.r=hR[ix]*sc; o.hh=np.maximum(hH[ix]*sc,0); o.ll=np.minimum(hL[ix]*sc,0); toward(o,D-o.r.sum(1)); o.ix=ix
    lv=np.exp(.28*ar(g.standard_normal(n),.985)-.04); zb=np.clip(D/s,-4,4); gz=GP[g.integers(0,len(GP),n)]; rho=g.uniform(.05,.3); gx=lv*(rho*GV*zb+(1-rho**2)**.5*(gz-GP.mean())); o.g=np.where(o.ses,gx,0.); gold(o,0,n,g); return o,s
def toward(o,x):
    """add x[d] to day d, most of it in that day's busiest hours, so that big days are violent, not smooth"""
    w=np.abs(o.r)**1.5+1e-9; w/=w.sum(1)[:,None]; o.r+=w*x[:,None]
def gold(o,a,b,g,lo=-.06,hi=.20):
    for t in range(a,b,365): e=min(t+365,b); gen.goldto(o,(e-t)/365*ln(1+g.uniform(lo,hi)),t,e)
def pour(o,g,a,b,x):
    """bring days a..b to the total x in lumps of random size; days keep their own noise"""
    b=min(b,LT); 
    if b<=a: return
    w=g.gamma(.6,1,b-a)+.02; w/=w.sum(); X=np.zeros(LT); X[a:b]=w*(x-o.r[a:b].sum()); toward(o,X)
class G_:
    def __init__(s,g,wide): s.g=g; s.w=wide
    def n(s,a,b): 
        if s.w: a,b=a/1.4,b*1.4
        return max(int(round(np.exp(s.g.uniform(ln(a),ln(b))))),1)
    def u(s,a,b): m=(b-a)*(.25 if s.w else 0); return s.g.uniform(a-m,b+m)
    def p(s,q): return s.g.random()<q
def crash(o,g,d,x,hours):
    """a sudden fall x (log) in lumps over some hours; crash orders buy into it and lose"""
    if d>=LT-4: return
    h=int(g.integers(0,24)); hours=int(min(hours,24*(LT-d)-h-1)); w=g.dirichlet(np.full(hours,.5)); i=24*d+h+np.arange(hours); o.r.reshape(-1)[i]+=x*w
SG=.036
def sz(r,n,a,b): return r.u(a,b)*SG*n**.5
P={}
def world(fam): return lambda f:(P.__setitem__(f.__name__,(fam,f)),f)[1]
# ---------------- A false breakouts
def after(o,r,t,b,x,win,G,s,fates=(.4,.35,.25)):
    """the fate of a breakout of size x"""
    if win: n=r.n(50,320); pour(o,r.g,t,t+n,G); return min(t+n,b)
    k=r.g.choice(3,p=fates)
    if k==0: n=r.n(1,14); pour(o,r.g,t,t+n,-x*r.u(.9,1.35)*s)
    elif k==1: n=r.n(15,110); pour(o,r.g,t,t+n,-x*r.u(.9,1.6)*s)
    else: n=r.n(15,140); pour(o,r.g,t,t+n,-x*r.u(0,.5))
    return min(t+n,b)
def starts(o,r,a,b,p,s,fair):
    t=a
    while t<b-3:
        n=r.n(4,45); x=sz(r,n,1.3,2.4); pour(o,r.g,t,t+n,x); t=min(t+n,b); win=r.p(p); loss=.4*1.12*x*s+.35*1.25*x*s+.25*.25*x; t=after(o,r,t,b,x,win,(1-p)/max(p,1e-9)*loss if fair and p>0 else r.u(.7,1.3),s)
        if t<b-3: n=r.n(5,60); pour(o,r.g,t,t+n,-x*r.u(.3,1.) if not win else r.u(-.4,0.)); t=min(t+n,b)
@world('A false breakouts')
def fair_starts(o,x,a,b,r,s): starts(o,r,a,b,.20,s,True)
@world('A false breakouts')
def hostile_starts(o,x,a,b,r,s): starts(o,r,a,b,.03*(s==1),s,False)
@world('A false breakouts')
def failures_then_giant(o,x,a,b,r,s):
    t=a
    while t<b-60:
        e=min(t+r.n(120,420),b); starts(o,r,t,e,0.,s,False); n=r.n(60,300); pour(o,r.g,e,e+n,ln(r.u(2.,4.2))); t=min(e+n,b)
    if t<b: starts(o,r,t,b,0.,s,False)
@world('A false breakouts')
def range_traps(o,x,a,b,r,s):
    """a range whose walls move: price wanders back to a level, with short overshoots"""
    k=.5**(1/r.n(15,120)); c=0.; X=np.zeros(LT); y=0.
    for d in range(a,b): m=o.r[d].sum(); X[d]=-(1-k)*y; y+=m+X[d]
    toward(o,X)
    for _ in range(int(5*s)): d=a+int(r.g.integers(5,b-a-40)); n=r.n(2,20); z=sz(r,n,1.2,2.4); T0=o.r[d:d+n].sum(); pour(o,r.g,d,d+n,T0+z); m=r.n(1,20); T1=o.r[d+n:d+n+m].sum(); pour(o,r.g,d+n,d+n+m,T1-z)
# ---------------- B recoveries
def spells(o,r,a,b,f):
    t=a
    while t<b-10: t=f(t)
@world('B recoveries')
def sudden_v(o,x,a,b,r,s):
    def f(t): n=r.n(6,90); y=ln(1-r.u(.3,.55)); pour(o,r.g,t,t+n,y*s**.3); t+=n; m=r.n(3,60); pour(o,r.g,t,t+m,-y*r.u(.8,1.3)); t+=m; k=r.n(20,300); pour(o,r.g,t,t+k,r.u(-.2,.35)*(k/150)**.5); return t+k
    spells(o,r,a,b,f)
@world('B recoveries')
def slow_climb(o,x,a,b,r,s):
    def f(t): n=r.n(30,260); y=ln(1-r.u(.5,.75)); pour(o,r.g,t,t+n,y); t+=n; m=r.n(150,700); pour(o,r.g,t,t+m,-y*r.u(.6,1.2)); return t+m
    spells(o,r,a,b,f)
@world('B recoveries')
def double_bottom(o,x,a,b,r,s):
    def f(t):
        y=ln(1-r.u(.35,.55))
        for q in(1,-r.u(.4,.8),r.u(.4,.8),-r.u(.8,1.3)): n=r.n(6,80); pour(o,r.g,t,t+n,y*q); t+=n
        n=r.n(20,200); pour(o,r.g,t,t+n,r.u(-.15,.3)); return t+n
    spells(o,r,a,b,f)
@world('B recoveries')
def long_winter(o,x,a,b,r,s): n=int(r.u(.35,.6)*(b-a)); pour(o,r.g,a,a+n,ln(1-r.u(.7,.85))); pour(o,r.g,a+n,b,ln(r.u(2.2,5.)))
@world('B recoveries')
def false_dawns(o,x,a,b,r,s):
    def f(t): n=r.n(15,150); pour(o,r.g,t,t+n,ln(1-r.u(.25,.45))); t+=n; m=r.n(6,70); pour(o,r.g,t,t+m,ln(1+r.u(.2,.5))); return t+m
    spells(o,r,a,b,f); T_=o.r[a:b].sum()
    if T_<ln(.08): pour(o,r.g,a,b,ln(r.u(.08,.2)))
# ---------------- C crashes
def pace(o,r,a,b,lo,hi): pour(o,r.g,a,b,(b-a)/365*ln(r.u(lo,hi)))
def mark(o,r,days): crashmodel(o,[d for d in days if d<LT-1],r.g,True)
@world('C crashes')
def black_days(o,x,a,b,r,s):
    pace(o,r,a,b,1.1,1.8); D=[]
    for _ in range(2+int(s)): d=a+int(r.g.integers(15,b-a-10)); crash(o,r.g,d,ln(1-r.u(.28,.48)),r.n(1,24)); D+=[d,d+1]
    mark(o,r,D)
@world('C crashes')
def forced_selling(o,x,a,b,r,s):
    pace(o,r,a,b,1.1,1.8); D=[]
    for _ in range(2):
        d=a+int(r.g.integers(15,b-a-40))
        for _ in range(int(r.g.integers(2,5+int(s)))): crash(o,r.g,d,ln(1-r.u(.12,.28)),r.n(1,20)); D+=[d,d+1]; d+=r.n(1,12)
    mark(o,r,D)
@world('C crashes')
def after_the_party(o,x,a,b,r,s):
    t=a; D=[]
    while t<b-20: n=r.n(30,240); pour(o,r.g,t,t+n,ln(r.u(1.4,2.6))); t+=n; crash(o,r.g,min(t,LT-5),ln(1-r.u(.3,.45)),r.n(2,40)); D+=[t,t+1]; m=r.n(20,200); pour(o,r.g,t+3,t+3+m,ln(1-r.u(.1,.4))); t+=m+3
    mark(o,r,D)
@world('C crashes')
def all_fall(o,x,a,b,r,s):
    pace(o,r,a,b,.7,1.3); D=[]
    for _ in range(3):
        d=a+int(r.g.integers(15,b-a-20)); d+=next(k for k in range(12) if o.ses[d+k]); crash(o,r.g,d,ln(1-r.u(.25,.42)),r.n(2,20)); o.g[d]=ln(1-r.u(.04,.095)); o.g[d+1:d+15]-=r.u(.02,.06)/14; D+=[d,d+1]; i=d-PRE; x['fund'][i:i+30]=-r.u(.1,.6); x['bad']=x['bad'] if x['bad'] is not None else np.zeros(DT,bool); x['bad'][i:i+4]=True; x['hurt']=x['hurt'] if x['hurt'] is not None else np.ones(DT); x['hurt'][i:i+6]=r.u(3,9)
    mark(o,r,D)
# ---------------- D sideways
@world('D sideways')
def dead_calm(o,x,a,b,r,s):
    k=np.where(ar(r.g.standard_normal(LT),.97)>1.2,1.4,r.u(.3,.5)); k[:a]=1; o.r*=k[:,None]; o.hh*=k[:,None]; o.ll*=k[:,None]; t=a
    while t<b: n=r.n(40,300); pour(o,r.g,t,t+n,0.); t+=n
@world('D sideways')
def wandering(o,x,a,b,r,s):
    t=a
    while t<b: n=r.n(20,240); pour(o,r.g,t,t+n,r.u(-.05,.05)); t+=n
@world('D sideways')
def fading_chances(o,x,a,b,r,s):
    t=a
    while t<b: n=r.n(25,150); y=max(1-(t-a)/(.6*(b-a)),0); pour(o,r.g,t,t+n,y*r.g.choice([-1,1,1])*sz(r,n,.8,2.)); t+=n
@world('D sideways')
def dear_trading(o,x,a,b,r,s): x['mult']=2.+s; wandering(o,x,a,b,r,s)
# ---------------- F combinations
@world('F combined')
def traps_in_bear(o,x,a,b,r,s): starts(o,r,a,b,0.,s,False); T_=ln(1-r.u(.5,.75)); pour(o,r.g,a,b,T_)
@world('F combined')
def crisis_in_recovery(o,x,a,b,r,s):
    t=a; D=[]; x['bad']=np.zeros(DT,bool); x['hurt']=np.ones(DT)
    while t<b-30:
        n=r.n(25,160); y=ln(1-r.u(.4,.6)); pour(o,r.g,t,t+n,y); t+=n; m=r.n(40,260); pour(o,r.g,t,t+m,-y); d=t+m//2; crash(o,r.g,d,ln(1-r.u(.15,.35)),r.n(2,20)); D+=[d]; i=d-PRE
        if 0<i<DT: x['bad'][i:i+8]=True; x['hurt'][i:i+8]=r.u(3,9)
        t+=m
    mark(o,r,D)
@world('F combined')
def losses_then_rally(o,x,a,b,r,s): n=int(r.u(.4,.75)*(b-a)); starts(o,r,a,a+n,0.,s,False); pour(o,r.g,a+n,min(a+n+r.n(60,360),b),ln(r.u(2.,5.)))
@world('F combined')
def costly_double_crash(o,x,a,b,r,s): starts(o,r,a,b,.1,1.,False); all_fall(o,x,a,b,r,s)
@world('F combined')
def wrong_prices(o,x,a,b,r,s):
    pace(o,r,a,b,.8,1.6); q=o.r.reshape(-1)
    for d in a+r.g.integers(0,b-a-3,14): i=24*d+6*int(r.g.integers(0,4))-1; z=ln(1+r.u(.08,.35)*r.g.choice([-1,1])); q[i]+=z; q[i+1]-=z
@world('F combined')
def weak_trend_failure(o,x,a,b,r,s):
    fading_chances(o,x,a,b,r,s); d=a+int(r.g.integers(60,b-a-80)); d+=next(k for k in range(12) if o.ses[d+k]); crash(o,r.g,d,ln(1-r.u(.25,.4)),6); o.g[d]=ln(.95); o.kd[d]=-.35; o.km[d]=-.42; x['ev']=dict(ev=24*(d-PRE)+13,phi=.5,evK=1/3,delay=96); x['hurt']=np.ones(DT); x['hurt'][d-PRE:d-PRE+10]=5.
# ---------------- ordinary
def trendy(o,r,a,b,lo,hi):
    t=a
    while t<b: n=r.n(15,400); y=r.g.normal(0,1.5)*SG*n**.5/2; pour(o,r.g,t,t+n,o.r[t:t+n].sum()+y); t+=n
    pour(o,r.g,a,b,(b-a)/365*ln(r.u(lo,hi)))
@world('Z ordinary')
def ordinary_slow(o,x,a,b,r,s): trendy(o,r,a,b,1.,1.3)
@world('Z ordinary')
def ordinary_like_past(o,x,a,b,r,s): trendy(o,r,a,b,1.2,2.4)
@world('Z ordinary')
def as_drawn(o,x,a,b,r,s): pour(o,r.g,a,b,o.r[a:b].sum()+(b-a)/365*ln(1.35))
WORLDS=list(P); FAM={w:P[w][0] for w in P}
def funding(o,g,base):
    q=o.r.sum(1); c=np.r_[0,np.cumsum(q)]; m=np.r_[np.zeros(30),c[30:]-c[:-30]][:LT]; return np.clip(base+.20*m+ar(g.standard_normal(LT),.95)*.05,-.15,.9)[PRE:]
def make(w,h,bank=11001,sev=1.):
    s=[bank,zlib.crc32(w.encode()),h]; g=np.random.default_rng(s); wide=bank>=12001; m=h%4; o,_=raw(g,m,wide); x=dict(fund=np.full(DT,np.nan),mult=1.,late=0,bad=None,ev={},hurt=None); kd0=o.kd.copy(); r=G_(g,wide); f=P[w][1]
    ev=[]; global crashmodel; real=crashmodel; 
    def note(o_,days,rng,hostile=False): ev.extend(days)
    crashmodel=note; f(o,x,W0,LT,r,sev); crashmodel=real; ko,km=o.kd.copy(),o.km.copy(); real(o,range(PRE,LT),g); 
    if ev: real(o,ev,g,True)
    if x['ev']: d=int(x['ev']['ev'])//24+PRE; o.kd[d],o.km[d]=ko[d],km[d]
    fu=funding(o,g,g.uniform(.0,.13)); x['fund']=np.where(np.isnan(x['fund']),fu,x['fund']); return _fin(o,x),x
