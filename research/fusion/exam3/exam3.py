"""HIDDEN BANK 3, study FUSION-1. Not to be opened by the coordinator before the candidates are frozen. Paper research.
from exam3 import WORLDS,make; M,x=make(world,h); then preserve/rules2.py's one3(M,x,version,switches,cache).
Mechanism MECH[h % 3]: use a multiple of 3 histories a world. make(world,h,mech) picks one.
R rough swing (power-law memory of all past noise), trend from the price's own past      L two-sided flow of split orders against a depth that is eaten and refills
B stationary bootstrap of real days inside a semi-Markov regime of random-length spells.  Real days only through gen, cut at 30 June 2025."""
import sys; sys.dont_write_bytecode=True
for _p in('/home/user/mint/research/academy',):
    if _p not in sys.path: sys.path.insert(0,_p)
import zlib,numpy as np,pandas as pd,base,gen
from gen import PRE,DT,LT,S0,W0,CAL,RD,REAL,hR,hH,hL,DROP,a0,finish
from numba import njit
assert RD[-1]<pd.Timestamp('2025-07-01')
SEED=1420637719; N=LT-W0; MECH='RLB'; ln=np.log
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
# ================================================= R rough swing
_BURN=24*260; _HH=24*LT+_BURN; _NF=2**17; _u=np.arange(_HH); _K=(_u+1.)**-.40*np.exp(-_u/(24*420.)); _K/=np.sqrt((_K**2).sum()); _FK=np.fft.rfft(_K,_NF)
@njit(cache=True)
def _own(e,s,hl,w,b,c,pull,over):
    """trend made by the price's own past moves; far from its own long average the price is pulled back"""
    n=len(e); m=np.zeros(len(hl)); L=.5**(1/hl); o=np.empty(n); far=0.
    for i in range(n):
        a=0.
        for j in range(len(hl)): a+=w[j]*m[j]
        z=b+c*s[i]*np.tanh(a)-(pull*(abs(far)-over)*np.sign(far) if abs(far)>over else 0.); o[i]=z; x=e[i]+z; y=x/max(s[i],.012)
        for j in range(len(hl)): m[j]=L[j]*m[j]+(1-L[j]**2)**.5*y
        far=.994*far+x-b
    return o
def mR(g,n):
    H_=24*n+_BURN; z=g.standard_normal(H_); x=np.fft.irfft(np.fft.rfft(z,_NF)*_FK,_NF)[_BURN-1:H_-1]; z=z[_BURN:]; eta=g.uniform(.60,.80)
    s=np.exp(eta*x-.5*eta*eta).reshape(n,24)*HF*(WE[np.arange(n)%7]*.0325*np.exp(g.normal(0,.10)))[:,None]; e=stu(g,4.2,24*n,9.); e=(e-.10*z).reshape(n,24)*s; D=e.sum(1); sd=np.sqrt((s**2).sum(1))
    mu=_own(D,ew(sd,10),np.array([9.,30.,110.]),np.array([.35,.45,.30]),.0002,.175,.010,.9); return e+(mu/24)[:,None]-.04*np.r_[0,D[:-1]][:,None]/24,s
# ================================================= L orders against depth
@njit(cache=True)
def _flow(n,K,u,e,v,hf,we,lam,theta,s0,al,nw):
    """K sources a side work off large orders; dealers foresee part of the flow; depth is eaten by moves and refills at three speeds"""
    r=np.empty(n); sg=np.empty(n); m=2*K; on=np.zeros(m); left=np.zeros(m); k=0; U=len(u); d=np.zeros(3); ph=np.array([.5**(1/9.),.5**(1/110.),.5**(1/1100.)]); cc=np.array([.05,.014,.0030]); p1=p2=0.; mood=0.
    for j in range(m):
        left[j]=1+u[k%U]*200; on[j]=1. if u[(k+1)%U]<.35 else 0.; k+=2
    f=0.
    for i in range(n):
        f=0.
        for j in range(m):
            left[j]-=1
            if left[j]<=0:
                a=u[k%U]; b=u[(k+1)%U]; k+=2
                if on[j]>0: on[j]=0.; left[j]=14*(1-a)**(-1/1.7)
                else: on[j]=.55+1.1*b*b; left[j]=min(6*(1-a)**(-1/al),24*160.)
            f+=on[j] if j<K else -on[j]
        q=np.exp(d[0]+d[1]+d[2]); h=hf[i%24]*we[(i//24)%7]; sc=s0*q*h; pred=theta*(.72*p1+.28*p2); x=sc*(lam*(f-pred)+e[i]); r[i]=x; sg[i]=sc*(1.+lam*lam)**.5
        p1+=(f-p1)/16.; p2+=(f-p2)/170.
        a=min(abs(x)/sc,9.); d[0]+=.22 if a>4. else 0.
        for j in range(3): d[j]=ph[j]*d[j]+cc[j]*(a-.76)+nw[j]*v[i,j]
        t=d[0]+d[1]+d[2]
        if t>1.7: d*=1.7/t
        if d[2]<-.7: d[2]=-.7
    return r,sg
def mL(g,n):
    H=24*n; r,s=_flow(H,12,g.random(60000),stu(g,4.5,H,9.),g.standard_normal((H,3)),HF*24**.5,WE,.16,.72,.00485*np.exp(g.normal(0,.08)),g.uniform(1.25,1.45),np.array([.065,.036,.0125])); b=.0007+.0010*g.standard_normal(); r=r.reshape(n,24); return r+b/24-.05*np.r_[0,r.sum(1)[:-1]][:,None]/24,s.reshape(n,24)
# ================================================= B real days in random spells
_d=hR.sum(1); _a=RD.get_loc(pd.Timestamp('2015-11-20')); _i=np.arange(_a,len(_d)-16); _c=np.r_[0,np.cumsum(_d)]; _sw=np.sqrt(pd.Series(np.minimum(np.abs(_d),.2)**2).rolling(61,center=True,min_periods=20).mean().values)
_tr=(_c[_i+16]-_c[_i-15])/(_sw[_i]*31**.5); _ST=np.searchsorted(np.quantile(_tr,[.33,.67]),_tr)*2+(_sw[_i]>np.median(_sw[_i])); _DW=RD[_i].weekday.values; _MU=np.array([_d[_i][_ST==k].mean() for k in range(6)]); _ALL=_d[_i].mean()
_ru=np.flatnonzero(np.r_[True,_ST[1:]!=_ST[:-1]]); _TM=np.zeros((6,6)); np.add.at(_TM,(_ST[_ru][:-1],_ST[_ru][1:]),1.); _TM=_TM/_TM.sum(1)[:,None]*.75+.25/6; np.fill_diagonal(_TM,0.); _TM/=_TM.sum(1)[:,None]; _CM=np.cumsum(_TM,1)
_PO=[[np.flatnonzero((_ST==k)&(_DW==w)) for w in range(7)] for k in range(6)]; _RL=np.array([np.argmax(np.r_[_ST[j:j+80]!=_ST[j],True]) for j in range(len(_i))])
def mB(g,n):
    ix=np.empty(n,int); st=np.empty(n,int); t=0; k=int(g.integers(6)); W=int(CAL[0].weekday()); BL=np.exp(g.uniform(ln(4),ln(14)))
    while t<n:
        e=min(t+max(int(np.exp(g.normal(ln(30),.95))),3),n)
        while t<e: P_=_PO[k][t%7]; j=int(P_[int(g.random()*len(P_))]); m=min(int(g.geometric(1/BL)),max(int(_RL[j]),1),e-t); ix[t:t+m]=j+np.arange(m); st[t:t+m]=k; t+=m
        k=min(int(np.searchsorted(_CM[k],g.random())),5)
    d=_i[ix]; sc=np.exp(g.normal(0,.05)+.24*slow(g,n,(12,1.),(200,1.)))[:,None]; r=hR[d]*sc-(.22*(_MU[st]-_ALL)+.0003)[:,None]/24; return r,(hH[d]*sc,hL[d]*sc)
GEN=dict(R=mR,L=mL,B=mB)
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
        r,q=GEN[m](g,LT); s.m=m; k=(.0365/max(np.sqrt(np.mean(np.minimum(np.abs(r[W0-200:].sum(1)),.2)**2)),.005))**.5; r=r*k; s.r=r; s.free=np.zeros(LT,bool); q=(q[0]*k,q[1]*k) if m=='B' else q*k; s.cu,s.cd=caps(g,LT); limits(s.r,s.free,HUP,HDN,s.cu,s.cd)
        s.h,s.l=q if m=='B' else wicks(s.r,q,g.random((2,LT,24)))
        s.add=np.zeros(LT); s.fset=np.full(LT,np.nan); s.bad=None; s.hurt=None; s.mult=1.; s.late=0; s.ev={}; s.crash=[]; s.stale=[]; s.ses=SES.copy(); s.kfix={}
        s.rho=np.clip(g.normal(.17,.07)+.13*slow(g,LT,(70,1.),(350,1.)),-.5,.7); s.gv=.0088*np.exp(.28*slow(g,LT,(60,1.),(300,.7))-.04+g.normal(0,.08)); s.gm=(g.normal(.09,.05)+.16*slow(g,LT,(90,1.),(300,.8)))/252; s.gz=stu(g,4.2,LT,6.); s.gx=np.zeros(LT); s.goals=[]
def dur(g,a,b): return max(int(round(np.exp(g.uniform(ln(a),ln(b))))),1)
def ab(a,b): return max(W0+a,0),W0+min(b,N)
def swing(o,a,b,k): A,B=ab(a,b); o.r[A:B]*=k; o.h[A:B]*=k; o.l[A:B]*=k
def usual(o,a,b): A,B=ab(a,b); return max(np.sqrt(np.mean(np.minimum(np.abs(o.r[A:B].sum(1)),.15)**2)),.008) if B>A else .03
def lean(o,a,b,x,keep=.5):
    """days a..b move by log x plus `keep` times their own move, in uneven clumps, each day in proportion to its own variance; returns the end"""
    b2=min(b,N); a=max(a,-W0)
    if b2<=a: return b2
    g=o.g; A,B=W0+a,W0+b2; n=b2-a; d=o.r[A:B].sum(1); q=np.minimum(d*d,.03); v=.5*np.convolve(np.pad(q,3,'edge'),np.ones(7)/7,'valid')+.5*q+1e-6
    k=1+int(g.poisson(n/22)); e=np.zeros(n,int); e[g.integers(0,n,k)]=1; v=v*g.standard_gamma(1.3,k+1)[np.cumsum(e)]*g.standard_gamma(1.5,n)+1e-9; t=x*n/(b-a)+(keep-1)*d.sum(); y=t*v/v.sum(); lim=max(.09,1.5*abs(t)/n)
    for _ in range(4): z=np.clip(y,-lim,lim); y=z+(t-z.sum())/n
    w=np.abs(o.r[A:B])+1e-5; w/=w.sum(1)[:,None]; o.r[A:B]+=y[:,None]*w; return b2
def rel(o,a,b,z,keep=.5): return lean(o,a,b,z*usual(o,a,b)*max(min(b,N)-a,1)**.5,keep)      # size in usual swings of that time
def pace(o,a,b,yearly,keep=1.):
    A,B=ab(a,b); 
    if B>A: o.r[A:B]+=yearly/365/24+(keep-1)*o.r[A:B].mean()
def goldgoal(o,a,b,x,keep=.4): o.goals.append((a,b,x,keep))                                 # gold's log move over a..b
def walls(o,a,b,wide):
    """a range that pulls the price back; its middle, width and strength change at irregular dates"""
    A,B=ab(a,b)
    if B-A>5: d=o.r[A:B].sum(1); o.r[A:B]+=(_walls(d-d.mean(),o.g.random((B-A,4)),wide)-d.mean())[:,None]/24
@njit(cache=True)
def _walls(d,u,k0):
    n=len(d); o=np.empty(n); x=mid=0.; q=.03; k=k0
    for i in range(n):
        if u[i,0]<1/80.: mid+=2.2*k0*(u[i,1]-.5); q=.008*np.exp(2.2*u[i,2]); k=k0*np.exp(u[i,3]-.5)
        y=(x-mid)/k; o[i]=-q*k*(y+.3*y*y*y) if abs(y)<3 else -q*k*y*3.7; x+=d[i]+o[i]
    return o
def costs(o,d,n,k):
    """dearer trading from counted day d for n days; k a number or an array"""
    o.hurt=np.ones(DT) if o.hurt is None else o.hurt; A=S0+max(d,0); B=min(A+n,DT); 
    if B>A: o.hurt[A:B]=np.maximum(o.hurt[A:B],np.broadcast_to(k,(n,))[:B-A])
def slowpoke(o,d,n,p):
    """orders late on a share p of the days"""
    o.bad=np.zeros(DT,bool) if o.bad is None else o.bad; A=S0+max(d,0); B=min(A+n,DT)
    if B>A: o.bad[A:B]|=o.g.random(B-A)<p
def trouble(o,d,n,sev=1.): g=o.g; costs(o,d,n,1+g.uniform(.5,4.5,n)*sev); slowpoke(o,d,n,.5*sev); A=W0+d; o.add[A:min(A+n+15,LT)]-=g.uniform(.05,.35)
def fallsize(g,top=.45): return ln(1-min(.12+g.gamma(2.2,.055),top))                     # mostly 12 to 35%
def black(o,d,x,back,gold=0.):
    """day d falls by x (log) within some hours; `back` is the share won back within hours (0: it goes on a little); gold falls by the share `gold` in its next session"""
    if d>=N-4: return
    g=o.g; D=W0+d; k=dur(g,1,14); h=int(g.integers(0,24)); i=24*D+h; R=o.r.reshape(-1); e=min(i+48,24*LT); R[i:e]*=.6; R[i:i+k]+=(x-R[i:i+k].sum())*g.dirichlet(np.full(k,.8))
    if back>0: m=dur(g,2,12); q=np.arange(i+k,min(i+k+m,24*LT)); R[q]+=-x*back*g.dirichlet(np.full(len(q),1.))
    else: m=dur(g,8,40); q=np.arange(i+k,min(i+k+m,24*LT)); R[q]+=x*g.uniform(-.25,.2)*g.dirichlet(np.full(len(q),.8))
    j=(i+k-1)//24; o.free[D:min(j+2,LT)]=True; S=o.l.reshape(-1); S[i:i+k]=np.minimum(S[i:i+k],np.minimum(R[i:i+k],0)*1.10); S[i+k:e]=np.maximum(S[i+k:e],-.12); U=o.h.reshape(-1); U[i:e]=np.minimum(U[i:e],.10); o.crash.append((i,k))
    if gold>0:
        t=D+int(np.argmax(SES[D:D+7]))
        if t<LT: o.gx[t]+=ln(1-gold); u=np.arange(t+1,min(t+1+dur(g,3,20),LT)); o.gx[u]+=g.uniform(-.004,.002)
def pop(o,d,x,back):
    """day d jumps up by x (log) within some hours; the share `back` is lost again over the next hours and days"""
    if d>=N-4: return
    g=o.g; D=W0+d; k=dur(g,1,14); i=24*D+int(g.integers(0,24)); R=o.r.reshape(-1); R[i:i+k]+=x*g.dirichlet(np.full(k,.9)); j=(i+k-1)//24; o.free[D:min(j+1,LT)]=True; m=dur(g,6,200); q=np.arange(i+k,min(i+k+m,24*LT)); R[q]-=x*back*g.dirichlet(np.full(len(q),.8)) if len(q) else 0.
def shaken(o,d):
    """a livelier market after an event, fading as a power of time"""
    g=o.g; n=dur(g,15,100); A=W0+d+2; B=min(A+n,LT)
    if B>A: k=1+g.uniform(.3,1.2)*(1+np.arange(B-A)/5.)**-.7; o.r[A:B]*=k[:,None]; o.h[A:B]*=k[:,None]; o.l[A:B]*=k[:,None]
def dates(g,k,a=15,b=N-15,gap=12):
    """k irregular dates, not too near one another"""
    t=np.sort(g.integers(a,b,k)); return [int(v) for i,v in enumerate(t) if i==0 or v-t[i-1]>=gap]
def start(o,a,z,back):
    """a rise and its failure"""
    g=o.g; n=dur(g,4,50); x=g.uniform(*z)*usual(o,a,a+n)*n**.5; b=lean(o,a,a+n,x,.4); return lean(o,b,b+dur(g,2,60),-x*g.uniform(*back),.4) if b<N else b
# ================================================= the worlds
P={}
def world(w,fam): return lambda f:(P.__setitem__(w,(fam,f)),f)[1]
@world('f01','sustained strong bull')
def _(o,g):
    a=-dur(g,1,40); y=g.uniform(.65,1.25)
    while a<N:
        n=dur(g,60,420); a=lean(o,a,a+n,y*g.uniform(.7,1.7)*n/365,.45)
        if a<N and g.random()<.7: a=lean(o,a,a+dur(g,4,45),-g.uniform(.07,.30),.5)
@world('f02','slow bull')
def _(o,g): swing(o,-40,N,g.uniform(.50,.80)); pace(o,0,N,g.uniform(.10,.30),.45); o.base*=.8
@world('f03','sustained bear')
def _(o,g):
    a=b=int(g.integers(-60,90)); T=dur(g,500,1092); x=ln(1-g.uniform(.60,.86)); e=min(a+T,N)
    while a<e:
        n=dur(g,20,220); a=lean(o,a,a+n,x*g.uniform(.7,1.7)*n/T,.45)
        if a<e and g.random()<.65: a=lean(o,a,a+dur(g,5,50),g.uniform(.08,.38),.5)
    A,B=ab(b,a); pace(o,b,a,(x*(a-b)/T-o.r[A:B].sum())*365/(B-A))
    if a<N-20: pace(o,a,N,g.uniform(-.25,.20),.5)
    o.base*=.6
@world('f04','gradual decline')
def _(o,g): swing(o,-40,N,g.uniform(.50,.85)); pace(o,0,N,-g.uniform(.15,.50),.40); o.base*=.6
@world('f05','sideways')
def _(o,g): swing(o,0,N,g.uniform(.65,1.05)); walls(o,0,N,g.uniform(.12,.36)); pace(o,0,N,g.uniform(-.08,.08),.5)
@world('f06','repeated false breakouts')
def _(o,g):
    a=dur(g,2,70)
    while a<N-8:
        if g.random()<.12: a=rel(o,a,a+dur(g,40,220),g.uniform(.5,1.5),.4)
        else: a=start(o,a,(1.,2.2),(.6,1.3))
        a=rel(o,a,a+dur(g,4,130),g.normal(-.05,.3),.4) if a<N-8 else a
    pace(o,0,N,g.uniform(-.15,.35),.25)
@world('f07','sudden crashes')
def _(o,g):
    pace(o,0,N,g.uniform(.0,.7),.7)
    for d in dates(g,1+int(g.poisson(1.8))): black(o,d,fallsize(g),g.uniform(.2,.8) if g.random()<.35 else 0.,g.uniform(.01,.04) if g.random()<.3 else 0.); trouble(o,d,dur(g,1,12),g.uniform(.2,.9)); shaken(o,d)
@world('f08','sudden recoveries')
def _(o,g):
    a=dur(g,2,60)
    while a<N-20:
        n=dur(g,30,260); x=g.uniform(.25,.95)*min((n/90)**.4,1.4); a=lean(o,a,a+n,-x,.45)
        if a<N-12:
            for _ in range(int(g.integers(1,4))): z=g.uniform(.12,.32); pop(o,a,z,g.uniform(0,.3)); a+=dur(g,2,14)
            a=lean(o,a,a+dur(g,20,260),x*g.uniform(.0,.7),.6) if a<N else a
@world('f09','V-shaped recoveries')
def _(o,g):
    a=dur(g,5,250)
    while a<N-20:
        x=-ln(1-g.uniform(.32,.60)); a=lean(o,a,a+dur(g,4,75),-x,.35); a=lean(o,a,a+dur(g,4,80),x*g.uniform(.75,1.3),.35) if a<N else a; a=rel(o,a,a+dur(g,40,400),g.normal(.25,.6),.7) if a<N else a
@world('f10','repeated crash-and-recovery cycles')
def _(o,g):
    a=dur(g,3,80)
    while a<N-12:
        x=-ln(1-g.uniform(.25,.55))
        if g.random()<.5: black(o,a,-x*g.uniform(.35,.65),0.); a=lean(o,a+2,a+2+dur(g,3,40),-x*.4,.5)
        else: a=lean(o,a,a+dur(g,5,90),-x,.4)
        a=lean(o,a,a+dur(g,15,240),x*g.uniform(.7,1.25),.45) if a<N else a
        a=rel(o,a,a+dur(g,3,90),g.normal(0,.4),.6) if a<N else a
@world('f11','extremely volatile')
def _(o,g):
    swing(o,-30,N,g.uniform(1.45,1.90)); o.wide=1.15; pace(o,0,N,g.uniform(-.5,.6),.7); o.base*=g.uniform(.8,1.6); o.edge*=.6
@world('f12','exceptionally calm then crash')
def _(o,g):
    a=dur(g,3,200)
    while a<N-40:
        n=min(dur(g,35,260),N-15-a); swing(o,a,a+n,g.uniform(.32,.60)); b=rel(o,a,a+n,g.normal(.7,.6),.4)
        if g.random()<.8:
            x=fallsize(g); back=g.uniform(.3,.8) if g.random()<.35 else 0.; black(o,b,x,back,g.uniform(.01,.06) if g.random()<.4 else 0.); d=b+2
            while g.random()<.40 and d<N-6: d+=dur(g,1,14); black(o,d,ln(1-g.uniform(.07,.18)),0.); d+=2
            trouble(o,b,min(d-b+dur(g,1,10),N-b),g.uniform(.3,1.)); shaken(o,d-2); a=lean(o,d,d+dur(g,8,150),-x*g.uniform(-.5,1.1),.7) if d<N else d
        else: a=rel(o,b,b+dur(g,20,150),g.normal(.5,.9),.8)
        a+=dur(g,20,400)
@world('f13','long period without profitable trends')
def _(o,g):
    n=dur(g,650,1400); a=int(g.integers(0,max(N-n,1))) if n<N else 0; b=min(a+n,N); d=o.r[W0+a:W0+b].sum(1); o.r[W0+a:W0+b]+=(_stall(d-d.mean()+g.uniform(-.35,.15)/365,g.random((b-a,2)),g.uniform(.8,1.5))-d.mean())[:,None]/24
@njit(cache=True)
def _stall(d,u,q):
    """moves that go on for weeks are handed back: the 30-day move draws an opposite answer that comes unevenly"""
    n=len(d); add=np.empty(n); c=np.zeros(n+1); v=.03**2; f=1.; k=20
    for i in range(n):
        if u[i,0]<1/45.: f=.3+1.4*u[i,1]; k=int(8+45*u[i,1])
        m=c[i]-c[max(i-k,0)]; add[i]=-q*f*m/k*1.0; x=d[i]+add[i]; c[i+1]=c[i]+x
    return add
@world('f14','rapidly changing regimes')
def _(o,g):
    a=-30
    while a<N:
        n=dur(g,6,100); swing(o,a,a+n,np.exp(g.normal(-.05,.42))); b=rel(o,a,a+n,g.normal(.08,1.25),.5); A,B=ab(a,b); o.rho[A:B]=g.uniform(-.4,.7); o.gv[A:B]*=np.exp(g.normal(0,.25)); o.add[A:B]+=g.normal(0,.07); a=b
@world('f15','Bitcoin up gold down')
def _(o,g): pace(o,0,N,g.uniform(.35,.90),.5); goldgoal(o,int(g.integers(-120,30)),N,-g.uniform(.12,.50)); o.rho-=g.uniform(.0,.35)
@world('f16','gold up Bitcoin down')
def _(o,g): pace(o,0,N,-g.uniform(.15,.65),.5); goldgoal(o,int(g.integers(-120,30)),N,g.uniform(.25,.85)); o.rho-=g.uniform(.0,.35); o.base*=.6
@world('f17','both up')
def _(o,g): pace(o,0,N,g.uniform(.35,.85),.5); goldgoal(o,int(g.integers(-120,30)),N,g.uniform(.25,.80)); o.rho+=g.uniform(0,.25)
@world('f18','both crash together')
def _(o,g):
    for d in dates(g,1+int(g.poisson(1.1)),30,N-40,60):
        m=dur(g,20,200); goldgoal(o,d-m,d,g.uniform(.0,.18),.6); A,B=ab(d-3,d+dur(g,20,120)); o.rho[A:B]=g.uniform(.5,.85); o.gv[A:B]*=g.uniform(1.3,2.2); x=fallsize(g); black(o,d,x,0.,g.uniform(.03,.09)); trouble(o,d,dur(g,2,15),g.uniform(.4,1.)); shaken(o,d)
        n=dur(g,15,200); e=d+2+n; lean(o,d+2,e,x*g.uniform(-.4,1.),.6); goldgoal(o,d+3,e,-g.uniform(.03,.20),.5)
@world('f19','correlations change unexpectedly')
def _(o,g):
    a=-60
    while a<N: n=dur(g,8,300); A,B=ab(a,a+n); o.rho[A:B]=g.choice([-1,1],p=(.4,.6))*g.uniform(.3,.88); o.gv[A:B]*=np.exp(g.normal(.05,.25)); a+=n
@world('f20','negative funding for long')
def _(o,g):
    a=dur(g,5,300); pace(o,0,N,g.uniform(-.25,.4),.7)
    while a<N-30:
        n=dur(g,120,800); A,B=ab(a,a+n); o.fset[A:B]=-g.uniform(.02,.30)*np.exp(.5*slow(g,B-A,(8,1.),(40,1.))-.12); a+=n+dur(g,40,500)
    o.base*=.6; o.resk=g.uniform(-.2,.6)
@world('f21','abrupt increase in trading costs')
def _(o,g):
    a=dur(g,20,600)
    while a<N-10:
        n=N-a if g.random()<.45 else min(dur(g,60,700),N-a); costs(o,a,n,g.uniform(1.8,6.)*np.exp(.2*slow(g,n,(10,1.),(60,1.)))); a+=n+dur(g,30,400)
    pace(o,0,N,g.uniform(-.1,.5),.8)
@world('f22','liquidity shortage and wide spreads')
def _(o,g):
    for d in dates(g,3+int(g.poisson(5)),5,N-8,10):
        n=dur(g,3,90); n=min(n,N-d); swing(o,d,d+n,g.uniform(1.,1.45)); costs(o,d,n,1+g.uniform(.8,7.)*g.uniform(.4,1.3,n)); slowpoke(o,d,n,g.uniform(.2,.9))
        if g.random()<.35: black(o,d+int(g.integers(0,n)),ln(1-g.uniform(.08,.24)),0.)
    o.edge*=g.uniform(.1,.7); o.late=int(g.random()<.25)
@world('f23','exchange failure')
def _(o,g):
    d=int(g.integers(20,N-40)); d+=int(np.argmax(SES[W0+d:W0+d+7])); x=ln(1-g.uniform(.10,.36)); 
    if g.random()<.75: black(o,d,x,0.,g.uniform(.005,.05) if g.random()<.4 else 0.)
    phi=g.uniform(.15,.60); K=g.uniform(.1,.45); o.kfix[W0+d]=(-min(g.uniform(.05,.30),.6),); o.ev=dict(ev=24*(S0+d)+int(g.integers(0,24)),phi=phi,evK=K,delay=int(dur(g,30,240))); costs(o,d,dur(g,4,45),g.uniform(2.,6.)); slowpoke(o,d,dur(g,2,30),.7); o.add[W0+d:W0+d+dur(g,5,60)]-=g.uniform(.1,.5); shaken(o,d); lean(o,d+3,d+3+dur(g,10,200),x*g.uniform(-.8,1.2),.7)
@world('f24','forced liquidation and collateral shortage')
def _(o,g):
    for d in dates(g,2+int(g.poisson(2.5)),10,N-12,12):
        m=dur(g,4,60); lean(o,d-m,d,-g.uniform(.05,.40),.6); x=ln(1+min(.12+g.gamma(2.,.075),.55)); pop(o,d,x,g.uniform(0,.9)); 
        if g.random()<.5: pop(o,d+dur(g,2,8),x*g.uniform(.3,.8),g.uniform(0,.8))
        n=dur(g,5,70); A,B=ab(d-3,d+n); o.add[A:B]-=g.uniform(.15,.8)*np.linspace(1,.2,B-A); costs(o,d,dur(g,1,8),g.uniform(1.5,5.)); shaken(o,d)
        if g.random()<.4 and d+4<N-6: black(o,d+3+dur(g,1,30),ln(1-g.uniform(.10,.30)),0.)
@world('f25','missing data and delayed decisions')
def _(o,g):
    for d in dates(g,5+int(g.poisson(9)),3,N-8,4): o.stale.append((24*(W0+d)+int(g.integers(0,24)),dur(g,2,48)))
    for d in dates(g,2+int(g.poisson(3)),3,N-30,20): slowpoke(o,d,dur(g,5,160),g.uniform(.4,1.))
    for d in dates(g,2+int(g.poisson(4)),3,N-20,10): o.ses[W0+d:W0+d+dur(g,2,12)]=False
    o.late=int(g.random()<.4)
@world('f26','several severe conditions at once')
def _(o,g):
    d=int(g.integers(20,N-160)); n=dur(g,60,500); x=ln(1-g.uniform(.45,.78)); 
    black(o,d,fallsize(g),0.,g.uniform(.02,.08)); lean(o,d+2,d+n,x*.6,.6); goldgoal(o,d+3,d+n,-g.uniform(.05,.30),.5); A,B=ab(d,d+n); o.rho[A:B]=g.uniform(.3,.75); swing(o,d+2,d+n,g.uniform(1.,1.3)); trouble(o,d,dur(g,10,120),g.uniform(.4,1.)); o.fset[A:B]=np.where(g.random()<.7,-g.uniform(.03,.35),np.nan)
    if g.random()<.6 and d+n<N-20: black(o,d+dur(g,10,n),ln(1-g.uniform(.10,.28)),0.,g.uniform(0,.04)); 
    if g.random()<.5: pop(o,d+dur(g,8,n),ln(1+g.uniform(.12,.40)),g.uniform(.3,1.))
    costs(o,d,min(n+dur(g,10,300),N-d),g.uniform(1.5,4.))
    if g.random()<.4: q=int(g.integers(d,min(d+n,N-10))); o.ev=dict(ev=24*(S0+q)+int(g.integers(0,24)),phi=g.uniform(.15,.55),evK=g.uniform(.1,.45),delay=int(dur(g,30,160)))
    if g.random()<.5: a=min(d+n,N); a=start(o,a,(1.,2.2),(.6,1.3)) if a<N-8 else a; start(o,a,(1.,2.2),(.6,1.3)) if a<N-8 else a
    if g.random()<.4: o.stale.append((24*(W0+d+dur(g,1,40)),dur(g,3,60)))
@world('o1','ordinary, like the past')
def _(o,g): pace(o,0,N,g.normal(.24,.15),.55)
@world('o2','ordinary, mature and slower')
def _(o,g): swing(o,-W0,N,g.uniform(.52,.78)); pace(o,0,N,g.normal(.10,.08),.5); o.base*=.75; o.edge*=.6
WORLDS={w:dict(family=P[w][0]) for w in P}
def history(w,h,mech=None):
    m=mech or MECH[h%3]; s=[SEED,zlib.crc32(('third bank '+w).encode()),h,ord(m)]; o=Hist(np.random.default_rng(s),m); g=o.g=np.random.default_rng(s+[41]); o.base=float(np.clip(g.lognormal(ln(.090),.40),.03,.22)); o.edge=float(np.clip(g.lognormal(-.22,.40),.2,1.8)); o.resk=1.; o.wide=1.; P[w][1](o,g)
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
