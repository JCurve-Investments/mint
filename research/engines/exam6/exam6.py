"""EXAM-6, sealed hidden bank. Do not open before the forms are frozen. WORLDS, make(world,h). Needs bank.npz beside it (real standardised moves up to 30 June 2025)."""
import os, zlib, numpy as np
from numba import njit
_B={k:v for k,v in np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bank.npz')).items()}
_N=[str(x) for x in _B['names']]; _FX=[n for n in _N if n.endswith('_X') or n in('6E_F','6J_F','6B_F','6A_F','6C_F','6S_F','6N_F','6M_F','DX-Y.NYB')]
_MET=['GC_F','GC_F','SI_F','PL_F','HG_F','PA_F']; _BSH=np.array([.96,.94,1.10,.97])/2
K=dict(b=4,g=1); Y=dict(b=365.,g=252.); DD=dict(b=1495,g=1056); WU=dict(b=400,g=300)

# ---------- loops ----------
@njit(cache=True)
def _agents(n,k,e,f,g,kap,lev,mar,imp,hl1,hl2,sv):
    """crowd model. e noise, f moves of the anchor (value), g crowd strength, kap pull to value, lev how much credit builds up, mar margin, imp impact of forced closing"""
    r=np.zeros(n); x=0.; v=0.; m1=m2=0.; c=0.; s2=1.; Q=0.; E=0.; q=0.; F=0.; a1=.5**(1/(hl1*k)); a2=.5**(1/(hl2*k)); as_=.5**(1/(12.*k)); ac=.5**(1/(4.*k)); S=1/k**.5
    for i in range(n):
        s=S*s2**.5; v+=f[i]*S; want=np.tanh(g*(.5*m1/(S*(1-a1)**.5)+.5*m2/(S*(1-a2)**.5))); dc=(1-ac)*(want-c); c+=dc
        gap=v-x; d=s*e[i]*sv+1.5*S*k**.5*dc+kap*gap*(1+abs(gap)/12)/k
        if Q>0 and x<E-mar: h=min(Q,.45*Q+.02); d-=imp*h; Q-=h         # longs forced out
        if q>0 and x>F+mar: h=min(q,.45*q+.02); d+=.8*imp*h; q-=h       # shorts forced out
        if c>0: a=lev*c/k*.03; E=(E*Q+x*a)/(Q+a) if Q+a>0 else x; Q=min(Q+a,1.5)
        else: a=-lev*c/k*.03; F=(F*q+x*a)/(q+a) if q+a>0 else x; q=min(q+a,1.2)
        Q*=1-.01/k; q*=1-.012/k; E+=(x-E)*.02/k; F+=(x-F)*.02/k
        d=max(min(d,9.),-14.); x+=d; r[i]=d; m1=a1*m1+(1-a1)*d; m2=a2*m2+(1-a2)*d; s2=as_*s2+(1-as_)*min(d*d*k,30.); s2=.985**(1/k)*s2+(1-.985**(1/k))*1.
    return r
@njit(cache=True)
def _feed(z,k,a,hl,cap):
    """own moves raise later swings, falls more than rises"""
    n=len(z); o=np.zeros(n); E=1.; d=.5**(1/(hl*k)); s=k**.5
    for i in range(n): y=z[i]*(1-a+a*E)**.5; o[i]=(1-a+a*E)**.5; w=min((y*s)**2,cap)*(1.25 if y<0 else .75); E=d*E+(1-d)*w
    return o
@njit(cache=True)
def _pull(r,c,kap):
    o=np.zeros(len(r)); x=0.
    for i in range(len(r)): d=r[i]-kap[i]*(x-c[i]); x+=d; o[i]=d
    return o
@njit(cache=True)
def _anti(r,k,b1,b2,b3,h1,h2,h3):
    o=np.zeros(len(r)); x=0.; a=b=c=0.; A=1-.5**(1/(h1*k)); B=1-.5**(1/(h2*k)); C=1-.5**(1/(h3*k))
    for i in range(len(r)): d=r[i]-b1*A*(x-a)-b2*B*(x-b)-b3*C*(x-c); x+=d; a+=A*(x-a); b+=B*(x-b); c+=C*(x-c); o[i]=d
    return o
@njit(cache=True)
def _ar(e,phi,s): 
    o=np.zeros(len(e)); x=e[0]*s
    for i in range(len(e)): x=phi*x+s*(1-phi*phi)**.5*e[i]; o[i]=x
    return o

# ---------- one market in the making ----------
class M:
    def __init__(s,world,h):
        s.a=world[0]; s.g=np.random.default_rng([zlib.crc32(world.encode()),int(h),660077]); s.k=K[s.a]; s.D=DD[s.a]; s.W=WU[s.a]; s.n=s.D*s.k; s.yr=Y[s.a]; s.C=s.D-s.W
        s.mu=np.zeros(s.n); s.J=np.zeros(s.n); s.jw=np.zeros(s.n); s.m=np.ones(s.n); s.hurt=np.ones(s.n); s.stop=np.zeros(s.n,bool); s.fail=None; s.fund=None; s.ir=None
    def b(s,x,y): return x if s.a=='b' else y
    def lu(s,lo,hi,n=None): return np.exp(s.g.uniform(np.log(lo),np.log(hi),n))
    def u(s,lo,hi): return s.g.uniform(lo,hi)
    def days(s,x): return max(1,int(round(x*(1. if s.a=='b' else 252/365))))       # calendar days -> days of this market
    def p(s,x): return s.g.random()<x
    # --- noise: sets s.r (moves without drift), s.s (swing a day, per bar), s.w (wicks) at yearly swing `vol`
    def noise(s,vol,kind=None,vv=1.,own=.3):
        """vv scales how much the swing itself moves; kinds: own (same asset, real blocks), alien (other real markets), lm (long memory + excitement), ag (crowd)"""
        g=s.g; kind=kind or g.choice(['own','alien','lm','ag'],p=[own,.25,.25,1-.5-own]); s.kind=kind; k=s.k; L=vol/s.yr**.5
        if kind in('own','alien'):
            z,u,v=s.src(kind); ix=s.blocks(z,v,*sorted(s.lu(8,300,2))); Z=z[ix]-z.mean(0); lv=v[ix]-np.log(np.mean(np.exp(2*v)))/2; lv=lv*vv
            if s.flip and s.p(.5): Z=-Z
            sg=np.repeat(np.exp(lv)*L,k); s.r=Z.ravel()*sg; s.w=u[ix].ravel()*sg; s.s=sg
        elif kind=='lm':
            lv=np.zeros(s.D); t=np.array([3,10,35,120,420.])*s.lu(.7,1.4); a=np.array([.12,.18,.22,.24,.24])*s.lu(.75,1.3)*vv
            for T,q in zip(t,a): lv+=_ar(g.standard_normal(s.D),np.exp(-1/T),q)
            lv-=np.log(np.mean(np.exp(2*lv)))/2; df=s.lu(2.9,6); z=g.standard_t(df,s.n)/(df/(df-2))**.5
            z*=np.tile(_BSH*g.dirichlet([150]*4)*4,s.D) if k==4 else np.where(np.arange(s.D)%5==0,1.12,.97); fb=_feed(z,k,s.u(.15,.4),s.lu(3,15),40.)
            sg=np.repeat(np.exp(lv)*L,k)*fb; s.r=z*sg; s.s=sg; s.w=s.wick(z,sg)
        else:
            x=s.crowd(s.lu(.1,.6),s.lu(.004,.03),s.lu(.2,1.5),s.lu(4,12),s.lu(1.5,5)); s.setr(x,vol)
        return s
    def crowd(s,gc,kap,lev,mar,imp):
        g=s.g; df=s.lu(3.2,8); e=g.standard_t(df,s.n)/(df/(df-2))**.5; f=.6*g.standard_normal(s.n); lv=_ar(g.standard_normal(s.D),np.exp(-1/s.lu(40,300)),s.u(.15,.4)); e*=np.repeat(np.exp(lv),s.k)
        return _agents(s.n,s.k,e,f,gc,kap,lev,mar,imp,s.lu(4,20),s.lu(25,110),.8)
    def setr(s,x,vol):
        k=s.k; x=x/(np.sqrt(np.mean(np.clip(x,-4,4)**2)*k)); sg=np.sqrt(np.maximum(_ew(x*x*k,.5**(1/(12*k))),.05)); L=vol/s.yr**.5; s.r=x*L; s.s=sg*L; s.w=s.wick(x/sg,s.s)
    def wick(s,z,sg): return sg*s.b(.155,.18)*np.exp(s.g.normal(0,s.b(.8,.95),s.n))*(.55+.5*np.minimum(np.abs(z)*s.k**.5,6))
    def src(s,kind):
        g=s.g; s.flip=False
        if s.a=='b':
            if kind=='own': return _B['btc_z'],_B['btc_u'],_B['btc_v']
            n=_N[g.integers(len(_N))]; s.flip=n in _FX; z,u,v=(_B[n+q] for q in('_z','_u','_v')); o=g.integers(4); m=(len(v)-o)//4*4
            v=v[o:o+m]; v=np.clip((v-np.median(v))*1.0,-1.2,1.6); return z[o:o+m].reshape(-1,4)/2,u[o:o+m].reshape(-1,4)/2,v[::4]
        n='GC_F' if kind=='own' else ((_MET[g.integers(6)] if g.random()<.4 else _N[g.integers(len(_N))]))
        s.flip=n in _FX; z,u,v=(_B[n+q] for q in('_z','_u','_v')); return z[:,None],u[:,None],v
    def blocks(s,z,v,a,b,match=8):
        """days drawn in blocks of a..b days; each next block starts where swing and the last month's rise looked alike"""
        g=s.g; N=len(v); d=z.sum(1); key='_c'; cs=np.r_[0.,np.cumsum(d)]; j=np.arange(N); mo=(cs[j]-cs[np.maximum(j-25,0)])/5; o=[]; n=0; c=int(g.integers(0,N-30))
        while n<s.D:
            l=int(min(s.lu(max(a,2),max(b,a+1)),N-c-1,s.D-n)); l=max(l,1); o.append(np.arange(c,c+l)); n+=l; e=c+l-1; t=g.integers(0,N-30,match); c=int(t[np.argmin(np.abs(v[t]-v[e])*2.2+np.abs(mo[t]-mo[e])*.6)])
        return np.concatenate(o)[:s.D]
    # --- drift pieces (log moves), rough on purpose: bursts, stalls and counter-moves
    def piece(s,n,move,rough=1.,curve=1.):
        """n bars that should add up to about `move`"""
        n=int(max(n,1)); g=s.g; c=max(1,int(n/(s.k*s.lu(2,14)))); w=g.gamma(1/rough**2/1.2,1.,c)+g.normal(0,.35*rough,c)*(1/rough**2/1.2); 
        if w.sum()<.35*c/rough**2/1.2: w=np.abs(w)+1e-9
        cut=np.sort(g.integers(0,n,c-1)); e=np.r_[0,cut,n]; ln=np.diff(e); x=np.repeat(w,ln); t=(np.arange(n)+.5)/n; x=x*curve*t**(curve-1); return move*x/(x.sum() if abs(x.sum())>1e-9 else 1.)
    def add(s,i,x):
        i=int(i); j=min(i+len(x),s.n)
        if i<s.n: s.mu[i:j]+=x[:j-i]
        return j
    def regimes(s,lo,hi,f,start=0,end=None):
        """lengths lo..hi days on a log scale; f() gives the yearly log drift of the next stretch"""
        i=start*s.k; end=s.n if end is None else end*s.k
        while i<end:
            n=int(s.lu(lo,hi)*s.k); d=f(); i=s.add(i,s.piece(n,d*n/s.k/s.yr,s.u(.5,1.2))) if i+n<end else s.add(i,s.piece(end-i,d*(end-i)/s.k/s.yr,s.u(.5,1.2)))
        return s
    def jump(s,i,size,bars,deep=.35):
        """a sudden log move of `size` over about `bars` bars; for falls the low is deeper than the close; swings stay high afterwards"""
        i=int(i); n=max(1,int(round(bars))); w=s.g.dirichlet(np.full(n,.9)); w=w*(1-.25*(n>2)); 
        if n>2: w[s.g.integers(n)]+=.25
        j=min(i+n,s.n); 
        if i>=s.n: return i
        s.J[i:j]+=size*w[:j-i]
        if size<0: s.jw[i:j]+=-size*w[:j-i]*s.g.uniform(0,deep,j-i)
        return j
    def after(s,i,a,t):
        i=int(i); 
        if i<s.n: x=np.arange(s.n-i)/s.k; s.m[i:]*=1+a*(1+x/t)**-s.u(.6,1.1)
    def when(s,lo=.05,hi=.9): return int((s.W+s.u(lo,hi)*s.C)*s.k)
    def outage(s,i,days): i=int(i); s.stop[i:i+max(1,int(round(days*s.k)))]=True
    def cost(s,i,days,x): i=int(i); n=max(1,int(days*s.k)); j=min(i+n,s.n); s.hurt[i:j]=np.maximum(s.hurt[i:j],1+(x-1)*np.exp(-np.arange(j-i)/max(n/2.5,1)))
    def rush(s,mu,c=1.6):
        """fast moves come with larger swings, so that no stretch is a clean line"""
        q=_ewn(np.abs(mu),.5**(1/(1.5*s.k))); q=np.maximum(q,np.abs(mu)*.7)*s.k/np.maximum(s.s*s.m,1e-9); return np.sqrt(1+(c*np.minimum(q,2.5))**2)
    def build(s):
        k=s.k; s.m=s.m*s.rush(s.mu); r0=s.r*s.m; r=r0+s.mu+s.J; lim=s.b((-1.6,.7),(-.28,.2)); r=np.clip(r,*lim); w=s.w*s.m+s.jw; lo=np.exp(np.minimum(r,0)-np.clip(w,0,s.b(.9,.12))); lo=np.minimum(lo,1.)
        p=s.b(s.lu(200,60000),s.lu(250,3000))*np.exp(np.r_[0,np.cumsum(r)]); lo=np.minimum(lo,p[1:]/p[:-1]); lo=np.maximum(lo,.02); p=np.maximum(p,1e-6); lo=np.minimum(lo,p[1:]/p[:-1]); lo=np.minimum(lo,1.)
        if s.ir is None: s.rate()
        if s.a=='g': f=np.zeros(s.D)
        else: f=s.fund if s.fund is not None else s.funding(r)
        return dict(asset='btc' if s.a=='b' else 'gold',p=p,lo=lo,ir=s.ir.astype(float),fund=f.astype(float),hurt=s.hurt,stop=s.stop,fail=s.fail,S0=s.W)
    def rate(s):
        x=_B['irx']; m=s.D if s.a=='g' else int(s.D*252/365)+2; o=s.g.integers(0,len(x)-m) if s.p(.5) else s.g.integers(len(x)-6500,len(x)-m); y=x[o:o+m]; s.ir=np.interp(np.linspace(0,m-1,s.D),np.arange(m),y)
    def funding(s,r,base=.07):
        x=r.reshape(-1,s.k).sum(1); v=np.sqrt(np.maximum(_ew(x*x,.97),1e-8)); m=_ew(x/v,.9)*3; e=_ar(s.g.standard_normal(s.D),.6,.09)+_ar(s.g.standard_normal(s.D),.985,.05); f=base+.09*np.maximum(m,-.6)*np.where(m>0,1+m*.6,1)+e; f=np.where(np.abs(f-.1)<.05,.11,f); return np.clip(f,-1.2,1.3)
def _ew(x,a): return _ewn(np.asarray(x,float),a)
@njit(cache=True)
def _ewn(x,a):
    o=np.zeros(len(x)); s=x[:min(60,len(x))].mean()
    for i in range(len(x)): s=a*s+(1-a)*x[i]; o[i]=s
    return o

# ---------- shared parts ----------
def back(s): 
    """what was before the counted years: nothing special, a mild random drift"""
    return s.u(-.3,.7) if s.a=='b' else s.u(-.08,.14)
def vol(s,lo=None,hi=None): return s.lu(lo or s.b(.36,.10),hi or s.b(.95,.24))
def crashes(s,times,big,rec=None,stopp=0.,costp=0.):
    """sudden falls of log size big(); rec: (chance, share won back, days)"""
    for i in times:
        A=big(); e=s.jump(i,-A,s.lu(1,s.b(14,6))); s.after(i,s.lu(.4,2.5),s.lu(2,15))
        if rec and s.p(rec[0]): s.add(e+int(s.lu(.5,8)*s.k),s.piece(s.lu(*rec[2])*s.k,A*s.u(*rec[1]),.8,s.u(.45,1.1)))
        if s.p(stopp): s.outage(i+s.g.integers(-1,3),s.lu(.25,s.b(4,3)))
        if s.p(costp): s.cost(i,s.lu(1,20),s.lu(3,30))
def fakes(s,start,end,half,grow,true_p):
    """a range with pushes through its edge that get larger and last longer each time, then fail; perhaps the last one is real"""
    k=s.k; n=s.n; c=np.zeros(n); kap=np.zeros(n); kap[start:end]=np.log(2)/(s.lu(6,30)*k); i=start+int(s.lu(8,60)*k); j=0; sd=1 if s.p(.65) else -1; same=s.p(.5)
    while i<end:
        up=int(s.lu(3,22)*k); ho=int(s.lu(2,10)*k*(1+.5*j*s.u(.3,1.4))); dn=int(s.lu(.5,8)*k); h=half*(1.1+grow*j)*s.u(.8,1.25)*sd; path=np.r_[np.cumsum(s.piece(up,h,.8)),np.full(ho,h)+np.linspace(0,.3*h*s.u(-.5,1),ho),np.linspace(h,-.4*h*s.u(0,1),dn)]; m=min(len(path),end-i); c[i:i+m]=path[:m]; kap[i:i+m]=np.log(2)/(s.lu(2.5,12)*k)
        i+=len(path)+int(s.lu(5,70)*k); j+=1; sd=sd if same and s.p(.8) else (1 if s.p(.6) else -1)
    c[:start]=0; b=s.r*s.m*s.rush(np.diff(c,prepend=0.),1.3)+s.mu; x=b.copy(); y=_pull(b[start:],c[start:],kap[start:]); x[start:]=y; s.r=x; s.mu=np.zeros(n); s.m=np.ones(n)
    if end<n and s.p(true_p): s.add(end,s.piece(s.lu(60,400)*k,half*s.lu(1.5,5)*(1 if s.p(.65) else -1),.9))
def poisson(s,per_year,least=1):
    m=max(least,s.g.poisson(per_year*s.C/s.yr)); return np.sort([s.when(.02,.95) for _ in range(m)])

# ---------- families, written once; numbers for each asset ----------
def rise(s):
    s.noise(vol(s)); S=s.lu(.7,2.6) if s.a=='b' else s.lu(.14,.42); lo=s.days(60)
    s.regimes(lo,s.days(700),lambda: S*s.u(.7,1.4) if s.p(.78) else -S*s.u(.1,.8))
def creep(s):
    s.noise(vol(s,s.b(.25,.08),s.b(.55,.16))); S=s.lu(.12,.5) if s.a=='b' else s.lu(.03,.13); s.mu+=s.piece(s.n,S*s.D/s.yr,s.u(.4,1.1)); s.regimes(s.days(30),s.days(300),lambda: s.g.normal(0,S*.8))
def longfall(s):
    s.noise(vol(s)); s.regimes(s.days(60),s.days(300),lambda: back(s),0,s.W); i=s.W+int(s.u(-.3,.45)*s.C); n=int(s.lu(s.days(280),s.days(1000))); A=s.lu(.8,2.4) if s.a=='b' else s.lu(.25,.65)
    s.add(i*s.k,s.piece(n*s.k,-A,s.u(.6,1.3),s.u(.6,1.5))); j=i+n
    if j<s.D-20: s.regimes(s.days(60),s.days(400),lambda: s.u(-.4,1.) if s.a=='b' else s.u(-.1,.18),j)
    if s.p(.6): crashes(s,[int(s.u(i,min(j,s.D-9))*s.k) for _ in range(s.g.integers(1,4))],lambda: s.lu(.08,.4) if s.a=='b' else s.lu(.03,.11),(.5,(.2,.7),(5,60)))
def slide(s):
    s.noise(vol(s,s.b(.25,.07),s.b(.6,.16))); S=s.lu(.1,.5) if s.a=='b' else s.lu(.025,.11); s.mu-=s.piece(s.n,S*s.D/s.yr,s.u(.4,1.1)); q=S*s.lu(.6,2.2); s.regimes(s.days(25),s.days(260),lambda: s.g.normal(0,q))
def flat(s):
    s.noise(vol(s,s.b(.25,.08),s.b(.8,.2))); v=s.s.mean()*s.k**0; x=_ar(s.g.standard_normal(s.D),np.exp(-1/s.lu(80,500)),v*s.lu(4,14)); x-=x[0]; kap=np.full(s.n,np.log(2)/(s.lu(12,120)*s.k)); s.r=_pull(s.r,np.repeat(x,s.k),kap)
def fakeouts(s):
    s.noise(vol(s,s.b(.3,.09),s.b(.8,.2))); s.regimes(s.days(60),s.days(300),lambda: back(s),0,int(s.W*.7)); h=s.s.mean()*s.lu(2.5,6.5); a=int(s.W*s.u(.6,1.1)*s.k); fakes(s,a,min(int((s.W+s.C*s.u(.45,1.15))*s.k),s.n),h,s.lu(.1,.6),.6)
def crash(s):
    s.noise(vol(s)); s.regimes(s.days(30),s.days(400),lambda: s.g.normal(.35,.9) if s.a=='b' else s.g.normal(.05,.16)); crashes(s,poisson(s,s.lu(.3,2.)),lambda: s.lu(.18,1.1) if s.a=='b' else s.lu(.06,.24),(.35,(.1,1.),(5,250)),.25,.3)
def vee(s):
    s.noise(vol(s)); s.regimes(s.days(60),s.days(400),lambda: back(s)); w=s.p(.5)
    for i in poisson(s,s.lu(.35,1.3)):
        A=s.lu(.25,1.) if s.a=='b' else s.lu(.07,.24); n=s.lu(1,s.days(45))*s.k; e=s.add(i,s.piece(n,-A,.8)) if s.p(.5) else s.jump(i,-A,s.lu(1,s.b(12,6))); s.after(i,s.lu(.3,1.6),s.lu(4,25)); L=s.lu(3,s.days(110))*s.k
        if w and s.p(.8): q=s.u(.35,.95); e=s.add(e+int(s.lu(.3,8)*s.k),s.piece(L*.6,A*q,.8,s.u(.5,1))); e=s.add(e+int(s.lu(1,25)*s.k),s.piece(s.lu(2,30)*s.k,-A*q*s.u(.7,1.25),.8)); L=s.lu(4,s.days(140))*s.k
        s.add(e+int(s.lu(.3,6)*s.k),s.piece(L,A*s.u(.7,1.35),.8,s.u(.4,1.)))
def cycles(s):
    s.noise(vol(s)); i=int(s.u(0,120)*s.k); P=s.lu(s.days(70),s.days(700)); tr=s.u(-.25,.45) if s.a=='b' else s.u(-.06,.08); s.mu+=tr/s.yr/s.k
    while i<s.n:
        A=(s.lu(.3,1.3) if s.a=='b' else s.lu(.07,.26))*min(1,(P/s.days(260))**.5); f=P*s.lu(.06,.45); i=s.add(i,s.piece(f*s.k,-A,.9,s.u(.7,1.6))); s.after(max(i-int(f*s.k),0),s.lu(.15,.9),s.lu(5,30)); i+=int(P*s.lu(.02,.3)*s.k); i=s.add(i,s.piece(P*s.lu(.25,1.1)*s.k,A*s.u(.6,1.35),1.,s.u(.5,1.6))); i+=int(P*s.lu(.02,.5)*s.k)
def calmshock(s):
    s.noise(vol(s,s.b(.2,.06),s.b(.42,.12)),vv=.6); s.mu+=s.piece(s.n,back(s)*.7*s.D/s.yr,.8); i=s.when(.1,.85); up=s.p(.22); A=(s.lu(.35,1.5) if s.a=='b' else s.lu(.10,.35))*(.6 if up else 1)
    e=s.jump(i,A if up else -A,s.lu(1,s.b(20,9))); s.after(i,s.lu(1.5,6),s.lu(4,60)); s.regimes(s.days(8),s.days(200),lambda: s.g.normal(0,s.b(1.3,.28)),e//s.k)
    if s.p(.35): s.outage(i,s.lu(.25,5))
    if s.p(.5): s.cost(i,s.lu(3,60),s.lu(3,40))
def wild(s):
    s.noise(vol(s,s.b(1.0,.26),s.b(2.0,.5)),vv=1.2); s.regimes(s.days(4),s.days(120),lambda: s.g.normal(.15 if s.a=='b' else .02,s.b(1.8,.45)))
def notrend(s):
    s.noise(vol(s,s.b(.3,.09),s.b(.9,.22))); s.r=_anti(s.r,s.k,s.u(0,.5),s.u(.1,.7),s.u(.15,.9),s.lu(3,10),s.lu(12,45),s.lu(60,250))
def flicker(s):
    s.noise(vol(s)); q=s.lu(.9,2.6) if s.a=='b' else s.lu(.22,.6); T=s.days(s.lu(6,25)); s.regimes(T,T*s.lu(2,8),lambda: s.g.choice([-1,1])*q*s.u(.3,1.4)+.1*q)
def waves(s):
    s.noise(vol(s)); v=np.sqrt(np.mean(s.s**2)); t=np.arange(s.D)
    for _ in range(s.g.integers(2,5)):
        P=s.days(s.lu(28,560)); ph=s.u(0,6.3)+np.cumsum(2*np.pi/P*np.exp(_ar(s.g.standard_normal(s.D),np.exp(-1/P),.45))+s.g.normal(0,.35/P**.5,s.D)); A=v*P**.5*s.lu(.18,.5)*np.exp(_ar(s.g.standard_normal(s.D),np.exp(-1/(1.5*P)),.45)); y=A*(np.sin(ph)+s.u(0,.35)*np.sin(2*ph+1)); d=np.diff(y,prepend=y[0]); s.mu+=np.repeat(d/s.k,s.k)
def rallybear(s):
    s.noise(vol(s)); s.regimes(s.days(60),s.days(300),lambda: back(s),0,int(s.W*.8)); S=s.lu(.5,1.5) if s.a=='b' else s.lu(.12,.34); i=int(s.W*.8)*s.k; T=s.lu(s.days(25),s.days(140))
    while i<s.n:
        n=T*s.lu(.4,2.2); A=s.lu(.12,.5) if s.a=='b' else s.lu(.03,.10); i=s.add(i,s.piece(n*s.k,-A*s.u(.8,1.2)-S*n/s.yr*1.3,.9)); i=s.add(i,s.piece(s.lu(3,s.days(35))*s.k,A,.8,s.u(.5,1.1)))
def cliff(s):
    s.noise(vol(s,s.b(.3,.09),s.b(.75,.19)),vv=.7); S=s.lu(.5,1.8) if s.a=='b' else s.lu(.1,.33); i=s.when(.2,.92); s.add(0,s.piece(i,S*i/s.k/s.yr,s.u(.35,.8),s.u(1.,1.6))); A=s.lu(.4,1.4) if s.a=='b' else s.lu(.1,.28); e=s.jump(i,-A,s.lu(1,3.5),.2); s.after(i,s.lu(.5,3),s.lu(4,40)); d=s.g.choice([-1,0,1],p=[.45,.25,.3])*s.b(.8,.16)*s.lu(.4,1.6); s.regimes(s.days(40),s.days(400),lambda: d+s.g.normal(0,s.b(.4,.08)),e//s.k)
    if s.p(.35): s.outage(i,s.lu(.25,4))
def volflip(s):
    s.noise(vol(s),vv=.6); i=0; f=np.ones(s.n); lo=s.lu(.35,.6); hi=s.lu(1.4,2.8); T=s.lu(4,30)
    while i<s.n: n=int(T*s.lu(.4,2.5)*s.k); f[i:i+n]=s.lu(lo,hi); i+=n
    s.m*=f/np.sqrt(np.mean(f**2)); S=s.lu(.6,1.7) if s.a=='b' else s.lu(.12,.34); s.regimes(s.days(50),s.days(420),lambda: S*s.u(.4,1.4)*(1 if s.p(.62) else -1))
def fund(s):
    s.noise(vol(s)); S=s.b(.8,0); s.regimes(20,350,lambda: s.g.normal(.2,S)); f=np.zeros(s.D); i=0; m=s.lu(.08,.7); neg=s.u(.35,.9)
    while i<s.D: n=int(s.lu(4,260)); f[i:i+n]=-m*s.lu(.3,1.8) if s.p(neg) else s.lu(.03,.6); i+=n
    f=_ew(f,.7)+_ar(s.g.standard_normal(s.D),.6,.08); t=poisson(s,s.lu(.3,2),0)//4
    for j in t: f[j:j+int(s.lu(1,12))]-=s.lu(.3,2.)
    s.fund=np.clip(f,-3,2.)
def thin(s):
    s.noise(vol(s)); s.regimes(s.days(20),s.days(350),lambda: s.g.normal(s.b(.25,.05),s.b(.85,.17))); i=0; T=s.lu(5,80)
    while i<s.n:
        i+=int(s.lu(T,T*8)*s.k); n=s.lu(2,T*3); x=s.lu(2,30); s.cost(i,n*2.5,x); j=min(i+int(n*s.k),s.n); s.w[i:j]*=s.lu(1.2,4); 
        for q in range(s.g.poisson(n/20)): 
            t=int(s.u(i,max(j,i+1))); A=s.lu(.03,.2)*s.b(1,.3); B=A*s.g.choice([-1,1]); s.jump(t,-B,1,.6); s.jump(t+1,B*s.u(.3,1.),1)
        if s.p(.2): s.outage(i,s.lu(.25,3))
def xfail(s):
    s.noise(vol(s)); s.regimes(s.days(30),s.days(400),lambda: s.g.normal(.3,.9)); i=s.when(.08,.92); s.fail=(int(i),float(np.clip(s.lu(.12,1.3),0,1.)))
    if s.p(.75): crashes(s,[max(i-int(s.lu(.25,12)*4),0)],lambda: s.lu(.12,.7),(.5,(.2,1.2),(5,200)),.3,.6)
    s.outage(i-s.g.integers(0,8),s.lu(.5,12)); s.regimes(20,200,lambda: s.g.normal(-.2,.7),i//4)
    if s.p(.5): s.fund=np.clip(s.funding(s.r+s.mu+s.J)-np.where((np.arange(s.D)>i//4-15)&(np.arange(s.D)<i//4+40),s.lu(.1,1.2),0),-3,2)
def squeeze(s):
    x=s.crowd(s.b(s.lu(.35,1.1),s.lu(.2,.6)),s.lu(.003,.02),s.lu(1.2,4.5),s.lu(2.2,6),s.lu(4,16)); s.setr(x,vol(s)); s.mu+=s.piece(s.n,s.b(s.u(-.3,.6),s.u(-.06,.1))*s.D/s.yr,.8)
    for i in np.flatnonzero(np.abs(s.r)>s.b(.12,.05)): 
        if s.p(.25): s.cost(i,s.lu(1,8),s.lu(2,15))
def outages(s):
    s.noise(vol(s)); s.regimes(s.days(25),s.days(350),lambda: s.g.normal(s.b(.25,.05),s.b(.9,.17))); crashes(s,poisson(s,s.lu(.8,3)),lambda: s.lu(.12,.7) if s.a=='b' else s.lu(.035,.17),(.45,(.2,1.1),(3,120)),.85,.6)
    q=s.lu(.004,.04); s.stop|=s.g.random(s.n)<q; big=np.flatnonzero(np.abs(s.r+s.J)>2.2*s.s/s.k**.5)
    for i in big:
        if s.p(.35): s.outage(i,s.lu(.25,3))
def storm(s):
    f=[f for f in(0,1,2,3,4,5,6,7)]; ch=set(s.g.choice(f,size=s.g.integers(3,6),replace=False)); s.noise(vol(s,s.b(.45,.13),s.b(1.4,.36))); S=s.lu(.2,1.1)*s.b(1,.2); s.regimes(s.days(20),s.days(400),lambda: s.g.normal(-.5*S,S))
    i=s.when(.05,.8)
    if 0 in ch: crashes(s,poisson(s,s.lu(.7,2.5)),lambda: s.lu(.2,1.) if s.a=='b' else s.lu(.06,.2),(.3,(.2,.9),(5,150)),.5,.6)
    if 1 in ch: s.stop|=s.g.random(s.n)<s.lu(.01,.08); s.outage(i,s.lu(.5,12))
    if 2 in ch: s.cost(i,s.lu(30,900),s.lu(3,25))
    if 3 in ch: s.fail=(int(np.clip(i+s.g.integers(-20,40),s.W*s.k,s.n-1)),float(s.lu(.1,1.) if s.a=='b' else s.lu(.02,.3)))
    if 4 in ch: s.add(i,s.piece(s.lu(s.days(60),s.days(600))*s.k,-(s.lu(.5,1.8) if s.a=='b' else s.lu(.15,.45)),1.))
    if 5 in ch: s.m*=np.repeat(np.exp(_ar(s.g.standard_normal(s.D),np.exp(-1/s.lu(5,40)),.4)-.08),s.k)
    if 6 in ch and s.a=='b': s.fund=np.clip(_ar(s.g.standard_normal(s.D),.97,.3)-s.lu(.05,.5),-2.5,1.5)
    if 7 in ch: s.r=_anti(s.r,s.k,s.u(0,.6),s.u(.1,.8),s.u(.1,.8),4.,20.,100.)
# gold only
def macro(s,strong=1.):
    """rate cycles set by a central bank (steps, pauses, turns) and a slow dollar; gold moves against both, with a link that drifts"""
    g=s.g; D=s.D; cb=np.zeros(D); i=-int(s.u(0,200)); sg=g.choice([-1,1])
    while i<D:
        n=int(s.lu(100,650)); q=s.lu(.004,.025)*sg; a,b=max(i,0),min(i+n,D); 
        if b>a: cb[a:b]=q/252
        i+=n+int(s.lu(20,350)); sg=-sg if s.p(.75) else sg
    y=np.cumsum(cb)+_ar(g.standard_normal(D),np.exp(-1/150),.004); lead=int(s.lu(5,90)); real_=np.r_[cb[lead:],np.full(lead,cb[-1])]; dol=np.zeros(D); i=0
    while i<D: n=int(s.lu(60,700)); dol[i:i+n]=g.normal(0,.085)/252; i+=n
    be=s.lu(4,13)*strong*np.exp(_ar(g.standard_normal(D),np.exp(-1/300),.35)); s.mu+=-be*real_*.9-s.lu(.5,1.5)*dol+s.u(-.03,.07)/252; b0=s.lu(.004,.08); s.ir=np.clip(b0+y-min(0,y.min())*s.u(0,1),0,.16)
def ratedriven(s): s.noise(vol(s,.09,.19)); macro(s,strong=1.3)
def genbear(s): s.noise(vol(s,.08,.17)); s.mu-=s.piece(s.n,s.lu(.03,.10)*s.D/s.yr,.7); s.regimes(15,150,lambda: s.g.normal(0,s.lu(.05,.2))); s.ir=np.clip(s.lu(.03,.11)+_ar(s.g.standard_normal(s.D),np.exp(-1/300),.012),0,None)
def liquidity(s):
    """rise or calm, then a dash for cash of one to six weeks takes gold down with everything, often won back and more"""
    s.noise(vol(s)); s.regimes(60,400,lambda: s.g.normal(.08,.1))
    for i in poisson(s,s.lu(.35,1.2)):
        A=s.lu(.08,.3); n=s.lu(5,32); e=s.add(i,s.piece(n,-A,1.,s.u(.8,2.))); s.after(i,s.lu(.6,2.6),s.lu(8,50)); s.cost(i,n*2.5,s.lu(2,10))
        if s.p(.3): s.jump(i+int(s.u(0,n)),-A*s.u(.2,.5),s.lu(1,3))
        if s.p(.72): s.add(e+int(s.lu(1,15)),s.piece(s.lu(10,220),A*s.u(.7,2.),.9,s.u(.5,1.1)))
def hazard(s): thin(s) if s.p(.5) else outages(s)

# ---------- ordinary families ----------
def _mu(q,y): return float(np.mean((_B[q+'_z'].reshape(len(_B[q+'_v']),-1).sum(1)*np.exp(_B[q+'_v'])).astype(float))*y)
MUB,MUG=_mu('btc',365.),_mu('GC_F',252.)   # real log drift a year of the two banks (about .63 and .10)
def _ord(s,a,b,kind='own',match=10,shr=None,sep=False):
    g=s.g; z,u,v=s.src(kind); ix=s.blocks(z,v,a,b,match); real=s.b(MUB,MUG); sh=shr if shr is not None else s.u(.35,.65); k=s.k; T0=s.b(.68,.172)
    if kind=='own':
        if sep: jx=s.blocks(z,v,200,900,4); f=_feed(z[ix].ravel()*1.,k,.35,8.,40.); f/=np.sqrt(np.mean(f**2)); sg=np.repeat(np.exp(v[jx]),k)*f
        else: sg=np.repeat(np.exp(v[ix]),k)
        s.r=z[ix].ravel()*sg-(1-sh)*real/s.yr/k
    else:
        lv=v[ix]-np.log(np.mean(np.exp(2*v)))/2; sg=np.repeat(np.exp(lv)*T0/s.yr**.5*s.lu(.85,1.1),k); Z=z[ix]-z.mean(0); Z=-Z if s.flip and s.p(.5) else Z; s.r=Z.ravel()*sg+sh*real/s.yr/k
    q=s.lu(.88,1.08); s.r*=q; s.s=sg*q; s.w=u[ix].ravel()*sg*q
def o_long(s): _ord(s,250,900,match=3)
def o_mid(s): _ord(s,50,250)
def o_short(s): _ord(s,10,50,match=25)
def o_sep(s): _ord(s,60,240,sep=True)
def o_model(s):
    s.noise(vol(s,s.b(.5,.14),s.b(.8,.19)),'lm'); S=s.b(MUB,MUG)*s.u(.35,.65); s.mu+=S/s.yr/s.k; q=s.b(1.,.13); s.regimes(s.days(40),s.days(420),lambda: s.g.normal(0,q))
def o_alien(s): _ord(s,120,700,'alien',4)

F={}
for i,f in enumerate([rise,creep,longfall,slide,flat,fakeouts,crash,vee,cycles,calmshock,wild,notrend,flicker,waves,rallybear,cliff,volflip,fund,thin,xfail,squeeze,outages,storm]): F['b_%02d'%(i+1)]=f
def melt(s): rise(s); crashes(s,poisson(s,s.lu(1.,3)),lambda: s.lu(.12,.5),(.8,(.6,1.3),(2,60)),.2,.2)
F['b_24']=melt
for i,f in enumerate([rise,ratedriven,longfall,genbear,flat,fakeouts,liquidity,vee,cycles,calmshock,wild,notrend,flicker,waves,rallybear,cliff,volflip,hazard,squeeze,storm]): F['g_%02d'%(i+1)]=f
for a in 'bg':
    for i,f in enumerate([o_long,o_mid,o_short,o_sep,o_model,o_alien]): F['%s_o%d'%(a,i+1)]=f
WORLDS=sorted(F)
def make(world,h):
    s=M(world,h); F[world](s); return s.build()
