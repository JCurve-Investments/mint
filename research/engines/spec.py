"""ENGINES-1: specialists and ledger for ONE asset. World = dict(p: prices per bar (len B+1), lo: lowest price inside bar / price at its start, ir, fund: a year, per day, hurt: cost factor per bar, stop: bool per bar = no order possible, fail: None or (bar, share lost), S0: first counted day, asset: 'btc' or 'gold')
btc: 4 bars a day, 365 days; gold: 1 bar a session, 252 sessions."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
from numba import njit
PPD=dict(btc=4,gold=1); YR=dict(btc=365.,gold=252.); TGT=dict(btc=.40,gold=.12); FEE=dict(btc=(.0008,.02),gold=(.0005,.0)) # cost of one unit traded: a + b * daily swing
LAM=.5**(1/20)
@njit(cache=True)
def evol(p):
    o=np.full(len(p),np.nan); v=np.nan
    for i in range(1,len(p)): r=p[i]/p[i-1]-1; v=r*r if v!=v else LAM*v+(1-LAM)*r*r; o[i]=np.sqrt(v)
    return o
@njit(cache=True)
def mean(x,n):
    o=np.full(len(x),np.nan); s=0.
    for i in range(len(x)):
        s+=x[i]
        if i>=n: s-=x[i-n]
        if i>=n-1: o[i]=s/n
    return o
@njit(cache=True)
def book(p,f,w0,lo,brake):
    """f: wanted share of full size (-1..1); size by swing w0; half under the 200-day line for longs (above it for shorts), half while the book's own profit is 15% under its high"""
    n=len(p); H=np.zeros(n); e=k=1.; h=0.; pb=pl=False
    for i in range(n):
        if i: e*=1+h*(p[i]/p[i-1]-1); k=max(k,e)
        b=e<(1-brake)*k; l=(lo[i]==1 and f[i]>0) or (lo[i]==2 and f[i]<0); w=0.
        if f[i]!=0 and w0[i]==w0[i]: w=max(min(w0[i]*f[i]*(.5 if b else 1.)*(.5 if l else 1.),.85),-.85)
        if abs(w-h)>.2 or (w==0 and h!=0) or (w!=0 and (h==0 or w*h<0 or b!=pb or l!=pl)): h=w
        pb=b; pl=l; H[i]=h
    return H
def mv(q,v,L): y=np.zeros(len(q)); y[L:]=(q[L:]/q[:-L]-1)/(v[L:]*L**.5); return np.nan_to_num(y)
soft=lambda y: np.where(y>0,(1+np.clip(y,0,1))/2,0.)
@njit(cache=True)
def donch(q,a,b):
    o=np.zeros(len(q)); s=0.
    for i in range(a,len(q)):
        if q[i]>=q[i-a:i].max(): s=1.
        elif q[i]<=q[i-b:i].min(): s=0.
        o[i]=s
    return o
@njit(cache=True)
def dip(q,m200,k,x):
    """buy after a fall of k of a five-day swing in a long rise, sell above the five-day mean or after 10 days"""
    o=np.zeros(len(q)); s=0.; t=0
    for i in range(6,len(q)):
        if s==0 and m200[i]==m200[i] and q[i]>m200[i] and k[i]<-x: s=1.; t=i
        elif s>0 and (q[i]>q[i-4:i+1].mean() or i-t>=10): s=0.
        o[i]=s
    return o
@njit(cache=True)
def rng(z,er,x):
    """fade the edges of the 20-day band while the market goes nowhere"""
    o=np.zeros(len(z)); s=0.
    for i in range(len(z)):
        if s==0 and er[i]<x: s=-1. if z[i]>2 else (1. if z[i]<-2 else 0.)
        elif s!=0 and (s*z[i]>0 or abs(z[i])>3.5): s=0.
        o[i]=s
    return o
@njit(cache=True)
def recov(q,v,U):
    """after a deep fall (3 sixty-day swings under the year's high) buy the first rise of 1.5 twenty-day swings from the low; out at a new low or after 120 days"""
    o=np.zeros(len(q)); s=0.; t=0; lo=q[0]; ent=0.
    for i in range(1,len(q)):
        hi=q[max(0,i-U):i+1].max()
        if v[i]!=v[i]: continue
        deep=np.log(q[i]/hi)<-3*v[i]*60**.5*.6
        if s==0:
            lo=min(lo,q[i]) if deep or np.log(lo/hi)<-3*v[i]*60**.5*.6 else q[i]
            if np.log(lo/hi)<-3*v[i]*60**.5*.6 and np.log(q[i]/lo)>1.5*v[i]*20**.5: s=1.; t=i; ent=lo
        elif q[i]<ent or i-t>=120: s=0.; lo=q[i]
        o[i]=s
    return o
@njit(cache=True)
def burst(q,v,vm,a):
    """after a calm spell follow a ten-day break, either side, for 20 days"""
    o=np.zeros(len(q)); s=0.; t=0; c=-99
    for i in range(a,len(q)):
        if v[i]<.7*vm[i]: c=i
        if s==0 and i-c<=10:
            if q[i]>=q[i-a:i].max(): s=1.; t=i
            elif q[i]<=q[i-a:i].min(): s=-1.; t=i
        elif s!=0 and i-t>=20: s=0.
        o[i]=s
    return o
LONG=('E1','hold','fast','slow','breakout','dips','recovery'); NAMES=['cash','E1','hold','fast','slow','breakout','short','longshort','fade','dips','range','recovery','burst','crash','funding']
def signals(q,asset):
    v=evol(q); vv=np.fmax(v,1e-5); d=1. if asset=='btc' else 252/365; r=lambda n:max(2,int(round(n*d))); m=mean(q,r(200)); y=lambda L:mv(q,vv,r(L)); ml=np.mean
    lo=np.where(m==m,np.where(q<m,1,2),0); no=0*lo; S={}
    if asset=='btc': S['E1']=[(soft(y(L)),lo) for L in(20,25,30,35,40)]; S['short']=[(-soft(-y(L)),lo) for L in(20,25,30,35,40)]
    else:
        a=mean(q,r(50)); b=mean(q,r(200)); S['E1']=[(np.where(a>b,1.,0.),no)]; S['short']=[(np.where(a<b,-1.,0.),no)]
    S['longshort']=[(a+b,l) for (a,l),(b,_) in zip(S['E1'],S['short'])]
    S['hold']=[(np.ones(len(q)),no)]; S['fast']=[(soft(y(L)),no) for L in(5,8,12)]; S['slow']=[(soft(y(L)),no) for L in(100,150,200)]
    S['breakout']=[(donch(q,r(a),r(b)),no) for a,b in((20,10),(40,20),(55,20))]
    z5=y(5 if asset=='btc' else 7); S['fade']=[(np.where(abs(z5)>1,-np.clip(z5/2,-1,1),0.),no)]
    S['dips']=[(dip(q,m,z5,x),no) for x in(.8,1.2)]
    s20=pd.Series(q).rolling(20); z=np.nan_to_num(((q-s20.mean())/s20.std()).values); c=np.abs(np.diff(q,prepend=q[0])); er=np.ones(len(q)); er[40:]=np.abs(q[40:]-q[:-40])/np.maximum(pd.Series(c).rolling(40).sum().values[40:],1e-9)
    S['range']=[(rng(z,er,.25),no)]; S['recovery']=[(recov(q,vv,int(YR[asset])),no)]; vm=pd.Series(v).rolling(int(YR[asset]),min_periods=60).median().fillna(1e9).values; S['burst']=[(burst(q,vv,vm,10),no)]
    return S,v
def weights(W):
    """name -> target weight per bar, decided at the bar's opening price"""
    a=W['asset']; k=PPD[a]; p=W['p'][:-1]; n=len(p); O={}; V=np.full(n,np.nan)
    for h in range(k):
        q=p[h::k].copy(); S,v=signals(q,a); w0=np.minimum(TGT[a]/(np.fmax(v,1e-5)*YR[a]**.5),1.); V[h::k]=v
        for s,L in S.items(): O.setdefault(s,[]).append(np.repeat(np.r_[0.,np.mean([book(q,f,w0,l,.15 if s in('E1','short','longshort') else 9.) for f,l in L],0)],k)[k-h:][:n])
    return {s:np.mean(x,0) for s,x in O.items()},np.nan_to_num(V,nan=.03 if a=='btc' else .01)
@njit(cache=True)
def ledger(p,lo,w,v,ir,fund,hurt,stop,fbar,floss,exl,k,yr,a,b,edge):
    """bar returns after costs. Shorts are contracts: they receive funding and tie up their own size in dollars without interest."""
    n=len(w); o=np.zeros(n); l=np.zeros(n); h=0.
    for i in range(n):
        d=i//k; x=0.
        if not stop[i] and (abs(w[i]-h)>edge or (w[i]==0 and h!=0)): x=-abs(w[i]-h)*(a+b*v[i])*hurt[i]; h=w[i]
        r=p[i+1]/p[i]-1; o[i]=x+h*r+((1-abs(h))*ir[d]+(max(-h,0.)*fund[d]))/(yr*k); l[i]=x+min(h*(lo[i]-1),0.) if h>0 else min(x,o[i])
        if i==fbar: z=floss*(exl*max(h,0.)+max(-h,0.)); o[i]=(1+o[i])*(1-z)-1; l[i]=min(l[i],o[i])
        g=1+o[i]; h=h*(1+r)/g if g>.05 else 0.
    return o,l
def crash(W,V):
    """dollars (10%) behind orders 8% (gold: 3 swings) under the price at the start of a bar; sold a day later"""
    a=W['asset']; k=PPD[a]; p=W['p']; n=len(p)-1; o=np.zeros(n); dep=.08 if a=='btc' else .03; f=1-W['lo']; ir=np.repeat(W['ir'],k)[:n]/(YR[a]*k); o+=ir
    for i in np.flatnonzero((f>dep)&~W['stop']):
        j=min(i+k,n); pay=p[j]/(p[i]*(1-dep))-1-.003*W['hurt'][i]; o[min(j,n-1)]+=.10*max(pay,-.9)
    if W['fail']: o[W['fail'][0]]-=.10*W['fail'][1]
    return o
def funding(W):
    a=W['asset']; k=PPD[a]; n=len(W['p'])-1; f=np.repeat(W['fund'],k)[:n]; ir=np.repeat(W['ir'],k)[:n]; o=(.75*(f-.004)+.25*ir)/(YR[a]*k)
    if W['fail']: o=o.copy(); o[W['fail'][0]]-=.6*W['fail'][1]
    return o
def day(o,k): return np.prod(1+o[:len(o)//k*k].reshape(-1,k),1)-1
def one(W,w,V,edge=.02):
    """any weight path -> daily returns and lowest point inside each day"""
    a=W['asset']; k=PPD[a]; F=W['fail'] or (-1,0.); o,l=ledger(W['p'],W['lo'],w,V,W['ir'],W['fund'],W['hurt'],W['stop'],F[0],F[1],.5,k,YR[a],*FEE[a],edge); D=day(o,k)
    if k>1: c=np.cumprod(1+o.reshape(-1,k),1); c0=np.c_[np.ones(len(c)),c[:,:-1]]; l=np.min(c0*(1+l.reshape(-1,k)),1)-1
    return D,np.minimum(l,D)
def allspecs(W):
    w,V=weights(W); k=PPD[W['asset']]; n=len(W['p'])-1; R={'cash':day(np.repeat(W['ir'],k)[:n]/(YR[W['asset']]*k),k)}
    for s in w: R[s]=one(W,w[s],V)[0]
    R['crash']=day(crash(W,V),k)
    if W['asset']=='btc': R['funding']=day(funding(W),k)
    return R,w,V
def cagr(x,yr): return 100*np.expm1(np.log1p(x).mean()*yr)
def fall(x): e=np.r_[1.,np.cumprod(1+x)]; return 100*float((1-e/np.maximum.accumulate(e)).max())
