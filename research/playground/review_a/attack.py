"""Adversary bank, review A. make(world,h) -> (M,x) for rules.one2. python3 -B attack.py <histories> <part> <parts> -> /tmp/pg_a/part_<p>.pkl. Paper research, nothing after 30 June 2025."""
import sys,os; sys.path.insert(0,'/home/user/mint/research/playground')
from train import *
from pg import pour,toward,gold,crash,G_,funding,OKD,GP,RVd,DR,_fin
from gen import crashmodel
BANK=31001; SG=.036; P={}
_C=np.log(eng.cut(pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet'))); COIN=[_C[c].dropna().diff().dropna().values for c in _C]      # ten other coins, daily, cut at June 2025
def world(kind): return lambda f:(P.__setitem__(f.__name__,(kind,f)),f)[1]
# ---------------- two new kinds of raw days
@njit(cache=True)
def _clock(z,e,ph,lev):
    """a market clock: the day's activity wanders and falls speed it up"""
    n=len(z); o=np.zeros(n); x=0.
    for i in range(n): a=np.exp(x-.12); o[i]=a**.5*z[i]; x=ph*x+(1-ph*ph)**.5*.5*e[i]+lev*max(-o[i],0.)-lev*.4
    return o
def raw(g,m):
    n=LT; o=gen.dayset(gen.blocks(g,n)); lvl=.034*np.exp(g.uniform(-.3,.25)); ix=g.choice(OKD,n)
    if m==0: q=_clock(np.clip(g.standard_t(4.5,n)*(2.5/4.5)**.5,-8,8),g.standard_normal(n),g.uniform(.90,.985),g.uniform(.03,.10))
    else:
        q=[]
        while sum(map(len,q))<n: c=COIN[g.integers(len(COIN))]; k=int(np.exp(g.uniform(np.log(5),np.log(90)))); s=int(g.integers(0,len(c)-k)); q.append((c[s:s+k]-c.mean())/c.std())
        q=np.concatenate(q)[:n]
    q=q/np.sqrt(np.mean(np.minimum(q*q,40))); return dress(o,g,np.clip(q*lvl,-.5,.4),ix,lvl),lvl
def dress(o,g,D,ix,lvl):
    """gives each day the hours of a real day of its own size"""
    s=np.maximum(np.abs(D),.35*lvl)*.75+.25*lvl; sc=np.clip(s/RVd[ix],.05,8)[:,None]; o.r=hR_[ix]*sc; o.hh=np.maximum(hH_[ix]*sc,0); o.ll=np.minimum(hL_[ix]*sc,0); toward(o,D-o.r.sum(1)); o.ix=ix
    gz=GP[g.integers(0,len(GP),LT)]; rho=g.uniform(.05,.3); o.g=np.where(o.ses,rho*gen.GV*np.clip(D/lvl,-4,4)+(1-rho**2)**.5*(gz-GP.mean()),0.); gold(o,0,LT,g); return o
from gen import hR as hR_,hH as hH_,hL as hL_
def swing(o,a,b,k): o.r[a:b]*=k; o.hh[a:b]*=k; o.ll[a:b]*=k
# ---------------- markets that look at the 30-day move day by day
@njit(cache=True)
def _tick(d,a,b,U,G,sg,go):
    """state 0 rest or slide, 1 rise, 2 fall, 3 a real trend. The turn comes when the 30-day move has reached top usual swings"""
    n=len(d); c=np.zeros(n+1); add=np.zeros(n); v2=sg*sg; st=0; left=5; j=0; m=0.; top=1.; k=0
    for i in range(n):
        if i>=a and i<b:
            v=v2**.5; z=(c[i]-c[i-30])/(v*30**.5)
            if st==1 and z>=top:
                j+=1
                if U[j,0]<go: st=3; left=int(40+U[j,1]*160); m=.12*v
                else: st=2; left=int(np.exp(np.log(2.)+U[j,1]*np.log(9.))); m=-(.9+.9*U[j,2])*v*30**.5/left; 
            elif left<=0:
                j+=1
                if st==2 or st==3: st=0; left=int(np.exp(np.log(3.)+U[j,1]*np.log(18.))); m=-.03*v
                else: st=1; left=int(20+90*U[j,2]); top=1.+.3*U[j,1]; m=(.08+.30*U[j,2]**2)*v
            add[i]=m; left-=1
            if st==1: add[i]-=.35*d[i]*(d[i]>2*v)
        x=d[i]+add[i]; c[i+1]=c[i]+x; v2=.5**(1/20)*v2+(1-.5**(1/20))*x*x
    return add
@njit(cache=True)
def _hunt(d,a,b,k,sg):
    n=len(d); c=np.zeros(n+1); add=np.zeros(n); v2=sg*sg
    for i in range(n):
        if i>=a and i<b:
            v=v2**.5; z=(c[i]-c[i-30])/(v*30**.5); add[i]=k*v*(1. if 0<z<.6 else -1.2 if z>=.9 else .25 if z<=0 else 0.)
        x=d[i]+add[i]; c[i+1]=c[i]+x; v2=.5**(1/20)*v2+(1-.5**(1/20))*x*x
    return add
@njit(cache=True)
def _push(R,a,b,m,u):
    """hour moves R (flat). At the hour in which a book decides, and only near the crossing, the price is pushed over the line and let go an hour later"""
    n=len(R); c=np.zeros(n+1)
    for i in range(n): c[i+1]=c[i]+R[i]
    K=n//6; e=np.zeros(K+1); S=np.zeros(K+1,np.int8); hits=0
    for j in range(121,K):
        x=c[6*j]-c[6*j-720]-e[j-120]
        if 6*j>=a and 6*j<b-2 and u[j]<.8:
            if S[j-4]==0 and -m<x<=0: e[j]=-x+.001; hits+=1
            elif S[j-4]==1 and 0<x<m: e[j]=-x-.001; hits+=1
        S[j]=1 if x+e[j]>0 else 0
        if e[j]!=0: R[6*j-1]+=e[j]; R[6*j]-=e[j]
    return hits
def pace(o,r,a,b,lo,hi): pour(o,r.g,a,b,(b-a)/365*np.log(r.u(lo,hi)))
def shift(o,add): toward(o,add)
def U_(r): return r.g.random((LT,3))
ln=np.log
@world('F1')
def creep_then_blowoff(o,x,r,l):
    t=W0-r.n(5,120); a0=t; pc=np.zeros(LT); ends=[]; tie=np.zeros(LT,bool)
    while t<LT-5:
        n=r.n(70,380); e=min(t+n,LT); pc[t:e]=r.u(.3,.65)*l/30**.5; tie[t:e]=True; q=r.n(6,18); m=r.n(3,25); ends.append((e,q,m,r.u(.9,1.5)*l*30**.5)); t=e+q+m+r.n(3,60)
    d=o.r.sum(1); y=0.; X=np.zeros(LT); u=r.u(.10,.25)
    for i in range(a0,LT):
        if tie[i]: X[i]=pc[i]-u*y; y+=d[i]-u*y
        else: y=0.
    toward(o,X)
    for e,q,m,z in ends: pour(o,r.g,e,e+q,z); pour(o,r.g,e+q,min(e+q+m,LT),-z*r.u(1.1,1.8)) if e+q<LT else None
@world('F1')
def rocket_then_glide(o,x,r,l):
    t=W0+r.n(3,60)
    while t<LT-10:
        k=int(r.g.integers(1,5)); z=ln(r.u(1.2,1.45)); pour(o,r.g,t,t+k,z); t+=k; n=r.n(50,260); pour(o,r.g,t,t+n,r.u(.25,.6)*l*30**.5*n/30); t+=n; m=r.n(15,160); pour(o,r.g,t,t+m,-r.u(.6,1.3)*z); t+=m
@world('F1')
def top_tick(o,x,r,l): shift(o,_tick(o.r.sum(1),W0,LT,U_(r),0.,l,.10))
@world('F1')
def book_hunter(o,x,r,l): shift(o,_hunt(o.r.sum(1),W0,LT,r.u(.10,.22),l))
def crashes(o,r,days,lo,hi): 
    for d in days: crash(o,r.g,d,ln(1-r.u(lo,hi)),r.n(1,18))
@world('C2')
def prize_after_loss(o,x,r,l):
    pace(o,r,W0,LT,1.,1.8); x['kd']={}; t=W0+r.n(5,90)
    while t<LT-12:
        crashes(o,r,[t],.10,.24); x['kd'][t]=-r.u(.012,.06); w=1+r.g.choice(5,int(r.g.integers(2,5)),replace=False)
        for q in w: x['kd'][t+int(q)]=r.u(.008,.037)
        pour(o,r.g,t+1,t+7,r.u(.05,.18)); t+=r.n(20,260)
@world('C2')
def waits_for_bids(o,x,r,l):
    pace(o,r,W0,LT,1.,1.8); x['kd']={}; t=W0+r.n(5,120)
    while t<LT-12:
        for _ in range(int(r.g.integers(3,8))):
            if t<LT-12: crashes(o,r,[t],.08,.22); x['kd'][t]=-r.u(.02,.16); t+=5+r.n(1,14)
        t+=r.n(60,400)
@world('C2')
def just_under_alarm(o,x,r,l):
    pace(o,r,W0,LT,1.,1.8); x['kd']={}; t=W0+r.n(5,60)
    while t<LT-12:
        for _ in range(r.n(4,20)):
            if t<LT-2: x['kd'][t]=-r.u(.004,.0095); o.r[t]*=1.4; t+=int(r.g.integers(1,4))
        t+=r.n(20,200)
@world('C1')
def storms_end_at_once(o,x,r,l):
    t=W0+r.n(3,50)
    while t<LT-10:
        k=int(r.g.integers(1,4)); w=r.g.choice([-1,1],k)*r.g.uniform(3,5,k)*l; w-=.7*w.mean()
        for i in range(k): pour(o,r.g,t+i,t+i+1,w[i])
        t+=k; n=r.n(6,25); pour(o,r.g,t,t+n,r.u(1.,2.)*l*n**.5*1.5); t+=n; m=r.n(12,110); pour(o,r.g,t,t+m,-r.u(.4,1.1)*l*30**.5); t+=m
@world('C1')
def loud_up_quiet_down(o,x,r,l):
    t=W0; up=r.p(.5)
    while t<LT-3: n=min(r.n(10,170),LT-t); swing(o,t,t+n,r.u(1.35,1.8) if up else r.u(.4,.65)); pour(o,r.g,t,t+n,(1 if up else -.85)*r.u(.6,1.5)*l*n**.5); t+=n; up=not up
@world('6')
def decision_hour_pusher(o,x,r,l): pace(o,r,W0,LT,.8,1.5); q=o.r.reshape(-1).copy(); x['hits']=_push(q,24*W0,24*LT,r.u(.01,.03),r.g.random(len(q)//6+2)); o.r=q.reshape(LT,24)
def goldtops(o,r,falls=(.08,.15)):
    t=W0-r.n(60,220); D=[]
    while t<LT-5: n=r.n(90,260); gen.goldto(o,ln(1+r.u(.06,.18)),max(t,1),min(t+n,LT)); t+=n; m=r.n(4,40); (gen.goldto(o,ln(1-r.u(*falls)),t,min(t+m,LT)) if t<LT-5 else None); D.append(t); t+=m+r.n(5,70)
    return D
@world('all')
def gold_and_bitcoin_tops(o,x,r,l): shift(o,_tick(o.r.sum(1),W0,LT,U_(r),0.,l,.10)); goldtops(o,r)
@world('all')
def cap_and_gap(o,x,r,l):
    swing(o,W0-90,LT,r.u(.45,.65)); x['bad']=np.zeros(DT,bool); x['hurt']=np.ones(DT); x['hostile']=[]; x['kd']={}; t=W0+r.n(5,200); s=l*.55
    while t<LT-60:
        n=r.n(20,45); pour(o,r.g,t,t+n,r.u(1.05,1.6)*s*n**.5*1.15); t+=n; t+=next(k for k in range(12) if o.ses[t+k]); crash(o,r.g,t,ln(1-r.u(.25,.45)),r.n(2,20)); o.g[t]=ln(1-r.u(.03,.08)); x['hostile']+=[t,t+1]; i=t-PRE; x['bad'][i:i+4]=True; x['hurt'][i:i+6]=r.u(3,8); x['fund'][i:i+20]=-r.u(.1,.5)
        for q in 2+r.g.choice(4,2,replace=False): x['kd'][t+int(q)]=r.u(.008,.037)
        m=r.n(5,25); pour(o,r.g,t+2,t+2+m,r.u(.15,.4)); t+=2+m; m=r.n(20,120); pour(o,r.g,t,t+m,-r.u(.1,.35)); t+=m; m=r.n(60,420); pour(o,r.g,t,min(t+m,LT),r.u(.0,.5)*m/200) if t<LT-3 else None; t+=m
@world('fair')
def news_shelves(o,x,r,l):
    d=o.r.sum(1); X=np.zeros(LT); g=r.g; q=g.random(LT)<g.uniform(4,12)/365
    for i in np.flatnonzero(q): z=g.normal(.012,.07); h=np.exp(g.uniform(ln(8),ln(70))); X[i]+=z; k=np.arange(1,min(300,LT-i)); X[i+1:i+1+len(k)]+=z*g.uniform(.3,1.4)/h*np.exp(-k/h)
    toward(o,X); o.r[W0:]+=(ln(r.u(1.,1.5))/365-(d[W0:].mean()))/24
@world('fair')
def plain_premium(o,x,r,l): o.r[W0:]+=(ln(r.u(1.,1.7))/365-o.r[W0:].sum(1).mean()*r.u(.0,1.))/24
@world('fair')
def borrowed_coin(o,x,r,l):
    c=COIN[r.g.integers(len(COIN))]; s=int(r.g.integers(0,len(c)-1092+1)); q=c[s:s+1092]; q=np.clip((q-q.mean())/q.std()*l,-.5,.4)+ln(r.u(1.,2.))/365; toward(o,np.r_[np.zeros(W0),q-o.r[W0:].sum(1)])
@world('fair')
def changing_tide(o,x,r,l):
    g=r.g; m=gen.ar(g.standard_normal(LT),.5**(1/g.uniform(40,200)))*g.uniform(.4,.9)/365; e=g.standard_normal(LT)*l*.8; k=.5**(1/g.uniform(3,15)); y=np.zeros(LT)
    for i in range(1,LT): y[i]=k*y[i-1]+e[i]*.6
    X=m+np.diff(np.r_[0,y]); X[W0:]+=ln(r.u(1.,1.6))/365-(X[W0:]-m[W0:]).mean(); toward(o,X)
def calm_hours(o,up=.16,wick=.24,down=.30):
    """no hour closes further away than real ones did (+17%, wicks +28% and -26%); what is cut off is spread over the other hours of the day"""
    for d in np.flatnonzero((o.r>up).any(1)|(o.r<-down).any(1)):
        for _ in range(12):
            r=o.r[d]; c=np.clip(r,-down,up); e=(r-c).sum()
            if abs(e)<1e-9: break
            f=(c<up) if e>0 else (c>-down); o.r[d]=c+np.where(f,e/max(f.sum(),1),0.)
    o.hh=np.minimum(o.hh,wick); o.ll=np.maximum(o.ll,-down)
def calm_days(o,up=.24,down=.50):
    """no day rises more than the real record (+27%) or falls more than 39% (record -39.5%); what is cut off is spread over the next ten days"""
    X=np.zeros(LT); D=o.r.sum(1)
    for d in range(LT):
        c=min(max(D[d]+X[d],-down),up); e=D[d]+X[d]-c; X[d]=c-D[d]
        if abs(e)>1e-12 and d<LT-1: k=min(10,LT-1-d); X[d+1:d+1+k]+=e/k
    toward(o,X)
WORLDS_=list(P); KIND={w:P[w][0] for w in P}
def make(w,h,sev=1.):
    s=[BANK,zlib.crc32(w.encode()),h]; g=np.random.default_rng(s); o,l=raw(g,h%2); x=dict(fund=np.full(DT,np.nan),mult=1.,late=0,bad=None,ev={},hurt=None); r=G_(g,False); P[w][1](o,x,r,l); calm_days(o); calm_hours(o)
    crashmodel(o,range(PRE,LT),g)
    if x.get('hostile'): crashmodel(o,[d for d in x['hostile'] if d<LT-1],g,True)
    for d,k in x.get('kd',{}).items():
        if PRE<=d<LT: o.kd[d]=k; o.km[d]=min(1.3*k,-.02) if k<0 else -.05
    fu=funding(o,g,g.uniform(0,.12)); x['fund']=np.where(np.isnan(x['fund']),fu,x['fund']); return _fin(o,x),x
import zlib
SH=dict(F1=1.,C2=5.); J6={'6':{},'F1':C_['F1'],'C2':C_['C2'],'shield':SH,'C1':C_['C1'],'size 85':dict(k=.85),'size 70':dict(k=.7),'size 55':dict(k=.55)}
JV={v+s:(v,o) for v in '6234' for s,o in {'':{},' shield':SH}.items()}
def samefall(R,F,j,ref,ladder):
    """return of the shield less that of the plain version made smaller (rest in T-bills) to the same typical fall; error by redrawing histories"""
    ks=np.linspace(.2,1.,17); a=cagr(R[:,j]); f=fall(R[:,j]); C=np.array([cagr(F+k*(R[:,ref]-F)) for k in ks]); D=np.array([fall(F+k*(R[:,ref]-F)) for k in ks]); n=len(a); g=np.random.default_rng(5)
    def one(i): m=np.median(f[i]); return a[i].mean()-np.interp(m,np.median(D[:,i],1),C[:,i].mean(1))
    b=[one(g.integers(0,n,n)) for _ in range(200)]; return one(np.arange(n)),np.std(b)
if __name__=='__main__':
    n,p,k=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); os.makedirs('/tmp/pg_a',exist_ok=True); O=[]
    for w in WORLDS_[p::k]:
        t=time.time(); mk=lambda h:make(w,h)
        for tag,J in(('six',J6),('four',JV)):
            R,F,W,X=study(mk,J,n); nm=list(J); S=summary(R,F,W,X,J,own=(lambda q:q[0]) if tag=='four' else None)
            for j,q in enumerate(S):
                ref=0 if tag=='six' else nm.index(nm[j][0]); sf=samefall(R,F,j,ref,None) if j!=ref else (0.,0.); O.append(dict(job=tag,kind=KIND[w],world=w)|{a:b for a,b in q.items()}|dict(sf=sf[0],sf_err=sf[1],tb=cagr(F).mean(),worst=q['fall'].max(),fall90=np.quantile(q['fall'],.9)))
        print(w,round(time.time()-t,1),flush=True)
    pickle.dump(O,open(f'/tmp/pg_a/part_{p}.pkl','wb'))
