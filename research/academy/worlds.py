"""Training and development worlds. A world is a list of pieces; every piece shapes days a..b of a raw history from generator 1 or 2.
u(lo,hi) draws from a range; the development bank stretches every range by a quarter to both sides. Gold's total equals T-bills unless a world says otherwise."""
from base import *
from gen import force,plunge,goldto,crashmodel,noedge,GEN
ln=np.log
class R:
    def __init__(s,rng,wide): s.g=rng; s.w=wide
    def u(s,a,b): m=(b-a)*(.25 if s.w else 0); return s.g.uniform(a-m,b+m)
    def n(s,a,b): return max(int(round(s.u(a,b))),1)
def tot(o,a,b): return o.r[a:b].sum()
def go(o,a,b,x): 
    if b>a: force(o,a,b,x)
def gflat(o,a,b): goldto(o,o.ir[a:b].sum(),a,b)
def vol(o,a,b,k,kg=1.):
    k=np.broadcast_to(np.asarray(k,float),(b-a,)); o.r[a:b]*=k[:,None]; o.hh[a:b]*=k[:,None]; o.ll[a:b]*=k[:,None]; o.g[a:b]*=kg; o.km[a:b]=np.maximum(o.km[a:b]*k,-.9)
def cut(a,b,*f): f=np.cumsum(np.array(f,float)/sum(f)); return [a]+[a+int(round((b-a)*q)) for q in f]
def hit(o,d,x,hours,r,hostile=True):
    """a sudden move: log move x inside `hours` from a random hour of day d; crash orders fill and lose if hostile"""
    if d>=LT-3: return
    h=int(r.g.integers(0,12)); hours=min(hours,24*(LT-d)-h-1); plunge(o,d,x,hours,h,r.g)
    if x<0: crashmodel(o,range(d,min(d+hours//24+1,LT-1)),r.g,hostile)
def legs(o,a,b,r,dn,up,first=False):
    t=a; q=first
    while t<b:
        (l0,l1),(x0,x1)=(up if q else dn); n=r.n(l0,l1); x=ln(1+r.u(x0,x1)*(1 if q else -1)); e=min(t+n,b); go(o,t,e,x*(e-t)/n); t=e; q=not q
P={}
def piece(fam): return lambda f:(P.__setitem__(f.__name__,(fam,f)),f)[1]
# ---- rising
@piece('rising')
def bull_explosive(o,x,a,b,r): c=cut(a,b,1,1); go(o,a,c[1],ln(r.u(5,9))); go(o,c[1],b,ln(r.u(1,1.4))); gflat(o,a,b)
@piece('rising')
def bull_slow(o,x,a,b,r): vol(o,a,b,.6); go(o,a,b,(b-a)/365*ln(r.u(1.18,1.35))); gflat(o,a,b)
@piece('rising')
def bull_weak(o,x,a,b,r): go(o,a,b,(b-a)/365*ln(r.u(1.05,1.12))); gflat(o,a,b)
@piece('rising')
def parabolic(o,x,a,b,r):
    c=cut(a,b,6,3,2,1); T_=ln(r.u(5,9)); [go(o,c[i],c[i+1],T_*q) for i,q in enumerate((.10,.2,.3,.4))]; gflat(o,a,b)
@piece('rising')
def bubble(o,x,a,b,r): c=cut(a,b,r.u(3,5),1,2); go(o,a,c[1],ln(r.u(4,7))); go(o,c[1],c[2],ln(1-r.u(.6,.8))); go(o,c[2],b,0.); gflat(o,a,b)
@piece('rising')
def bull_corrections(o,x,a,b,r): legs(o,a,b,r,((20,35),(.2,.3)),((90,130),(.5,.9)),True); gflat(o,a,b)
@piece('rising')
def bull_calming(o,x,a,b,r): vol(o,a,b,np.linspace(1.3,.5,b-a)); go(o,a,b,ln(r.u(2.5,4))); gflat(o,a,b)
@piece('rising')
def bull_wilder(o,x,a,b,r): vol(o,a,b,np.linspace(.6,1.6,b-a)); go(o,a,b,ln(r.u(2.5,4))); gflat(o,a,b)
# ---- falling
@piece('falling')
def bear_gradual(o,x,a,b,r): go(o,a,b,ln(1-r.u(.5,.7))); gflat(o,a,b)
@piece('falling')
def bear_deep(o,x,a,b,r): go(o,a,b,ln(1-r.u(.8,.92))); gflat(o,a,b)
@piece('falling')
def crash_sudden(o,x,a,b,r): d=a+r.n(.2*(b-a),.6*(b-a)); go(o,a,d,ln(r.u(1.3,2))); hit(o,d,ln(1-r.u(.4,.6)),r.n(24,60),r); go(o,d+4,b,0.); gflat(o,a,b)
@piece('falling')
def flash_crash(o,x,a,b,r):
    for _ in range(3):
        d=a+int(r.g.integers(30,b-a-10)); y=ln(1-r.u(.25,.4)); i=24*d+int(r.g.integers(0,18)); q=o.r.reshape(-1); w=r.g.dirichlet(np.ones(3)); q[i:i+3]+=y*w; q[i+3:i+27]-=y/24*r.u(.8,1.); crashmodel(o,[d],r.g)
    gflat(o,a,b)
@piece('falling')
def bubble_collapse(o,x,a,b,r): c=cut(a,b,1,.35,2); go(o,a,c[1],ln(r.u(2.5,4))); go(o,c[1],c[2],ln(1-r.u(.6,.75))); go(o,c[2],b,ln(1-r.u(.2,.4))); gflat(o,a,b)
@piece('falling')
def cascade(o,x,a,b,r):
    d=a+r.n(.2*(b-a),.6*(b-a)); go(o,a,d,ln(r.u(1.2,1.8)))
    for k in range(3): hit(o,d+4*k,ln(1-r.u(.14,.26)),r.n(6,24),r)
    go(o,d+14,b,0.); gflat(o,a,b)
@piece('falling')
def bear_rallies(o,x,a,b,r): legs(o,a,b,r,((50,80),(.28,.42)),((20,40),(.2,.4))); gflat(o,a,b)
@piece('falling')
def bear_norecovery(o,x,a,b,r): c=cut(a,b,1,2); go(o,a,c[1],ln(1-r.u(.6,.8))); vol(o,c[1],b,.6); go(o,c[1],b,0.); gflat(o,a,b)
# ---- sideways
def flat(o,a,b,k=91): [go(o,t,min(t+k,b),0.) for t in range(a,b,k)]
@piece('sideways')
def quiet(o,x,a,b,r): vol(o,a,b,r.u(.35,.5)); flat(o,a,b); gflat(o,a,b)
@piece('sideways')
def wild_flat(o,x,a,b,r): vol(o,a,b,r.u(1.3,1.6)); flat(o,a,b); gflat(o,a,b)
@piece('sideways')
def false_breakouts(o,x,a,b,r): legs(o,a,b,r,((8,18),(.1,.16)),((12,25),(.12,.2)),True); go(o,a,b,0.); gflat(o,a,b)
@piece('sideways')
def false_recoveries(o,x,a,b,r): legs(o,a,b,r,((40,70),(.2,.32)),((15,35),(.2,.35))); gflat(o,a,b)
@piece('sideways')
def short_trends(o,x,a,b,r): legs(o,a,b,r,((28,45),(.15,.25)),((28,45),(.18,.33)),True); go(o,a,b,0.); gflat(o,a,b)
@piece('sideways')
def stagnation(o,x,a,b,r): vol(o,a,b,.75); go(o,a,b,0.); gflat(o,a,b)
@piece('sideways')
def cost_heavy(o,x,a,b,r): x['mult']=3.; go(o,a,b,(b-a)/365*ln(1.08)); gflat(o,a,b)
@piece('sideways')
def no_information(o,x,a,b,r): pass                                                   # replaced whole by gen.noedge, crash income gone
# ---- recoveries
@piece('recovery')
def v_shape(o,x,a,b,r):
    t=a
    while t+170<=b: n,m,k=r.n(40,70),r.n(40,70),r.n(20,60); f=1-r.u(.4,.55); go(o,t,t+n,ln(f)); go(o,t+n,t+n+m,-ln(f)); go(o,t+n+m,min(t+n+m+k,b),0.); t+=n+m+k
    if t<b: go(o,t,b,0.)
    gflat(o,a,b)
@piece('recovery')
def w_shape(o,x,a,b,r):
    t=a
    while t+260<=b: f=ln(1-r.u(.4,.5)); n=r.n(35,55); [go(o,t+i*n,t+(i+1)*n,f*q) for i,q in enumerate((1,-.7,.7,-1.))]; go(o,t+4*n,min(t+4*n+40,b),0.); t+=4*n+40
    if t<b: go(o,t,b,0.)
    gflat(o,a,b)
@piece('recovery')
def slow_recovery(o,x,a,b,r): c=cut(a,b,1,6); f=ln(1-r.u(.5,.65)); go(o,a,c[1],f); go(o,c[1],b,-f); gflat(o,a,b)
@piece('recovery')
def partial_recovery(o,x,a,b,r): c=cut(a,b,1,1.5,2); f=ln(1-r.u(.55,.7)); go(o,a,c[1],f); go(o,c[1],c[2],-.5*f); go(o,c[2],b,0.); gflat(o,a,b)
@piece('recovery')
def renewed_crash(o,x,a,b,r): c=cut(a,b,1,1,.4,1.5); f=ln(1-r.u(.45,.6)); go(o,a,c[1],f); go(o,c[1],c[2],-.8*f); go(o,c[2],c[3],1.1*f); go(o,c[3],b,0.); gflat(o,a,b)
@piece('recovery')
def no_warning(o,x,a,b,r):
    for t in range(a,b-80,180): vol(o,t,min(t+100,b),.6); go(o,t,min(t+100,b),ln(1-r.u(.05,.2))); hit(o,t+100,ln(1+r.u(.25,.45)),r.n(30,72),r); go(o,t+104,min(t+180,b),ln(r.u(.95,1.25)))
    gflat(o,a,b)
@piece('recovery')
def recovery_strong(o,x,a,b,r): c=cut(a,b,1,2); f=ln(1-r.u(.6,.75)); go(o,a,c[1],f); go(o,c[1],b,-f+ln(r.u(1.3,2))); gflat(o,a,b)
# ---- changing regimes
@piece('regime')
def bull_to_bear(o,x,a,b,r): m=a+r.n(.4*(b-a),.6*(b-a)); go(o,a,m,ln(r.u(2.5,4))); go(o,m,b,ln(1-r.u(.6,.75))); gflat(o,a,b)
@piece('regime')
def bear_to_bull(o,x,a,b,r): m=a+r.n(.4*(b-a),.6*(b-a)); go(o,a,m,ln(1-r.u(.6,.75))); go(o,m,b,ln(r.u(2.5,4))); gflat(o,a,b)
@piece('regime')
def trend_to_sideways(o,x,a,b,r): m=a+r.n(.4*(b-a),.6*(b-a)); go(o,a,m,ln(r.u(2.5,4))); flat(o,m,b); gflat(o,a,b)
@piece('regime')
def sideways_to_trend(o,x,a,b,r): m=a+r.n(.4*(b-a),.6*(b-a)); flat(o,a,m); go(o,m,b,ln(r.u(2.5,4))); gflat(o,a,b)
@piece('regime')
def calm_to_storm(o,x,a,b,r): m=a+r.n(.4*(b-a),.6*(b-a)); vol(o,a,m,.5); go(o,a,m,ln(1.4)); vol(o,m,b,1.8); go(o,m,b,ln(r.u(.6,1.2))); gflat(o,a,b)
@piece('regime')
def repeated_changes(o,x,a,b,r):
    t=a
    while t<b: e=min(t+r.n(110,220),b); k=int(r.g.integers(4)); (go(o,t,e,(e-t)/365*ln(3)) if k==0 else go(o,t,e,(e-t)/365*ln(.35)) if k==1 else flat(o,t,e) if k==2 else (vol(o,t,e,1.6),go(o,t,e,0.))); t=e
    gflat(o,a,b)
@piece('regime')
def signal_dies(o,x,a,b,r):                                                            # trends pay at first, then every 60 days are undone in the next 60
    m=a+(b-a)//2; go(o,a,m,ln(r.u(2.5,4))); s=1
    for t in range(m,b,45): go(o,t,min(t+45,b),s*r.u(.12,.25)); s=-s
    gflat(o,a,b)
@piece('regime')
def passing_break(o,x,a,b,r): c=cut(a,b,1,1,1); go(o,a,c[1],ln(r.u(1.8,2.6))); legs(o,c[1],c[2],r,((14,24),(.1,.17)),((14,24),(.12,.2))); go(o,c[2],b,ln(r.u(1.8,2.6))); gflat(o,a,b)
# ---- Bitcoin with gold
def yrs(a,b): return (b-a)/365
@piece('cross')
def both_up(o,x,a,b,r): go(o,a,b,yrs(a,b)*ln(r.u(1.3,1.6))); goldto(o,yrs(a,b)*ln(r.u(1.12,1.2)),a,b)
@piece('cross')
def both_down(o,x,a,b,r): go(o,a,b,ln(1-r.u(.55,.75))); goldto(o,ln(1-r.u(.25,.4)),a,b)
@piece('cross')
def btc_up_gold_down(o,x,a,b,r): go(o,a,b,yrs(a,b)*ln(r.u(1.3,1.6))); goldto(o,ln(1-r.u(.2,.35)),a,b)
@piece('cross')
def gold_up_btc_down(o,x,a,b,r): go(o,a,b,ln(1-r.u(.55,.75))); goldto(o,yrs(a,b)*ln(r.u(1.12,1.2)),a,b)
@piece('cross')
def correlated(o,x,a,b,r):
    q=o.r.sum(1); s=q[a:b].std(); z=o.ses[a:b]; sg=o.g[a:b][z].std(); c=r.u(.6,.8); o.g[a:b]=np.where(z,(1-c*c)**.5*o.g[a:b]+c*sg/s*q[a:b],0.); go(o,a,b,yrs(a,b)*ln(r.u(.9,1.2))); gflat(o,a,b)
@piece('cross')
def gold_shields(o,x,a,b,r): c=cut(a,b,1,1); go(o,a,c[1],ln(1-r.u(.5,.7))); goldto(o,ln(r.u(1.25,1.45)),a,c[1]); go(o,c[1],b,ln(r.u(1.2,1.8))); goldto(o,0.,c[1],b)
@piece('cross')
def gold_fails(o,x,a,b,r):
    for _ in range(3):
        d=a+int(r.g.integers(30,b-a-10)); d+=next((k for k in range(8) if o.ses[d+k]),0); hit(o,d,ln(1-r.u(.2,.32)),18,r); o.g[d]=ln(1-r.u(.04,.08))
    go(o,a,b,ln(r.u(.5,.9))); goldto(o,ln(1-r.u(.1,.25)),a,b)
@piece('cross')
def funding_gone(o,x,a,b,r): go(o,a,b,ln(1-r.u(.3,.5))); x['fund'][a-PRE:b-PRE]=r.u(-.12,-.04); o.res[a:b]=o.ir[a:b]; o.kd[a:b]=np.minimum(o.kd[a:b],0); gflat(o,a,b)
# ---- extreme futures
@piece('extreme')
def long_rise(o,x,a,b,r): go(o,a,b,yrs(a,b)*ln(r.u(1.4,1.7))); gflat(o,a,b)
@piece('extreme')
def slower_rise(o,x,a,b,r): vol(o,a,b,.8); go(o,a,b,yrs(a,b)*ln(r.u(1.06,1.14))); gflat(o,a,b)
@piece('extreme')
def lost_years(o,x,a,b,r): go(o,a,b,ln(r.u(.85,1.1))); gflat(o,a,b)
@piece('extreme')
def permanent_decline(o,x,a,b,r): c=cut(a,b,1,1); go(o,a,c[1],ln(1-r.u(.8,.9))); vol(o,c[1],b,1.2); go(o,c[1],b,ln(1-r.u(.6,.8))); gflat(o,a,b)
@piece('extreme')
def many_cycles(o,x,a,b,r): legs(o,a,b,r,((60,110),(.5,.65)),((110,170),(1.2,2.2)),True); gflat(o,a,b)
@piece('extreme')
def mature(o,x,a,b,r): vol(o,a,b,np.linspace(.8,.35,b-a)); go(o,a,b,yrs(a,b)*ln(r.u(1.07,1.13))); gflat(o,a,b)
@piece('extreme')
def weaker_trend(o,x,a,b,r):                                                          # half of each 30-day move is taken back in the next 30 days
    last=0.
    for t in range(a,b,30): e=min(t+30,b); m=tot(o,t,e); go(o,t,e,m-.5*last+30/365*ln(1.05)*.0); last=m
    go(o,a,b,yrs(a,b)*ln(r.u(1.0,1.1))); gflat(o,a,b)
# ---- operations
@piece('operations')
def late_and_dear(o,x,a,b,r): x['mult']=2.; x['late']=1
@piece('operations')
def thin_markets(o,x,a,b,r):
    c=np.r_[0,o.r.reshape(-1).cumsum()[:-1]].reshape(LT,24); g=((c+o.hh).max(1)-(c+o.ll).min(1)); bad=np.zeros(LT,bool); bad[a:b]=g[a:b]>np.quantile(g[a:b],.95); x['bad']=bad[PRE:]; x['hurt']=np.where(bad,r.g.uniform(3,10,LT),1.)[PRE:]; o.kd[bad]=np.minimum(o.kd[bad],0)
@piece('operations')
def exchange_fails(o,x,a,b,r):
    d=a+int(r.g.integers(60,b-a-60)); d+=next(k for k in range(12) if o.ses[d+k]); plunge(o,d,ln(1-r.u(.25,.4)),6,6,r.g); o.g[d]=ln(.94); o.kd[d]=-.35; o.km[d]=-.42; x['ev']=dict(ev=24*(d-PRE)+13,phi=.5,evK=1/3,delay=96); x['hurt']=np.ones(DT); x['hurt'][d-PRE:d-PRE+10]=5.
@piece('operations')
def squeeze(o,x,a,b,r): d=a+int(r.g.integers(40,b-a-30)); i=24*d+int(r.g.integers(1,20)); q=o.r.reshape(-1); q[i]+=ln(r.u(1.7,2.2)); q[i+1:i+25]+=ln(.75)/24
@piece('operations')
def funding_reversal(o,x,a,b,r):
    for _ in range(2): d=a+int(r.g.integers(20,b-a-70)); go(o,d,d+40,ln(r.u(1.5,2))); x['fund'][d-PRE:d-PRE+60]=-r.u(.3,.6)
    gflat(o,a,b)
# ---- adversarial: the market sees MINT's own books (version 6) and strikes
def strike(o,x,a,b,r,rule):
    t=a; k=0
    while t<b-6 and k<60:
        M=finish(o,x); w,_=btc(M); s=w[4*(t-PRE)::4]; j=rule(o,t,w[::4][:DT],r); k+=1
        if j is None: break
        t=max(j,t+1)
@piece('adversarial')
def crash_after_entry(o,x,a,b,r):
    def f(o,t,w,r):
        e=[d for d in range(max(t-PRE,1),b-PRE-6) if w[d]>=.2 and w[d-1]<.2]
        if not e: return None
        d=e[0]+PRE; 
        if r.g.random()<.6: hit(o,d+1,ln(1-r.u(.12,.22)),r.n(10,60),r); go(o,d+5,min(d+45,b),r.u(.08,.18))
        return d+20
    strike(o,x,a,b,r,f); gflat(o,a,b)
@piece('adversarial')
def rally_after_exit(o,x,a,b,r):
    def f(o,t,w,r):
        e=[d for d in range(max(t-PRE,1),b-PRE-6) if w[d]<.05 and w[d-1]>=.05]
        if not e: return None
        d=e[0]+PRE
        if r.g.random()<.6: hit(o,d+1,ln(1+r.u(.12,.22)),r.n(10,60),r); go(o,d+5,min(d+40,b),-r.u(.08,.18))
        return d+20
    strike(o,x,a,b,r,f); gflat(o,a,b)
@piece('adversarial')
def brake_edge(o,x,a,b,r):
    """losses that stop just past the brake's border, then a jump up while the size is halved"""
    def f(o,t,w,r):
        M=finish(o,x); p=M.p[::24][:-1]; v=eng.evol(p); s=np.zeros(DT); s[30:]=p[30:]/p[:-30]-1; H,B=book(p,s,v,np.full(DT,np.nan),.4,365.,False,True,False,tuple(OPT.values())); e=[d for d in range(max(t-PRE,1),b-PRE-50) if (B[d] and not B[d-1])]
        q=[d for d in range(max(t-PRE,1),b-PRE-50) if H[d]>.3 and H[d-1]<=.3]
        if e and (not q or e[0]<=q[0]): d=e[0]+PRE; go(o,d+1,d+15,ln(1+r.u(.2,.35))); return d+16
        if q: d=q[0]+PRE; go(o,d+1,d+9,ln(1-r.u(.12,.2))); return d+10
    strike(o,x,a,b,r,f); gflat(o,a,b)
@piece('adversarial')
def endless_false_trends(o,x,a,b,r):
    def f(o,t,w,r):
        d=t-PRE
        if d>=b-PRE-30: return None
        if w[d]<.1: go(o,t,t+12,r.u(.12,.2)); return t+12
        go(o,t,t+8,-r.u(.1,.18)); return t+8
    strike(o,x,a,b,r,f); gflat(o,a,b)
@piece('adversarial')
def everything_falls(o,x,a,b,r):
    def f(o,t,w,r):
        e=[d for d in range(max(t-PRE,1),b-PRE-10) if w[d]>=.35 and o.ses[d+PRE+1]]
        if not e: return None
        d=e[0]+PRE; hit(o,d+1,ln(1-r.u(.2,.3)),18,r); o.g[d+1]=ln(1-r.u(.05,.09)); go(o,d+4,min(d+90,b),r.u(.1,.3)); return d+150
    strike(o,x,a,b,r,f); gflat(o,a,b)
@piece('adversarial')
def false_dawn(o,x,a,b,r):
    for t in range(a,b-150,180): go(o,t,t+30,ln(1-r.u(.3,.4))); go(o,t+30,t+65,ln(1+r.u(.3,.45))); go(o,t+65,t+90,ln(1-r.u(.3,.42))); go(o,t+90,t+180,r.u(.2,.5))
    gflat(o,a,b)
@piece('adversarial')
def rise_drains_cash(o,x,a,b,r):
    d=a+int(r.g.integers(30,b-a-90)); go(o,d,d+15,ln(r.u(1.7,2.3))); x['fund'][d-PRE:d-PRE+60]=-r.u(.5,.9); hit(o,d+17,ln(1-r.u(.25,.4)),24,r); gflat(o,a,b)
@piece('neutral')
def neutral(o,x,a,b,r): pass
@piece('neutral')
def sober(o,x,a,b,r): go(o,a,b,yrs(a,b)*ln(1.12)); gflat(o,a,b)
ALL=list(P); FAM={w:P[w][0] for w in ALL}
def funding(o,rng):
    """yearly rate by day: 2% + .15 x the last 30 days' move, between -10 and 60%, with slow noise; known only after the day"""
    q=o.r.sum(1); c=np.r_[0,np.cumsum(q)]; m=np.r_[np.zeros(30),c[30:]-c[:-30]][:LT]; return np.clip(.02+.15*m+gen.ar(rng.standard_normal(LT),.95)*.03,-.10,.60)[PRE:]
def make(w,g,h,bank=7001):
    """(M,x) of world w, generator g, history h. bank 7001 training, 8001 development (wider ranges)"""
    s=[bank,g,h]; o=GEN[g](np.random.default_rng(s)); r=R(np.random.default_rng(s+[1]),bank>=8000); x=dict(fund=np.full(DT,np.nan),mult=1.,late=0,bad=None,ev={},hurt=None)
    if w=='no_information': o=noedge(o,g,r.g,s); o.kd=np.minimum(o.kd,0)
    x['fund'][:]=.03; f0=x['fund'].copy(); P[w][1](o,x,W0,LT,r); f=funding(o,np.random.default_rng(s+[2])); x['fund']=np.where(x['fund']!=f0,x['fund'],f)
    return finish(o,x),x
if __name__=='__main__':
    import time
    print(len(ALL),{f:sum(v==f for v in FAM.values()) for f in dict.fromkeys(FAM.values())})
    for w in ALL:
        t=time.time(); z=[]
        for g in(1,2):
            for h in range(6):
                M,x=make(w,g,h); p=M.p[24*S0::24]; assert np.isfinite(M.p).all() and (M.H>=np.maximum(M.p[1:],M.p[:-1])-1e-6).all() and (M.L<=np.minimum(M.p[1:],M.p[:-1])+1e-6).all() and (M.g>0).all() and (M.kd>-1).all(),w; l=np.diff(np.log(p)); z.append((p[-1]/p[0],100*l.std()*365**.5,100*np.expm1(l).min(),fall(np.expm1(l)),M.g.iloc[-1]/M.g.iloc[len(M.g)-round(N3/7*5*.965)],100*x['fund'][S0:].mean(),M.kd[S0:].sum()/3*10))
        z=np.median(z,0); print(f'{FAM[w]:12s}{w:22s} end x{z[0]:.2f} swing {z[1]:.0f} worst day {z[2]:.0f} fall {z[3]:.0f} gold x{z[4]:.2f} funding {z[5]:.1f} crash income {z[6]:.2f} ms {1000*(time.time()-t)/12:.0f}')
