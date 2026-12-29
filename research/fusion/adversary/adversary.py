"""Adversarial worlds of FUSION-1, made to break D2 (all at exchanges) and D1 (half through US coin funds). Built after the freeze by a specialist who saw the rules.
Base: the four price mechanisms of playground/pg.py. Lengths on a log scale, sizes and fates drawn. Several worlds see D2's own holdings up to the day before they act.
make(name,h) -> (M,x), same shape as scen.make. Paper research; real days only as raw material up to 30 June 2025."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scen; from scen import *; from rules4 import *
from gen import crashmodel,finish as _fin
BANK=77001; SG=pg.SG; Q={}; STORY={}; SEEN=[]                                           # SEEN: days of the blow (for the autopsy)
def world(n,s): return lambda f:(Q.__setitem__(n,f),STORY.__setitem__(n,s),f)[2]
D2B=dict(looks=L5,NS=1.)
def held(o,x):
    """D2's Bitcoin size by day of the raw history (share of the Bitcoin half when the day begins)"""
    w=btcx(_fin(o,x),**D2B)[0]; return np.r_[np.zeros(PRE),w[::4][:DT]]
def thinnest(o,x):
    """coins at the exchange over the short there, by day of the raw history: the smaller, the nearer to a forced closing"""
    X=dict(x,fund=np.full(DT,.05)); M=_fin(o,X); L=ledger(M,inp(M,X,{},**D2B),None,np.full(DT,.1),1,k=1.,coins=.375,crash=.1); return np.r_[np.full(PRE,9.),((L[:,5]+np.minimum(L[:,4],0))/np.maximum(-L[:,7],1e-9))[:DT]]
def cum(o): return np.r_[0,np.cumsum(o.r.sum(1))]                              # c[d+1] = close of day d
def kset(x,d,k,m):
    if d<LT: x['kset'][d]=(k,m)
def up5(o):
    c=cum(o)[1:]; u=np.zeros((5,LT),bool)
    for j,L in enumerate(L5): u[j,L:]=c[L:]>c[:-L]
    return u.sum(0)
@world('a01 all agree, then turn','Trend funds all buy on the same signal. When the last of them is in, nobody is left to buy and early holders sell to them.')
def _(o,x,a,b,r):
    t=a
    while t<b-12:
        n5=up5(o); e=[d for d in range(t,b-10) if n5[d]==5 and n5[d-1]<5]
        if not e: break
        d=e[0]+1
        if r.p(.7):
            SEEN.append(d); n=r.n(6,50); y=sz(r,n,.9,2.); pour(o,r.g,d,d+n,-y); m=r.n(12,60); pour(o,r.g,d+n,d+n+m,y*r.u(.5,1.15)); t=d+n+3
        else: t=d+r.n(15,120)
@world('a02 swings as long as the signals','Borrowed money builds up for some weeks and is then cut, around option expiries and month ends. Up and down legs last 16 to 50 days.')
def _(o,x,a,b,r):
    t=a; s=1
    while t<b: n=r.n(16,50); pour(o,r.g,t,t+n,s*sz(r,n,1.,2.1)); t+=n; s=-s if r.p(.9) else s
@world('a03 strong rises fail, weak rises go on','Fast rises are private buyers with borrowed money and are sold into. Slow rises are pension and company money that buys every week.')
def _(o,x,a,b,r):
    t=a
    while t<b-5:
        if r.p(.6):
            n=r.n(5,28); y=sz(r,n,1.5,2.6); pour(o,r.g,t,t+n,y); t+=n; SEEN.append(t); m=r.n(4,45); pour(o,r.g,t,t+m,-y*r.u(.9,1.45)); t+=m; m=r.n(5,40); pour(o,r.g,t,t+m,r.u(-.08,.04)); t+=m
        else: n=r.n(60,260); pour(o,r.g,t,t+n,r.u(.15,.5)*SG*30**.5*n/30); t+=n
def under(strong):
    def f(o,x,a,b,r):
        t=a
        while t<b-5:
            n=r.n(35,140); pour(o,r.g,t,t+n,ln(1-r.u(.24,.42))); t+=n
            for _ in range(int(r.g.integers(1,4))):
                if strong: n=r.n(14,40); y=sz(r,n,1.2,2.1)
                else: n=r.n(22,65); y=r.u(.12,.5)*SG*30**.5*n/30
                pour(o,r.g,t,t+n,y); t+=n
                if r.p(.8): SEEN.append(t); m=r.n(2,25); pour(o,r.g,t,t+m,ln(1-r.u(.14,.33))); t+=m; m=r.n(8,45); pour(o,r.g,t,t+m,r.u(-.05,.16)); t+=m
            if r.p(.35): n=r.n(40,150); pour(o,r.g,t,t+n,ln(r.u(1.3,2.1))); t+=n
    return f
world('a04 strong bounce under the average, then collapse','Bear market rallies: shorts are bought back in a hurry, prices jump by a third, then sellers who were stuck get out.')(under(True))
world('a05 weak bounce under the average, then collapse','A tired bear market: slow drift up on low volume, holders use it to leave, a lender or fund fails and prices drop again.')(under(False))
@world('a06 crash orders bleed under 1% a day','A long grinding market. Market makers step back a little every day, low orders fill in small dips that go on a bit. Each day costs .2 to 1% of the crash dollars, never enough for the rest.')
def _(o,x,a,b,r):
    trendy(o,r,a,b,.65,1.2); t=a+r.n(5,90)
    while t<b:
        n=r.n(30,170); pour(o,r.g,t,t+n,-r.u(.02,.3)); SEEN.append(t)
        for d in range(t,min(t+n,b)): k=-r.u(.002,.0098) if r.p(.7) else r.u(0,.002); kset(x,d,k,min(1.4*k,0))
        t+=n+r.n(15,150)
@world('a07 the rest misses the rebounds','The first day of a crash costs the crash orders, the next days pay them: forced sales come in waves and each wave now rebounds (as in March 2020 and August 2024).')
def _(o,x,a,b,r):
    trendy(o,r,a,b,.85,1.6); t=a+r.n(10,120)
    while t<b-9:
        SEEN.append(t); y=r.u(.10,.27); crash(o,r.g,t,ln(1-y),r.n(2,18)); k=r.u(.012,.05); kset(x,t,-k,-k*r.u(1.2,2.)); m=int(r.g.integers(2,6)); w=np.minimum(r.g.dirichlet(np.full(m,.8))*k*r.u(1.2,3.),.045); pour(o,r.g,t+1,t+1+m,y*r.u(-.1,1.))
        for j in range(m): kset(x,t+1+j,w[j],-w[j]*r.u(.3,1.))
        t+=m+r.n(25,260)
@world('a08 exchange fails when D2 is largest','A long calm rise, size at its top. The exchange has lent out customer coins; the news starts the crash and the crash starts the failure.')
def _(o,x,a,b,r):
    trendy(o,r,a,b,.95,1.9); w=held(o,x); z=[d for d in range(a+45,b-60) if o.ses[d]]; s=np.array([w[d]+.0*d for d in z]); d=int(r.g.choice(np.array(z)[s>=np.quantile(s,.96)])); SEEN.append(d); crash(o,r.g,d,ln(1-r.u(.12,.42)),r.n(3,30)); pour(o,r.g,d+3,d+3+r.n(20,150),r.u(-.4,.2)); phi=float(r.g.choice([.5,.7,.95])); x['ev']=dict(ev=24*(d-PRE)+int(r.g.integers(6,23)),phi=phi,evK=phi*.66,delay=96); thin(x,r,d-PRE,r.n(5,20),2,9); o.g[d]=min(o.g[d],ln(1-r.u(0,.05)))
@world('a09 squeeze closes the short, then falls back','Many shorts, few sellers: a state or a big company announces buying, one exchange runs out of offers for minutes and its price spikes far above the others while the chain is full and transfers take 2 to 4 days.')
def _(o,x,a,b,r):
    trendy(o,r,a,b,.7,1.4); e=0
    for _ in range(int(r.g.integers(1,3))):
        w=held(o,x); z=np.array([d for d in range(a+20,b-40) if w[d]<.08 and abs(d-e)>40])
        if not len(z): z=np.array([int(r.g.integers(a+20,b-40))])
        X=thinnest(o,x); v=np.array([X[d] for d in z]); d=e=int(r.g.choice(z[v<=np.quantile(v,.05)])); SEEN.append(d); q=o.r.reshape(-1); i=24*d+int(r.g.integers(0,24)); n=r.n(2,40); y=ln(r.u(1.35,2.)); q[i:i+n]+=y*r.g.dirichlet(np.full(n,.6)); top=ln(r.u(2.4,3.2)); go=q[i:i+n].sum()
        o.hh.reshape(-1)[i+n-1]=max(o.hh.reshape(-1)[i+n-1],top-go+q[i+n-1])                                     # a spike of minutes on one exchange
        m=r.n(5,150); q[i+n:i+n+m]-=y*r.u(.6,1.2)*r.g.dirichlet(np.full(len(q[i+n:i+n+m]),.7)); j=d-PRE; x['fund'][j:j+r.n(10,60)]=-r.u(.1,.7)
        if not x['ev']: x['ev']=dict(ev=24*(d-PRE)-1,phi=0.,evK=0.,delay=float(r.g.integers(48,97)))
@world('a10 a year of very negative funding','After a scandal everybody hedges coins with shorts and nobody lends. Shorts pay 12 to 45% a year for about a year while the price sinks or crawls.')
def _(o,x,a,b,r):
    trendy(o,r,a,b,.7,1.4); n=r.n(290,480); t=a+int(r.g.integers(0,max(b-a-n,1))); pour(o,r.g,t,t+n,r.u(-.7,.15)); SEEN.append(t); j=t-PRE; x['fund'][j:j+n]=np.clip(-r.u(.12,.45)+pg.ar(r.g.standard_normal(n),.95)*.10,-.9,.05)[:len(x['fund'][j:j+n])]
@world('a11 an old jump holds the long signals up','News lifts the price in a few days, then it leaks for four to six weeks. The 35 and 40 day looks still see the jump, the 20 to 30 day looks have gone. Then the news proves false.')
def _(o,x,a,b,r):
    t=a
    while t<b-10:
        n=r.n(2,9); y=ln(1+r.u(.18,.4)); pour(o,r.g,t,t+n,y); t+=n; m=int(r.g.integers(25,38))-n//2; pour(o,r.g,t,t+m,-y*r.u(.5,.9)); t+=m
        if r.p(.75): SEEN.append(t); k=r.n(1,12); pour(o,r.g,t,t+k,ln(1-r.u(.14,.33))); t+=k
        m=r.n(20,120); pour(o,r.g,t,t+m,r.u(-.05,.35)); t+=m
@world('a12 the funds are hunted at their hour','Made against D1. Everybody knows that coin funds trade before 16:00 New York: the price is moved .3 to 2.5% against them in that hour and comes back. Falls start on Friday evening, when the funds are shut.')
def _(o,x,a,b,r):
    trendy(o,r,a,b,.9,1.8); M=_fin(o,x); A,B,_=nyix(len(M.p)); q=o.r.reshape(-1); wd=eng.DAYS.weekday
    def fw():
        M=_fin(o,x); d=M.p[A]; v=eng.evol(d); m=roll(d,200); O=tuple(float((OFF|dict(NS=1.))[k]) for k in KO); return np.mean([bookx(d,move(d,L),v,m,O) for L in L5],0)
    t=S0+3
    while t<DT-9:                                                              # weekends first: the hour's push then sees the final path
        t+=r.n(4,60); t+=(4-wd[min(t,DT-1)])%7
        if t>=DT-9: break
        w=fw()
        if w[t]<.25: continue
        i=24*PRE+B[t]+int(r.g.integers(2,20)); n=r.n(6,46); y=ln(1-r.u(.07,.22)); q[i:i+n]+=y*r.g.dirichlet(np.full(n,.6)); SEEN.append(PRE+t+1)
        if r.p(.6): j=24*PRE+B[min(t+3,DT-1)]+2; m=r.n(8,120); q[j:j+m]-=y*r.u(.4,1.1)*r.g.dirichlet(np.full(len(q[j:j+m]),.7))
    w=fw(); s=np.sign(np.diff(np.r_[0.,w])); ch=np.abs(np.diff(np.r_[0.,w]))>.01
    for t in np.flatnonzero(ch):
        if t<S0 or t>=DT-2 or r.p(.2): continue
        z=s[t]*r.u(.003,.025); i=24*PRE+A[t]; k=int(B[t]-A[t]); q[i:i+k]+=z/k; m=r.n(2,20); q[i+k:i+k+m]-=z*r.u(.7,1.1)*r.g.dirichlet(np.full(len(q[i+k:i+k+m]),.8))
WORLDS=list(Q)
def make(w,h,bank=BANK):
    if w not in Q: return scen.make(w,h,bank)                                  # o1, o2 with own seeds: what a protection costs in ordinary markets
    s=[bank,zlib.crc32(w.encode()),h]; g=np.random.default_rng(s); o,_=raw(g,h%4,False); x=dict(fund=np.full(DT,np.nan),mult=1.,late=0,bad=None,ev={},hurt=None,kset={}); r=G_(g,False); SEEN.clear(); Q[w](o,x,W0,LT,r)
    d=o.r.sum(1); z=np.flatnonzero(d<ln(.52)); o.r[z]*=(ln(.52)/d[z])[:,None]                                    # no day beyond about -48%
    crashmodel(o,range(PRE,LT),g); q=o.r.sum(1); big=np.flatnonzero(q[PRE:LT-1]<ln(.88))+PRE; crashmodel(o,[t for t in big if t>=W0 and g.random()<.6],g,True)       # 6 in 10 of the days beyond -12% cost the crash orders
    for t,(a,b) in x.pop('kset').items(): o.kd[t],o.km[t]=a,b
    if x['ev'].get('evK',0)>0: t=min(int(x['ev']['ev'])//24+PRE,LT-1); o.kd[t]=min(o.kd[t],0); o.km[t]=min(o.km[t],0)
    fu=funding(o,g,g.uniform(.0,.10)); x['fund']=np.where(np.isnan(x['fund']),fu,x['fund']); x['seen']=np.array(sorted(SEEN))-PRE; return _fin(o,x),x
