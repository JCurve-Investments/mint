"""HIDDEN evaluation bank. The refinement team must not read this folder before its corrections are frozen.
make(world,h[,mech]) -> (M,x) in the shape of lab.candidates. Four price mechanisms, none of them used by gen.py:
A hidden semi-Markov regimes, Student-t hours, link to gold depends on the regime
B rough-like volatility (five time scales), leverage effect, self-exciting (Hawkes) jumps that partly bounce
C volatility-matched stationary bootstrap of real days October 2015 to June 2025, random block lengths (mean 12 days)
D agents: trend followers, value buyers, leveraged holders who are forced to sell
Paper research. Real data only through gen/eng, cut at 30 June 2025. Own crash-order model: `ladder`."""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'/home/user/mint/research/engineer/lab')
import numpy as np,pandas as pd,gen,eng
from gen import PRE,DT,LT,S0,W0,CAL,hR,hH,hL,hG,hS,RD,finish,REAL
from numba import njit
from types import SimpleNamespace as NS
SEED=90417; H=24
FULL=pd.date_range(CAL[0]-pd.Timedelta(days=PRE),CAL[-1])
def _hol():
    y=FULL.year; m=FULL.month.values; d=FULL.day.values; w=FULL.weekday.values
    fixed=((m==1)&(d==1))|((m==7)&(d==4))|((m==12)&(d==25))|((m==6)&(d==19)); mon=(w==0)&(((m==1)&(d>14)&(d<22))|((m==2)&(d>14)&(d<22))|((m==5)&(d>24))|((m==9)&(d<8))); tg=(m==11)&(w==3)&(d>21)&(d<29)
    return fixed|mon|tg
SES=(FULL.weekday.values<5)&~_hol()
_sh=1+.22*np.cos(2*np.pi*(np.arange(24)-15.5)/24)+.08*np.cos(4*np.pi*(np.arange(24)-1)/24); HF=_sh/np.sqrt((_sh**2).sum())           # share of the day's swing per hour
WE=np.array([1.08,1.03,1.06,1.06,1.04,.80,.88])                                    # Monday first
def tv(rng,nu,n,cap=9.):
    z=np.clip(rng.standard_t(nu,n)*np.sqrt((nu-2)/nu),-cap,cap); return z
@njit(cache=True)
def _hl(r,s,u1,u2):
    n=len(r); hi=np.empty(n); lo=np.empty(n)
    for i in range(n): a=r[i]*r[i]; v=2*max(s[i],1e-5)**2; hi[i]=.5*(r[i]+np.sqrt(a-v*np.log(u1[i]))); lo[i]=.5*(r[i]-np.sqrt(a-v*np.log(u2[i])))
    return hi,lo
@njit(cache=True)
def _ou(e,phi):
    o=np.empty(len(e)); x=e[0]; s=(1-phi*phi)**.5
    for i in range(len(e)):
        if i: x=phi*x+s*e[i]
        o[i]=x
    return o
def goldmove(rng,zb,rho,drift=True,ir=None):
    """Own gold model: volatility on two time scales, slow up/flat/down phases, link to Bitcoin's day shock zb."""
    n=LT; lv=.26*_ou(rng.standard_normal(n),.985)+.14*_ou(rng.standard_normal(n),.80); s=.0098*np.exp(lv-.087); z=rho*np.clip(zb,-4,4)+np.sqrt(1-rho**2)*tv(rng,4.5,n,7)
    if not drift: return np.where(SES,np.log1p(np.clip(s*z,-.2,.2))+ir*365/SES.mean()/365,0.)
    mu=np.empty(n); i=0
    while i<n: k=int(rng.gamma(2.,110))+20; mu[i:i+k]=(.00095,.00005,-.00035)[int(np.searchsorted((.42,.80),rng.random()))]; i+=k
    return np.where(SES,mu+s*z,0.)
# ------------------------------------------------ A regimes
#            quiet  bull   bear   mania  panic
A_MU=np.array([.0002,.0030,-.0024,.0085,-.0150]); A_SD=np.array([.0165,.0265,.0290,.0440,.0600]); A_NU=(5.,4.,4.,4.,3.5); A_RHO=np.array([.05,.18,.12,.02,.50]); A_LEN=np.array([38.,48.,34.,13.,5.])
A_P=np.cumsum(np.array([[0,.55,.35,.03,.07],[.45,0,.25,.20,.10],[.50,.33,0,.02,.15],[.15,.45,.20,0,.20],[.30,.35,.33,.02,0]]),1)
def mechA(rng,edge=True,ir=None):
    n=LT; st=np.empty(n,int); i=0; k=int(rng.integers(3))
    while i<n: L=max(2,int(rng.gamma(2.,A_LEN[k]/2))); st[i:i+L]=k; i+=L; k=min(int(np.searchsorted(A_P[k],rng.random())),4)
    s=1.10*A_SD[st]*np.exp(.28*_ou(rng.standard_normal(n),.990)+.24*_ou(rng.standard_normal(n),.93)+.14*rng.standard_normal(n)-.07)*WE[np.arange(n)%7]; Z=tv(rng,4.8,(n,24)); q=st==4; Z[q]=tv(rng,3.2,(int(q.sum()),24))
    hv=np.exp(.38*_ou(rng.standard_normal(24*n),.82).reshape(n,24)-.145); sh=s[:,None]*HF*hv; zb=(sh*Z).sum(1)/np.sqrt((sh*sh).sum(1)); r=sh*Z
    return r+(A_MU[st]/24)[:,None] if edge else np.log1p(np.clip(r,-.6,.6)),sh,zb,A_RHO[st]
# ------------------------------------------------ B rough-like volatility and Hawkes jumps
B_PHI=np.exp(-np.log(2)/np.array([3.,20.,120.,700.,4000.])); B_W=np.array([.24,.21,.22,.27,.27]); B_LEV=np.array([.30,.35,.30,.15,0.])
@njit(cache=True)
def _B(z,E,U,J,base,phi,w,lev,lam0,br,beta,pn,size,back,edge):
    n=len(z); r=np.empty(n); sg=np.empty(n); y=E[:5].copy(); lam=lam0; u=0.; c=np.sqrt(1-phi**2); vv=(w**2).sum()
    for i in range(n):
        s=base[i]*np.exp(min((w*y).sum()-vv,2.2)); x=s*z[i]; j=0.
        if U[i,0]<lam:
            j=size*J[i]; j=-min(j,.22) if U[i,1]<pn else min(j,.22); lam+=br*beta
        lam=lam0+(lam-lam0)*(1-beta)
        if edge: d=-u*.12; u+=d; r[i]=x+j+d; u+=back*j
        else: r[i]=np.log1p(max(min(x+j,.6),-.6))
        sg[i]=np.sqrt(s*s+.25*j*j); zz=max(min(z[i],4.),-4.)
        for k in range(5): y[k]=phi[k]*y[k]+c[k]*(np.sqrt(1-lev[k]**2)*E[i*5+5+k]-lev[k]*zz+(.8*abs(j)/.03 if k<3 and j!=0. else 0.))
    return r,sg
def mechB(rng,edge=True,ir=None):
    n=LT; N=24*n; z=tv(rng,5.5,N); base=(.0300*WE[np.arange(n)%7][:,None]*HF).ravel(); r,s=_B(z,rng.standard_normal(5*N+5),rng.random((N,2)),rng.exponential(1.,N),base,B_PHI,B_W,B_LEV,9/8760,.50,.10,.58 if edge else .5,.030,.30,edge)
    r=r.reshape(n,24); s=s.reshape(n,24); zb=z.reshape(n,24)@HF; rho=np.full(n,.19)      # shocks before volatility answers, else gold gets a hidden gain
    if edge: r=r+((.0011+.0021*_ou(rng.standard_normal(n),.972))/24)[:,None]
    return r,s,zb,rho
# ------------------------------------------------ C bootstrap of real days
C0=RD.get_loc(pd.Timestamp('2015-10-05')); assert RD[C0].weekday()==0
_rd=hR.sum(1); _v=np.log(pd.Series(_rd**2).ewm(halflife=5).mean().values**.5+1e-4); _v2=np.log(pd.Series(_rd**2).ewm(halflife=35).mean().values**.5+1e-4); C_MEAN=_rd[C0:].mean(); NW=(len(_rd)-C0-1)//7
@njit(cache=True)
def _C(n,v,v2,c0,nw,stop,cand):
    ix=np.empty(n,np.int64); j=c0+7*(cand[0,0]%nw); last=len(v)-1
    for i in range(n):
        if i:
            if stop[i] or j+1>last:
                b=1e9; k=j
                for m in range(cand.shape[1]):
                    q=c0+7*(cand[i,m]%nw)+i%7; e=abs(v[q-1]-v[j])+1.5*abs(v2[q-1]-v2[j])
                    if e<b: b=e; k=q
                j=k
            else: j+=1
        ix[i]=j
    return ix
def mechC(rng,edge=True,ir=None):
    ix=_C(LT,_v,_v2,C0,NW,rng.random(LT)<1/12,rng.integers(0,1<<30,(LT,16))); return ix,hR[ix]-.45*C_MEAN/24
# ------------------------------------------------ D agents
@njit(cache=True)
def _D(z,e1,e2,base,ez):
    n=len(z); r=np.empty(n); sg=np.empty(n); x=0.; v=0.; f=0.; s=0.; pk=0.; en=0.; lev=.3; u=0.; a1=0.; a2=0.; act=0.; dr=.0010
    for i in range(n):
        if i%24==0: d=i//24; a1=.985*a1+.1726*e1[d]; dr=.985*dr+.015*.0011+.00021*e2[d]; v+=dr+.010*ez[d]
        a2=.97*a2+.243*e1[(i*7919)%len(e1)]
        tr=np.tanh((f-s)/.09); gap=v-x; val=.010*gap+.05*gap**3; val=max(min(val,.03),-.03)
        sd=base[i]*np.exp(.40*a1+.25*a2-.13)*(1+min(act*9.,1.3)); loss=en-x; sell=0.
        if loss>.09 and lev>.05: sell=lev*min(.10+.8*(loss-.09),.5); lev-=sell
        push=-.18*sell
        d=(.0047*tr+val)/24+sd*z[i]+push-.14*u; u+=.85*push-.14*u; x+=d; r[i]=d; sg[i]=np.sqrt(sd*sd+.1*push*push)
        f+=(x-f)/(24*6.); s+=(x-s)/(24*32.); act=.985*act+.015*abs(d)*24**.5*(1 if d>0 else 1.35)
        tgt=.35+.9*max(tr,0.); en+=(x-en)*(.012 if x>en else .006); lev+=(tgt-lev)*.0025
    return r,sg
def mechD(rng,edge=True,ir=None):
    n=LT; z=tv(rng,4.,24*n); base=(.0225*WE[np.arange(n)%7][:,None]*HF).ravel(); r,s=_D(z,rng.standard_normal(n),rng.standard_normal(n),base,rng.standard_normal(n)); r=r.reshape(n,24); s=s.reshape(n,24); return r,s,r.sum(1)/np.sqrt((s*s).sum(1)),np.full(n,.14)
MECH=dict(A=mechA,B=mechB,C=mechC,D=mechD)
@njit(cache=True)
def _bounce(r,hh,ll,U,k,thr,dec,pb):
    """Thin books: the part of an hour's fall beyond thr is overshot by k and comes back within hours (chance pb), else it stays."""
    u=0.
    for i in range(len(r)):
        d=-dec*u; u+=d; x=0.
        if r[i]<-thr:
            x=k*(r[i]+thr)
            if U[i]<pb: u+=x*1.25
        r[i]+=x+d; hh[i]=max(hh[i]+d,r[i],0.); ll[i]=min(ll[i]+1.8*x+d,r[i],0.)
BOUNCE=dict(A=(.75,.022,.30,.93),B=(.62,.022,.30,.93),D=(.85,.018,.27,.95))
def rates(rng):
    """T-bill yield: a start level and a policy path moving in quarter-point steps"""
    y=np.empty(LT); v=float(rng.choice([.001,.01,.02,.035,.05])); d=int(rng.choice([-1,0,1])); m=rng.random((LT//45+1,2))
    for k in range(len(m)):
        if m[k,0]<.12: d=int(m[k,1]*3)-1
        v=min(max(v+.0025*d*(1+(m[k,1]>.7)),.0003),.055); y[45*k:45*k+45]=v
    return np.maximum(y-.0025,0)/365
def raw(rng,m,edge=True,rho=None):
    ir=rates(rng)
    if m=='C': ix,r=mechC(rng); o=NS(r=r.copy(),hh=hH[ix].copy(),ll=hL[ix].copy(),g=hG[ix]*1.-.00005*hS[ix],ses=hS[ix].copy(),ir=ir); o.glow=REAL.glow[ix].copy()
    else:
        r,s,zb,rh=MECH[m](rng,edge); a,b=_hl(r.ravel(),s.ravel(),rng.random(LT*24)+1e-300,rng.random(LT*24)+1e-300); o=NS(r=r,hh=a.reshape(LT,24),ll=b.reshape(LT,24),ses=SES.copy(),ir=ir)
        if not edge: o.r=o.r+(ir/24)[:,None]
        else: q=o.r.ravel().copy(); _bounce(q,a,b,rng.random(LT*24),*BOUNCE[m]); o.r=q.reshape(LT,24)
        o.g=goldmove(rng,zb,rh,edge,ir); o.glow=None
    o.gx=rng.exponential(.45,LT); q=rng.standard_normal(LT+1); o.res=ir+.007/365+.00073*(q[1:]-.28*q[:-1]); o.mech=m; return o
# ------------------------------------------------ crash orders: a ladder of resting bids on the simulated hours
RUNG=np.array([.045,.075,.11,.16,.23]); RW=np.array([.14,.16,.20,.25,.25])
@njit(cache=True)
def ladder(r,hh,ll,rung,rw,fee,hold,cool):
    """Bids 4.5, 7.5, 11, 16 and 23% under the highest hour price of the last four hours, with 14 to 25% of the crash dollars each. A filled bid sells at a limit halfway back to that top, or at market after `hold` hours. Marked daily.
    km: the lowest mark of the day, half as large again, at least -3% on a day with a fill (exchange margin and bad fills)."""
    n=len(r); D=n//24; kd=np.zeros(D); km=np.zeros(D); m=len(rung); on=np.zeros(m); F=np.zeros(m); X=np.zeros(m); age=np.zeros(m); wait=np.zeros(m); c=0.; o=np.zeros(4); any_=0; pnl=0.; old=0.; low=0.; hit=False
    for i in range(n):
        o[i%4]=c; top=max(o[0],o[1],o[2],o[3]); L=c+ll[i]; e=c+r[i]; Hh=c+hh[i]
        if any_ or 1-np.exp(L-top)>rung[0]:
            mk=0.
            for k in range(m):
                if wait[k]>0: wait[k]-=1
                if on[k]:
                    age[k]+=1; mk+=rw[k]*(np.exp(L-F[k])-1)
                    if Hh>=X[k]: pnl+=rw[k]*(np.exp(max(X[k],c)-F[k])-1-fee); on[k]=0; wait[k]=cool
                    elif age[k]>=hold: pnl+=rw[k]*(np.exp(e-F[k])-1-fee-.001); on[k]=0; wait[k]=cool
                elif wait[k]<=0:
                    b=top+np.log(1-rung[k])
                    if L<b: on[k]=1; F[k]=min(b,c); X[k]=.5*(F[k]+top); age[k]=0; hit=True; mk+=rw[k]*(np.exp(L-F[k])-1)
            low=min(low,mk+pnl-old); any_=int(on.sum()+(wait>0).sum())
        c=e
        if i%24==23:
            d=i//24; val=pnl
            for k in range(m):
                if on[k]: val+=rw[k]*(np.exp(c-F[k])-1)
            kd[d]=val-old; km[d]=min(kd[d],1.5*low-(.03 if hit or on.sum()>0 else 0.)); old=val; low=0.; hit=False
    return np.maximum(kd,-.95),np.maximum(km,-.97)
def funding(o,rng,base=.03):
    """yearly rate per day: rises with the last week and month, falls on a day of panic; slow noise"""
    d=np.clip(o.r.sum(1),-.6,.6); c=np.r_[np.zeros(31),np.cumsum(d)]; m7=c[31:]-c[24:-7]; m30=c[31:]-c[1:-30]; f=base+.45*m7+.30*m30+1.0*np.minimum(d+.05,0)+.045*_ou(rng.standard_normal(LT),.93); return np.clip(f,-1.2,1.5)[PRE:]
# ------------------------------------------------ tools for the shapes (days count from the first counted day, 0 to 1092)
N=LT-W0
def force(o,a,b,x):
    a,b=W0+int(a),W0+int(b)
    if b>LT: x=x*(LT-a)/(b-a); b=LT
    if b>a: o.r[a:b]+=(x-o.r[a:b].sum())/(24*(b-a))
def lv(x): return float(np.log1p(x))
def drift(o,a,b,x): o.r[W0+int(a):W0+int(b)]+=x/24
def vol(o,a,b,k):
    a,b=W0+int(a),W0+int(b); k=np.broadcast_to(np.asarray(k,float),(min(b,LT)-a,))[:,None]; m=o.r[a:b].mean(); o.r[a:b]=m+(o.r[a:b]-m)*k; o.hh[a:b]*=k; o.ll[a:b]*=k
def lump(o,rng,h,hours,x,al=.6):
    """a log move x over some hours from counted hour h, in lumps; added on top"""
    h=int(h); R=o.r.reshape(-1); i=24*W0+h+np.arange(int(hours)); i=i[i<24*LT]
    if len(i): w=rng.dirichlet(np.full(len(i),al)); R[i]+=x*w
def walk(o,rng,legs):
    """legs: (days low, days high, move low, move high) one after another, repeated until the end"""
    a=0; k=0
    while a<N: l=legs[k%len(legs)]; n=int(rng.integers(l[0],l[1]+1)); force(o,a,a+n,lv(rng.uniform(l[2],l[3]))); a+=n; k+=1
def gold(o,a,b,x):
    a,b=W0+int(a),min(W0+int(b),LT); s=o.ses[a:b]; o.g[a:b]+=np.where(s,(x-o.g[a:b].sum())/max(s.sum(),1),0.)
def glink(o,k):
    b=o.r[W0:].sum(1); b=b-b.mean(); s=o.ses[W0:]; g=o.g[W0:]; q=g[s].std()/max(np.quantile(np.abs(b),.68),1e-6); o.g[W0:]=np.where(s,np.sqrt(1-k*k)*g+k*q*np.clip(b,-.2,.2),0.)
def bk(o):
    """the strategy's own Bitcoin book on the path as it stands: share per counted day (first look of the day), and its value"""
    p=np.exp(np.r_[0,np.cumsum(o.r[PRE:].ravel())]); w=eng.btc_books(NS(p=p),True,True)[0]; q=p[::6]; e=np.cumsum(np.r_[0,w*(q[1:]/q[:-1]-1)]); return w.reshape(-1,4)[S0:,0],e[4*S0::4]
# ------------------------------------------------ the worlds
def explosive(o,r,x):
    k=int(r.integers(3,6)); cut=np.sort(r.choice(np.arange(120,N-60),k,False)); a=0; tot=np.log(r.uniform(4,12)); share=np.arange(1,k+2)**.8; share/=share.sum(); fall=np.log(1-r.uniform(.15,.32,k))
    for j in range(k):
        n=min(int(r.integers(10,30)),50); force(o,a,cut[j],(tot-fall.sum())*share[j]); a=min(cut[j]+n,cut[j+1] if j+1<k else N); force(o,cut[j],a,fall[j])
    force(o,a,N,(tot-fall.sum())*share[-1])
def slowrise(o,r,x): vol(o,0,N,r.uniform(.6,.85)); e=np.sort(r.integers(150,N-100,3)); L=np.log(r.uniform(1.5,2.3)); q=np.r_[0,e,N]; [force(o,q[i],q[i+1],L*(q[i+1]-q[i])/N+r.normal(0,.07)) for i in range(4)]
def parabola(o,r,x):
    a=int(r.integers(90,300)); n=int(r.integers(120,250)); L=np.log(r.uniform(3.5,8)); force(o,0,a,r.normal(0,.12)); w=np.array([.12,.18,.28,.42])
    for j in range(4): force(o,a+j*n/4,a+(j+1)*n/4,L*w[j])
    b=a+n; m=int(r.integers(120,380)); D=np.log(1-r.uniform(.68,.85)); force(o,b,b+m//5,D*.45); force(o,b+m//5,b+m//5+m//6,.22); force(o,b+m//5+m//6,b+m,D*.55-.22); force(o,b+m,max(N,b+m+1),r.normal(0,.2))
def corrected_rise(o,r,x): walk(o,r,[(55,115,.25,.55),(5,22,-.30,-.14)])
def gradual(o,r,x): walk(o,r,[(60,130,-.33,-.16),(10,35,.08,.25)])
def crash(o,r,x): d=int(r.integers(100,850)); n=int(r.integers(2,9)); L=np.log(1-r.uniform(.45,.62)); vol(o,d,d+n,1.3); force(o,d,d+n,.0); lump(o,r,24*d,24*n,L,.35); force(o,d+n,d+n+int(r.integers(60,200)),r.uniform(-.15,.35))
def flash(o,r,x):
    for d in np.sort(r.choice(np.arange(20,N-20),int(r.integers(3,6)),False)):
        h=24*d+int(r.integers(0,20)); k=int(r.integers(1,4)); L=np.log(1-r.uniform(.18,.36)); lump(o,r,h,k,L,2.); lump(o,r,h+k,r.integers(4,32),-L*r.uniform(.5,1.),.8)
def cascade(o,r,x):
    a=0
    for j in range(int(r.integers(2,5))):
        d=a+int(r.integers(60,240)); 
        if d>N-40: break
        force(o,max(d-32,0),d,lv(r.uniform(.15,.38))); h=24*d; T=np.log(1-r.uniform(.28,.48)); k=int(r.integers(3,6)); w=r.dirichlet(np.full(k,3.))
        for y in w: lump(o,r,h,r.integers(2,6),T*y,1.); h+=int(r.integers(8,22))
        lump(o,r,h,r.integers(48,240),-T*r.choice([0.,.3,.5]),1.); a=d+12
def norecovery(o,r,x): n=int(r.integers(110,260)); walk0=np.log(1-r.uniform(.66,.82)); force(o,0,n//2,walk0*.55); force(o,n//2,n,walk0*.45); vol(o,n,N,np.linspace(1,.6,N-n)); k=n; 
def _nr(o,r,x):
    norecovery(o,r,x); a=int(r.integers(150,260))
    while a<N: m=int(r.integers(90,170)); force(o,a,a+m,r.normal(-.04,.09)); a+=m
def quiet(o,r,x):
    vol(o,0,N,r.uniform(.33,.55)); a=0; lvl=0.
    while a<N: m=int(r.integers(35,80)); t=r.uniform(-.09,.09)-(.05*max(a-500,0)/365); force(o,a,a+m,t-lvl); lvl=t; a+=m
def wild(o,r,x):
    vol(o,0,N,r.uniform(1.35,1.75)); a=0; lvl=0.
    while a<N: m=int(r.integers(45,120)); t=r.uniform(-.32,.32); force(o,a,a+m,t-lvl); lvl=t; a+=m
def breakouts(o,r,x):
    vol(o,0,N,.75); a=0
    while a<N:
        m=int(r.integers(30,65)); force(o,a,a+m,r.normal(0,.03)); a+=m; up=r.random()<.72; L=r.uniform(.13,.24)*(1 if up else -1); u=int(r.integers(4,12)); w=int(r.integers(2,10)); b=int(r.integers(3,14))
        if a+u+w+b>=N: break
        force(o,a,a+u,L); force(o,a+u,a+u+w,.01); force(o,a+u+w,a+u+w+b,-L-.01+r.normal(0,.03)); a+=u+w+b
def costly(o,r,x):
    a=0
    while a<N: m=int(r.integers(25,60)); force(o,a,a+m,r.normal(.01,.13)); a+=m
    x['mult']=float(r.uniform(2,3)); b=r.random(DT)<.08; b[:S0]=False; x['bad']=b; x['hurt']=np.where(b,r.uniform(2,6,DT),1.)
def rebound(o,r,x):
    a=int(r.integers(40,140))
    while a<N-150:
        D=np.log(1-r.uniform(.32,.55)); n=int(r.integers(12,40)); force(o,a,a+n,D); a+=n
        if r.random()<.5: u=int(r.integers(15,45)); force(o,a,a+u,-.55*D); d=int(r.integers(12,35)); force(o,a+u,a+u+d,.55*D+r.normal(0,.03)); a+=u+d
        u=int(r.integers(20,60)); force(o,a,a+u,-D*r.uniform(.9,1.2)); a+=u; m=int(r.integers(120,320)); force(o,a,a+m,r.normal(.05,.15)); a+=m
def slowrecovery(o,r,x):
    n=int(r.integers(50,150)); D=np.log(1-r.uniform(.45,.65)); force(o,0,n,D); q=np.r_[n,np.sort(r.integers(n+100,N-60,4)),N]; [force(o,q[i],q[i+1],(-D+.08)*(q[i+1]-q[i])/(N-n)+r.normal(0,.10)*(i<4)) for i in range(5)]
def partial(o,r,x): a=int(r.integers(0,120)); n=int(r.integers(60,200)); D=np.log(1-r.uniform(.5,.7)); force(o,a,a+n,D); u=int(r.integers(120,300)); force(o,a+n,a+n+u,-D*r.uniform(.3,.55)); a+=n+u; [force(o,b,b+110,r.normal(0,.12)) for b in range(a,N,110)]
def renewed(o,r,x):
    a=int(r.integers(20,120))
    while a<N-60: n=int(r.integers(5,30)); force(o,a,a+n,np.log(1-r.uniform(.33,.5))); a+=n; u=int(r.integers(35,120)); force(o,a,a+u,lv(r.uniform(.35,.8))); a+=u; n=int(r.integers(3,20)); force(o,a,a+n,np.log(1-r.uniform(.4,.58))); a+=n; u=int(r.integers(120,320)); force(o,a,a+u,r.uniform(.3,1.1)); a+=u
def regimes(o,r,x):
    a=0; k=-1
    while a<N:
        m=int(r.integers(50,240)); j=int(r.integers(5)); j=(j+1)%5 if j==k else j; k=j; y=m/365
        L,v=((r.uniform(.5,1.6)*y,1.),(-r.uniform(.5,1.4)*y,1.1),(r.normal(0,.08),.6),(r.normal(0,.2),1.5),(r.normal(.1,.3)*y,1.))[k]; vol(o,a,min(a+m,N),v); force(o,a,a+m,L); a+=m
    a=0
    while a<N: m=int(r.integers(80,300)); gold(o,a,a+m,r.normal(.06,.17)*m/365); a+=m
def together(o,r,x):
    glink(o,r.uniform(.45,.7)); a=int(r.integers(60,250))
    while a<N-20:
        while not o.ses[W0+a]: a+=1
        L=np.log(1-r.uniform(.14,.33)); lump(o,r,24*a+int(r.integers(2,8)),r.integers(4,15),L,.8); o.g[W0+a]=o.g[W0+a]*.3+L*r.uniform(.12,.25); force(o,a+1,a+61,r.uniform(-.3,.15)); gold(o,a+1,a+61,r.uniform(-.09,.03)); a+=int(r.integers(180,420))
def opposite(o,r,x):
    glink(o,-r.uniform(.3,.55)); a=0; up=r.random()<.5
    while a<N: m=int(r.integers(120,330)); y=m/365; force(o,a,a+m,(r.uniform(.3,1.1) if up else -r.uniform(.35,1.1))*y); gold(o,a,a+m,(-r.uniform(.05,.2) if up else r.uniform(.1,.38))*y); a+=m; up=not up
def fading(o,r,x): vol(o,0,N,np.exp(np.linspace(np.log(r.uniform(1.3,1.6)),np.log(r.uniform(.28,.45)),N)))
def sober(o,r,x):
    d=o.r[W0:].sum(1); o.r[W0:]+=(-d.mean()+r.normal(np.log(1.10)/365,.35/N))/24
def predator(o,r,x):
    """Others see the book: each time it goes from out to in, the price tops out 2 to 6 days later and gives back the last weeks; when it has left, the price climbs again."""
    a=1
    for _ in range(9):
        w=bk(o)[0]; j=np.flatnonzero((w[a:]>.12)&(w[a-1:-1]<=.12))
        if not len(j): break
        d=a+int(j[0])+int(r.integers(2,7)); n=int(r.integers(6,18))
        if d+n>=N-3: break
        L=r.uniform(.14,.27); force(o,d,d+n,-L); u=int(r.integers(12,30)); force(o,d+n,d+n+u,L*r.uniform(.6,1.)); a=d+n+1
def calmgap(o,r,x):
    """Calm climbs that let volatility sizing buy the most, then a gap down from the calmest, fullest day."""
    a=0
    while a<N-60:
        m=int(r.integers(130,300)); vol(o,a,min(a+m,N),.45); force(o,a,a+m,r.uniform(.20,.50)); a+=m
        if a>=N-30: break
        L=np.log(1-r.uniform(.18,.36)); vol(o,a,min(a+20,N),1.4); lump(o,r,24*a+int(r.integers(0,24)),r.integers(3,30),L,.5); force(o,a+2,a+30,r.uniform(-.1,.2)); a+=30
def orbit200(o,r,x):
    """The price circles its own 200-day average: under it only just long enough to halve the book, then a jump above, then back."""
    a=0; below=True
    c=np.r_[0,np.cumsum(o.r.sum(1))]
    while a<N:
        i=W0+a; lp=c[i]; ma=np.log(np.exp(c[i-199:i+1]-lp).mean())+lp
        m=int(r.integers(10,28)) if below else int(r.integers(6,16)); t=ma+(-r.uniform(.05,.13) if below else r.uniform(.07,.20)); force(o,a,a+m,t-lp); b=min(i+m,LT); c[i+1:b+1]=c[i]+np.cumsum(o.r[i:b].sum(1)); a+=m; below=not below
def braketrap(o,r,x):
    """Book loses 15%: it is halved, and the big climb starts; once the book is whole again, the next fall starts."""
    a=int(r.integers(20,80)); L=r.uniform(.25,.4); force(o,a,a+35,.3); force(o,a+35,a+50,-L); a+=45; pk=None; hunt=True
    for _ in range(8):
        w,e=bk(o); e=1+e[:N+1]; dd=1-e/np.maximum.accumulate(e); j=np.flatnonzero(dd[a:]>.15 if hunt else dd[a:]<.03)
        if not len(j) or a+j[0]>N-40:
            if hunt and a<N-60: force(o,a,a+30,.22); force(o,a+30,a+45,-r.uniform(.25,.35)); a+=45; continue
            break
        d=a+int(j[0])+1
        if hunt: u=int(r.integers(35,70)); force(o,d,d+u,lv(r.uniform(.45,.9))); a=d+15
        else: u=int(r.integers(8,22)); force(o,d,d+u,-r.uniform(.25,.42)); a=d+u//2
        hunt=not hunt
def knives(o,r,x):
    """Stairs down: each fall is deep enough to fill crash orders and is followed by a dead pause and a further fall, no rebound; then a slow climb."""
    a=int(r.integers(15,70))
    while a<N-60:
        h=24*a+int(r.integers(0,24)); tot=0.; h0=h
        for _ in range(int(r.integers(3,7))): L=np.log(1-r.uniform(.07,.15)); lump(o,r,h,r.integers(1,4),L,2.); tot+=L; h+=int(r.integers(9,20))
        m=int(r.integers(90,200)); a=h//24+1; force(o,a,a+m,-tot*r.uniform(.7,1.05)); a+=m
def shortpain(o,r,x):
    """The insurance short pays: a climb with funding far below zero for a year, and one squeeze within hours, partly given back."""
    a=int(r.integers(30,300)); n=int(r.integers(250,420)); force(o,a,a+n,r.uniform(.2,.7)); d=a+int(r.integers(30,n-10)); h=24*d+int(r.integers(0,24)); L=np.log(r.uniform(1.45,1.95)); lump(o,r,h,r.integers(1,5),L,2.); lump(o,r,h+6,r.integers(20,90),-L*r.uniform(.3,.9),1.)
    f=np.zeros(DT); f[S0+a:S0+a+n]=-r.uniform(.12,.35); x['addfund']=f
def nothing(o,r,x): pass
W=[('explosive','rising','ABD',explosive,'four- to twelvefold in three years, quicker towards the end, with corrections'),
('slow_rise','rising','ABCD',slowrise,'up 50 to 130% in small calm steps'),
('parabola_bust','rising','ACD',parabola,'range, then a 3.5- to 8-fold climb, then a loss of 68 to 85%'),
('corrected_rise','rising','ABCD',corrected_rise,'climbs of two to four months cut by quick falls of 14 to 30%'),
('gradual_fall','falling','ABCD',gradual,'long slides with short bear rallies'),
('crash','falling','ABC',crash,'ordinary market with one fall of 45 to 62% within days'),
('flash_crashes','falling','ABCD',flash,'three to five falls of 18 to 36% within hours, half to all of it recovered in a day'),
('cascades','falling','BD',cascade,'run-up, then forced selling in waves for one to four days'),
('no_recovery','falling','ABC',_nr,'loses two thirds to four fifths in the first months and never comes back'),
('quiet_stagnation','sideways','ABCD',quiet,'narrow range at a third to half of the usual swing, then slow decay'),
('wild_range','sideways','ABCD',wild,'range at 1.35 to 1.75 times the usual swing'),
('false_breakouts','sideways','ABCD',breakouts,'breakouts of 13 to 24% that are taken back within weeks'),
('costly_range','sideways','ACD',costly,'choppy, trading costs doubled or tripled, some late and very dear days'),
('v_w_rebounds','recovery','ABCD',rebound,'falls of a third to a half, back within weeks, half of them after a second low'),
('slow_recovery','recovery','ABD',slowrecovery,'halved early, then years to come back'),
('partial_recovery','recovery','ABCD',partial,'a deep fall, a third to a half regained, then flat'),
('renewed_crash','recovery','ABC',renewed,'fall, strong rebound, deeper fall'),
('regime_changes','regimes','ABCD',regimes,'rise, fall, calm, wild and ordinary spells in random order; gold changes too'),
('btc_gold_together','pair','ABD',together,'linked .45 to .70, falling together on the worst days'),
('btc_gold_opposite','pair','ABD',opposite,'linked negatively, long trends in opposite directions'),
('no_edge','no edge','AB',nothing,'fair game: expected gain of both markets equals T-bills'),
('fading_volatility','volatility','ABCD',fading,'swing falls smoothly to about a quarter of its start'),
('neutral','neutral','ABCD',nothing,'the four mechanisms as they come'),
('sober','neutral','ABCD',sober,'as neutral, Bitcoin about 10% a year on average'),
('predator','adversarial','ABCD',predator,'the market reacts to the entries of the 30-day book'),
('calm_then_gap','adversarial','ABCD',calmgap,'calm climbs that fill the book, then a gap'),
('orbit_200','adversarial','ABCD',orbit200,'price circles the 200-day average'),
('brake_trap','adversarial','ABCD',braketrap,'climbs start when the brake has halved the book, falls when it is whole'),
('falling_knives','adversarial','ABCD',knives,'stairs of falls without rebound that hurt dip buyers'),
('short_pain','adversarial','ABCD',shortpain,'a year of very negative funding and a squeeze')]
WORLDS=[w[0] for w in W]; INFO={w[0]:dict(family=w[1],mechanisms=w[2],text=w[4]) for w in W}; _F={w[0]:(i,w[2],w[3]) for i,w in enumerate(W)}
def history(world,h,mech=None):
    """raw history (as gen's) and extra settings, before the calendar"""
    i,ms,f=_F[world]; m=mech or ms[h%len(ms)]; s=[SEED,i,h,'ABCD'.index(m)]; rng=np.random.default_rng(s); r2=np.random.default_rng(s+[7]); o=raw(rng,m,world!='no_edge')
    x=dict(fund=None,mult=1.,late=0,bad=None,ev={},hurt=None); f(o,r2,x)
    o.kd,o.km=ladder(o.r.ravel(),np.maximum(o.hh,np.maximum(o.r,0)).ravel(),np.minimum(o.ll,np.minimum(o.r,0)).ravel(),RUNG,RW,.0015,12,24)
    if o.mech=='C': o.kd=np.where(o.kd>0,.65*o.kd,o.kd)                                 # 2015-19 books were thinner than an account meets now
    lo=np.minimum(o.g,0)-gen.GV*o.gx*.6; o.glow=np.where(o.ses,np.maximum(np.expm1(lo),-.15),0.)
    x['fund']=funding(o,r2)+x.pop('addfund',0.); return o,x
def make(world,h,mech=None): o,x=history(world,h,mech); return finish(o,x),x
