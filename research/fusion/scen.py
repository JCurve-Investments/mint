"""AP's 26 market families (training and development). Built on the four price mechanisms of playground/pg.py (real blocks, swing memory, many time scales, crowd); every length is drawn on a log scale.
make(name,h,bank) -> (M,x). bank 31001 training, 32001 development (wider ranges, other seeds). + two ordinary worlds."""
from rules4 import *
import pg,zlib
from pg import raw,pour,crash,G_,starts,after,trendy,spells,funding,gold,sz,toward,_fin,LT,DT,PRE,W0,S0,ln
F={}
def fam(n): return lambda f:(F.__setitem__(n,f),f)[1]
def ses(o,d): return d+next((k for k in range(12) if o.ses[min(d+k,LT-1)]),0)
def seg(o,r,a,b,lo,hi): t=a; return t
def arr(x): 
    if x['bad'] is None: x['bad']=np.zeros(DT,bool)
    if x['hurt'] is None: x['hurt']=np.ones(DT)
def thin(x,r,i,n,lo=1.5,hi=8.):
    arr(x); a=max(i,0); b=min(i+n,DT)
    if b>a: x['bad'][a:b]|=r.g.random(b-a)<.6; x['hurt'][a:b]=np.maximum(x['hurt'][a:b],r.g.uniform(lo,hi,b-a))
def quiet(o,a,b,k): o.r[a:b]*=k; o.hh[a:b]*=k; o.ll[a:b]*=k
def drift(o,r,a,b,lo,hi):
    pour(o,r.g,a,b,(b-a)/365*ln(r.u(lo,hi)))
@fam('01 strong bull')
def _(o,x,a,b,r): trendy(o,r,a,b,1.9,3.2)
@fam('02 slow bull')
def _(o,x,a,b,r): quiet(o,PRE,LT,r.u(.5,.8)); trendy(o,r,a,b,1.1,1.35)
@fam('03 long bear')
def _(o,x,a,b,r): trendy(o,r,a,b,.4,.65)
@fam('04 gradual decline')
def _(o,x,a,b,r): quiet(o,PRE,LT,r.u(.5,.9)); drift(o,r,a,b,.62,.85)
@fam('05 sideways')
def _(o,x,a,b,r): pg.wandering(o,x,a,b,r,1.)
@fam('06 false breakouts')
def _(o,x,a,b,r): [pg.fair_starts,pg.hostile_starts,pg.range_traps,pg.failures_then_giant][int(r.g.integers(4))](o,x,a,b,r,1.)
@fam('07 sudden crashes')
def _(o,x,a,b,r): [pg.black_days,pg.forced_selling][int(r.g.integers(2))](o,x,a,b,r,1.)
@fam('08 sudden recoveries')
def _(o,x,a,b,r):
    def f(t): n=r.n(20,160); y=ln(1-r.u(.2,.45)); pour(o,r.g,t,t+n,y); t+=n; crash(o,r.g,min(t,LT-6),-y*r.u(.3,.7),r.n(6,72)); m=r.n(10,120); pour(o,r.g,t+3,t+3+m,-y*r.u(.1,.7)); return t+3+m
    spells(o,r,a,b,f)
@fam('09 V recoveries')
def _(o,x,a,b,r): pg.sudden_v(o,x,a,b,r,1.)
@fam('10 crash and recovery cycles')
def _(o,x,a,b,r):
    t=a; D=[]
    while t<b-20: d=ln(1-r.u(.18,.38)); crash(o,r.g,min(t,LT-6),d,r.n(3,60)); D+=[t,t+1]; n=r.n(15,200); pour(o,r.g,t+3,t+3+n,-d*r.u(.7,1.5)); t+=n+3+r.n(3,60)
    pg.mark(o,r,D)
@fam('11 extremely volatile')
def _(o,x,a,b,r): quiet(o,a,b,r.u(1.4,2.)); trendy(o,r,a,b,.8,1.5)
@fam('12 calm then crash')
def _(o,x,a,b,r):
    t=a; D=[]
    while t<b-50:
        n=r.n(40,260); e=min(t+n,b-5); quiet(o,t,e,r.u(.35,.6)); pour(o,r.g,t,e,r.u(.05,.35)); d=ses(o,min(e,LT-14)) if r.p(.5) else min(e,LT-8)
        if r.p(.6):
            crash(o,r.g,d,ln(1-r.u(.18,.42)),r.n(1,30)); D+=[d,d+1]
            if r.p(.5) and o.ses[d]: o.g[d]=ln(1-r.u(.02,.07))
            if r.p(.5): thin(x,r,d-PRE,r.n(2,12))
        t=e+r.n(10,200)
    pg.mark(o,r,D)
@fam('13 no trends')
def _(o,x,a,b,r):
    k=.5**(1/r.n(8,60)); X=np.zeros(LT); y=0.
    for d in range(a,b): m=o.r[d].sum(); X[d]=-(1-k)*y; y+=m+X[d]
    toward(o,X)
@fam('14 changing regimes')
def _(o,x,a,b,r):
    t=a
    while t<b:
        n=r.n(20,300); e=min(t+n,b); quiet(o,t,e,r.u(.5,1.6)); k=int(r.g.integers(4)); z=sz(r,n,.6,1.8)
        if k<2: pour(o,r.g,t,e,z*(1 if k else -1))
        elif k==2: pour(o,r.g,t,e,0.)
        t=e
def cross(bl,bh,gl,gh):
    def f(o,x,a,b,r): trendy(o,r,a,b,bl,bh); gold(o,a,b,r.g,gl,gh)
    return f
F['15 Bitcoin up, gold down']=cross(1.3,2.2,-.18,-.05); F['16 gold up, Bitcoin down']=cross(.45,.8,.10,.28); F['17 both up']=cross(1.3,2.2,.10,.28)
@fam('18 both crash')
def _(o,x,a,b,r): pg.all_fall(o,x,a,b,r,1.)
@fam('19 links change')
def _(o,x,a,b,r):
    t=a; q=o.r.sum(1); s=q.std(); sg=o.g[o.ses].std()
    while t<b: n=r.n(20,300); e=min(t+n,b); c=r.g.choice([-.7,-.4,0,.5,.8]); z=o.ses[t:e]; o.g[t:e]=np.where(z,(1-c*c)**.5*o.g[t:e]+c*sg*np.clip(q[t:e]/s,-3.5,3.5),0.); t=e
    trendy(o,r,a,b,.8,1.6); gold(o,a,b,r.g,-.08,.15)
@fam('20 negative funding')
def _(o,x,a,b,r): trendy(o,r,a,b,.7,1.4); x['fund']=np.clip(-r.u(.03,.25)+pg.ar(r.g.standard_normal(DT),.97)*.08,-.8,.1)
@fam('21 costs jump')
def _(o,x,a,b,r):
    trendy(o,r,a,b,.9,1.7); arr(x); i=S0+r.n(20,500); x['hurt'][i:]=r.u(2.5,6.)
@fam('22 thin markets')
def _(o,x,a,b,r):
    trendy(o,r,a,b,.8,1.6)
    for _ in range(int(r.g.integers(4,12))): d=a+int(r.g.integers(0,b-a-20)); thin(x,r,d-PRE,r.n(5,60),2,10); crash(o,r.g,d,r.g.choice([-1,1])*r.u(.05,.2),r.n(2,24))
    o.kd[a:b]=np.minimum(o.kd[a:b],0)
def fail(o,x,a,b,r,phi):
    d=ses(o,a+int(r.g.integers(60,b-a-80))); crash(o,r.g,d,ln(1-r.u(.1,.4)),r.n(3,24)); x['ev']=dict(ev=24*(d-PRE)+13,phi=phi,evK=phi*.66,delay=96); thin(x,r,d-PRE,10,2,8); return d
@fam('23 exchange fails')
def _(o,x,a,b,r): trendy(o,r,a,b,.9,1.8); fail(o,x,a,b,r,float(r.g.choice([.5,.9])))
@fam('24 forced closing')
def _(o,x,a,b,r):
    trendy(o,r,a,b,.7,1.4); q=o.r.reshape(-1)
    for _ in range(int(r.g.integers(1,4))):
        d=a+int(r.g.integers(20,b-a-40)); n=r.n(1,96); i=24*d+int(r.g.integers(0,24)); z=ln(1+r.u(.4,1.5)); q[i:i+n]+=z*r.g.dirichlet(np.full(n,.6)); m=r.n(6,240); q[i+n:i+n+m]-=z*r.u(.2,1.)*r.g.dirichlet(np.full(len(q[i+n:i+n+m]),.8)); j=d-PRE; x['fund'][j:j+30]=-r.u(.1,.8)
@fam('25 missing data, late orders')
def _(o,x,a,b,r):
    pg.wrong_prices(o,x,a,b,r,1.); arr(x)
    if r.p(.4): x['late']=1
    else: x['bad']|=r.g.random(DT)<r.u(.1,.6)
@fam('26 many troubles at once')
def _(o,x,a,b,r):
    [pg.traps_in_bear,pg.crisis_in_recovery,pg.weak_trend_failure,pg.costly_double_crash][int(r.g.integers(4))](o,x,a,b,r,1.)
    j=S0+int(r.g.integers(0,500)); x['fund'][j:j+200]=np.where(np.isnan(x['fund'][j:j+200]),-r.u(.05,.4),x['fund'][j:j+200]); x['mult']=r.u(1.,2.5)
    if x['bad'] is not None: x['bad']=np.array(x['bad'],bool)
    if not x['ev'] and r.p(.3): D0=o.kd.copy(); x['ev']=dict(ev=24*(S0+int(r.g.integers(100,900)))+13,phi=.5,evK=1/3,delay=96)
@fam('o1 ordinary, like the past')
def _(o,x,a,b,r): trendy(o,r,a,b,1.2,2.2)
@fam('o2 ordinary, slower')
def _(o,x,a,b,r): quiet(o,PRE,LT,r.u(.6,.9)); trendy(o,r,a,b,1.,1.4)
WORLDS=list(F); STRESS=WORLDS[:26]; ORD=WORLDS[26:]
def make(w,h,bank=31001):
    s=[bank,zlib.crc32(w.encode()),h]; g=np.random.default_rng(s); wide=bank>=32001; o,_=raw(g,h%4,wide); x=dict(fund=np.full(DT,np.nan),mult=1.,late=0,bad=None,ev={},hurt=None); r=G_(g,wide); ev=[]; real=pg.crashmodel; kd0=o.kd.copy()
    def note(o_,days,rng,hostile=False): ev.extend(d for d in days if d<LT-1)
    pg.crashmodel=note
    try: F[w](o,x,W0,LT,r)
    finally: pg.crashmodel=real
    ko,km=o.kd.copy(),o.km.copy(); real(o,range(PRE,LT),g)
    if ev: real(o,ev,g,True)
    if x['ev']: d=min(int(x['ev']['ev'])//24+PRE,LT-1); o.kd[d],o.km[d]=min(ko[d],0),min(km[d],0)
    if x['hurt'] is not None: x['hurt']=np.maximum(np.nan_to_num(x['hurt'],nan=1.),1.)
    fu=funding(o,g,g.uniform(.0,.10)); x['fund']=np.where(np.isnan(x['fund']),fu,x['fund']); return _fin(o,x),x
