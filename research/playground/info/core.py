"""Breakout worlds, MINT's book with an F1 switch, exact Bayes filter. Paper research; real data cut at 30 June 2025 by eng.world()."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/academy')
import base,eng,numpy as np,pandas as pd
from numba import njit
base.calendar(base.RD); R=base.REAL; assert base.RD[-1]<pd.Timestamp('2025-07-01')
PB=1640; HF=1440; DAY=4                                    # prefix bars (410 days) up to and including the decision bar; future bars
S_T=np.array([.10,.18,.30]); SREV,SDEC=-.35,-.08; FM=np.array([.40,.35,.25]); LEV=np.array([.6,1.,1.6])
# ---- MINT's book on one 24-hour grid; f1=0 is base.book with ma, ev on
@njit(cache=True)
def bk(p,s,v,m,f1,brake,ma,band,wait):
    n=len(p); H=np.zeros(n); e=k=1.; h=0.; pfb=pfl=1.; on=0
    for i in range(n):
        if i: e*=1+h*(p[i]/p[i-1]-1); k=max(k,e)
        fb=.5 if e<(1-brake)*k else 1.; fl=.5 if (ma and m[i]==m[i] and p[i]<m[i]) else 1.
        on=on+1 if s[i]>0 else 0
        w=0. if not(s[i]>0 and v[i]==v[i] and on>wait) else min(min(.4/(v[i]*365**.5),1.)*fb*fl,.85)
        if f1>0 and w>0: w*=min(1.,s[i]/(f1*v[i]*30**.5))
        go=abs(w-h)>band or (w==0 and h>0) or (ma and fl!=pfl and w!=h)
        if w>0 and (h==0 or fb!=pfb): go=True
        if go: h=w
        pfb,pfl=fb,fl; H[i]=h
    return H
def roll(q,n): c=np.r_[0,np.cumsum(q)]; o=np.full(len(q),np.nan); o[n-1:]=(c[n:]-c[:-n])/n; return o
def mint(p,f1=0.,brake=.15,ma=True,band=.2,wait=0):
    """four books on 6-hour prices; holding decided at bar i, earned from i to i+1; also the day swing and the turnover of each bar"""
    n=len(p); W=np.zeros(n); V=np.full(n,np.nan); TO=np.zeros(n)
    for h in range(4):
        q=p[h::4]; v=eng.evol(q); s=np.zeros(len(q)); s[30:]=q[30:]/q[:-30]-1; H=bk(q,s,v,roll(q,200),f1,brake,ma,band,wait)
        W+=np.repeat(np.r_[0.,H],4)[4-h:][:n]/4; V[h::4]=v
        d=np.abs(np.diff(np.r_[0.,H])); TO[h::4]+=d/4
    return W,pd.Series(V).ffill().values,TO
def sig(p): s=np.zeros(len(p),bool); s[120:]=p[120:]>p[:-120]; return s
def switches(p,lo,hi): s=sig(p); c=np.r_[0,np.cumsum(s)]; i=np.arange(lo,hi); return i[(s[i])&(c[i]-c[i-4]==0)]
# ---- prefixes
P6=R.p[::6]; H6=np.r_[P6[0],np.maximum.reduceat(R.H,np.arange(0,len(R.H),6))]; L6=np.r_[P6[0],np.minimum.reduceat(R.L,np.arange(0,len(R.L),6))]; F6=np.r_[0,np.repeat(R.fund,4)]
SW=switches(P6,PB,len(P6)-1)
def ar(rng,n,phi): 
    from scipy.signal import lfilter
    return lfilter([(1-phi*phi)**.5],[1,-phi],np.r_[rng.standard_normal()/(1-phi*phi)**.5,rng.standard_normal(n-1)])
def fake(rng):
    while 1:
        n=PB+800; day=rng.uniform(.018,.05); sg=day/2*np.exp(.35*ar(rng,n,.997)+.3*ar(rng,n,.93)); z=rng.standard_t(4,n)/2**.5; mu=np.zeros(n); i=0
        while i<n: d=int(4*np.exp(rng.uniform(np.log(2),np.log(300)))); mu[i:i+d]=rng.choice([-1,0,1])*rng.uniform(.03,.3)*day/4; i+=d
        r=np.clip(mu+sg*z,-.35,.5); p=np.r_[1.,np.cumprod(1+r)]*100; j=switches(p,PB,n)
        if len(j):
            i=rng.choice(j); a=i-PB+1; e=np.abs(rng.standard_normal((2,PB)))*sg[a:i+1]*.4; q=p[a:i+1]; o=p[a-1:i] if a else np.r_[q[0],q[:-1]]
            return q,np.maximum(q,o)*(1+e[0]),np.minimum(q,o)*(1-np.minimum(e[1],.5)),np.full(PB,rng.uniform(0,.2))
def prefix(rng,real):
    if not real: return fake(rng)
    i=rng.choice(SW); s=slice(i-PB+1,i+1); return P6[s],H6[s],L6[s],F6[s]
# ---- worlds: law of the phase length on the 6-hour grid, four kinds: trend, reversal, decline, sideways
G_=np.arange(1,1201)
def law(w,k):
    if w in'EHK': w,k='ABC'['EHK'.index(w)],0
    if w in'AD': f=np.exp(-G_/(4*[80 if w=='A' else 20,10,70,70][k]))
    elif w=='B': lo,hi=[(15,300),(3,30),(20,250),(20,250)][k]; f=np.where((G_>=4*lo)&(G_<=4*hi),1./G_,0)
    else:
        a,b=[(30,150),(4,15),(25,110),(25,110)][k]; f=sum(np.exp(-.5*((np.log(G_/4)-np.log(c))/.35)**2)/G_/c**0 for c in(a,b))
    return f/f.sum()
NU=dict(E=0.,H=5.,K=2.7,D=0.,A=0.,B=5.,C=2.7,N=0.); SL=dict(E=(0.,1.),H=(0.,1.),K=(0.,1.),D=(0.,1.),A=(0.,1.),B=(-.25,1/40),C=(0.,1.))            # slump drift and its chance of ending a bar
def fair(w,p):
    """scale of the false falls that makes the expected move after the breakout zero"""
    D=[law(w,k)@G_/4 for k in range(4)]; up=S_T.mean()*D[0]+(SL[w][0]/SL[w][1]/4); return p/(1-p)*up/-(FM[0]*SREV*D[1]+FM[1]*SDEC*D[2])
def future(rng,w,k,c,v0):
    """returns, true 6-hour swing, drift, phase length"""
    n=HF; pv=np.full(n,v0/2)
    if w in'BCHK': a=ar(rng,n+1,.997); pv=v0/2*np.exp(.30*(a[1:]-a[0])+.25*ar(rng,n,.93)-.05)
    nu=NU[w]; z=rng.standard_normal(n) if nu==0 else rng.standard_t(nu,n)*((nu-2)/nu)**.5
    if w=='N': return np.maximum(pv*z,-.6),pv,np.zeros(n),360
    d=rng.choice(G_,p=law(w,k)); l=rng.integers(3); s=[S_T[l],SREV*c*LEV[l],SDEC*c*LEV[l],0.][k]; s=s if k in(0,3) else s/LEV.mean()
    mu=np.zeros(n); mu[:d]=s*v0/4
    if k==0 and SL[w][0]: mu[d:d+rng.geometric(SL[w][1])]=SL[w][0]*v0/4
    return np.maximum(mu+pv*z,-.6),pv,mu,d
# ---- exact filter: joint weight of (kind, strength) still running, slump, over
def spec(w,c,nu=None):
    ph=np.array([law(w,k) for k in range(4)]); sv=np.c_[np.ones(4),1-np.cumsum(ph,1)]; hz=np.where(sv[:,:-1]>1e-12,ph/np.maximum(sv[:,:-1],1e-12),1.); hz=np.c_[hz,np.ones((4,HF-1200))]
    kd=np.array([0,0,0,1,1,1,2,2,2,3]); dr=np.r_[S_T,SREV*c*LEV/LEV.mean(),SDEC*c*LEV/LEV.mean(),0.]; pr=np.r_[np.ones(3)/3,np.repeat(FM[:2],3)/3,FM[2]]
    return kd,dr,pr,np.clip(hz,0,1),(NU[w] if nu is None else nu),SL[w][0],SL[w][1]
@njit(cache=True)
def filt(r,sg,v0,kd,dr,pr,hz,nu,sl,sq):
    """after each bar t: share of the trend class in the evidence (50/50 start) and the class drifts, in day swings a day. Row t = known after bar t-1"""
    n=len(r); K=len(kd); a=pr.copy(); U=0.; E=np.zeros(2); o=np.zeros((n+1,4)); 
    for t in range(n+1):
        LG=LF=mG=mF=0.
        for k in range(K):
            if kd[k]==0: LG+=a[k]; mG+=a[k]*dr[k]
            else: LF+=a[k]; mF+=a[k]*dr[k]
        LG+=U+E[0]; mG+=U*sl; LF+=E[1]; T=LG+LF; o[t,0]=LG/T; o[t,1]=mG/T; o[t,2]=mF/T; o[t,3]=LF/T
        if t==n: break
        x=r[t]/sg[t]; x=min(max(x,-8.),8.) if nu==0 else x; q=v0/4/sg[t]; S=0.
        l0=np.exp(-.5*x*x) if nu==0 else (1+x*x/(nu-2))**(-(nu+1)/2)
        y=x-sl*q; lU=np.exp(-.5*y*y) if nu==0 else (1+y*y/(nu-2))**(-(nu+1)/2)
        U*=lU; E*=l0
        for k in range(K):
            y=x-dr[k]*q; a[k]*=np.exp(-.5*y*y) if nu==0 else (1+y*y/(nu-2))**(-(nu+1)/2)
            z=a[k]*hz[kd[k],t]; a[k]-=z
            if kd[k]==0 and sl!=0: U+=z
            else: E[0 if kd[k]==0 else 1]+=z
        if sl!=0: z=U*sq; U-=z; E[0]+=z
        S=a.sum()+U+E.sum(); a/=S; U/=S; E/=S
    return o
@njit(cache=True)
def policy(o,b,r,v,w,e,cost,band):
    """w = weight of the trend class; hold when weighted drift > e, leave when < -e. Returns pnl in points of the account by bar"""
    n=len(r); y=np.zeros(n); h=0.; on=False
    for t in range(n):
        d=(w*o[t,1]+(1-w)*o[t,2])/(w*o[t,0]+(1-w)*o[t,3]+1e-300); on=(d>-e) if on else (d>e)
        x=b[t] if on else 0.
        if (x==0)!=(h==0) or abs(x-h)>band: y[t]-=cost*abs(x-h)*(.0008+.02*v[t])*50; h=x
        y[t]+=50*h*r[t]
    return y
