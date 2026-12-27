"""Shared base. Loads the laboratory's generators with a chosen history length (AC_N3, default 1092 days) and MINT's engine with
switchable corrections. With every switch off it equals round4/final (test_base.py). Paper research; real data cut at 30 June 2025."""
import os,sys,inspect,types; sys.dont_write_bytecode=True
R0='/home/user/mint/research/'; N3_=int(os.environ.get('AC_N3','1092')); assert N3_%7==0
LAB=R0+'engineer/lab/'
if N3_==1092: sys.path.insert(0,LAB); import gen
else:
    s=open(LAB+'gen.py').read(); k='WU,N3,PRE=420,1092,308'; assert s.count(k)==1; d=f'/tmp/w/gen{N3_}_{os.getpid()}'; os.makedirs(d,exist_ok=True); open(d+'/gen.py','w').write(s.replace(k,f'WU,N3,PRE=420,{N3_},308')); sys.path.insert(0,LAB); sys.path.insert(0,d); import gen
import numpy as np,pandas as pd,eng,cand
from numba import njit
from types import SimpleNamespace as NS
from gen import W0,LT,DT,N3,S0,PRE,CAL,REAL,RD,finish
def calendar(days):
    for m in(eng,cand): m.DAYS=days; m.ND=len(days); m.D0=days[0]
# ------------------------------------------------ books with switches
OPT=dict(brake=.15,D=0,T=0,E=0,L1=0,L2=0,flat=0.); OK=list(OPT)      # D 0 step,1 in proportion,2 slow release; T 1 = 200-day rule in proportion; E = no-flicker zone in day swings; flat = fixed size instead of size by swing
@njit(cache=True)
def factors(e,k,p,m,st,D,Tm,brake):
    """brake factor, 200-day factor; st[0] slow-release state"""
    dd=1-e/k
    if D==1: fb=min(max(1-.5*(dd-.10)/.10,.5),1.) if brake<1 else 1.
    elif D==2:
        if dd>brake: st[0]=1.
        elif dd<.10: st[0]=0.
        fb=.5 if st[0]>0 else 1.
    else: fb=.5 if e<(1-brake)*k else 1.
    fl=1.
    if m==m and p<m: fl=1-.5*min((m-p)/(.2*m),1.) if Tm==1 else .5
    return fb,fl
@njit(cache=True)
def book(p,s,v,m,tgt,ppy,ma,ev,lag,O):
    """as eng.book (p prices, s 30-day move or signal, v day swing, m 200-day average or nan) plus the switches"""
    brake,D,Tm,Ez,L1,L2,flat=O; n=len(p); H=np.zeros(n); B=np.zeros(n); es=np.zeros(n); e=k=1.; h=held=0.; pfb=pfl=1.; sig=False; st=np.zeros(1); short=0; t0=0; e0=1.; f2=1.; on=False; run=0
    for i in range(n):
        if i: e*=1+(held if lag else h)*(p[i]/p[i-1]-1); k=max(k,e)
        es[i]=e; fb,fl=factors(e,k,p[i],m[i] if ma else np.nan,st,D,Tm,brake); new=h
        if Ez>0 and v[i]==v[i]: sig=True if s[i]>Ez*v[i] else False if s[i]<-Ez*v[i] else sig
        else: sig=s[i]>0
        run=run+1 if sig else 0
        if Tm==2 and run>30: fl=1.
        f1=.5 if L1>0 and i>=365 and e<es[i-365] else 1.
        if L2>0:
            if sig and not on: f2=.5 if short>=2 else 1.; t0=i; e0=e
            if on and not sig: short=short+1 if (e<e0 and i-t0<15) else 0
        on=sig
        w=0. if not(sig and v[i]==v[i]) else min((flat if flat>0 else min(tgt/(v[i]*ppy**.5),1.))*fb*fl*f1*f2,.85)
        cb=(abs(fb-pfb)>.1) if D==1 else fb!=pfb; cl=(abs(fl-pfl)>.1) if Tm==1 else fl!=pfl
        go=abs(w-h)>.2 or (w==0 and h>0) or (ma and cl and w!=h)
        if ev and w>0 and (h==0 or cb): go=True
        if go: h=w
        if D!=1 or go: pfb=fb
        if Tm!=1 or go: pfl=fl
        held=new; H[i]=held if lag else h; B[i]=fb<1
    return H,B
def roll(q,n): c=np.r_[0,np.cumsum(q)]; o=np.full(len(q),np.nan); o[n-1:]=(c[n:]-c[:-n])/n; return o
@njit(cache=True)
def evolh(p24,rv,LAM):
    o=np.full(len(rv),np.nan); v=np.nan
    for i in range(1,len(rv)): v=rv[i] if v!=v else LAM*v+(1-LAM)*rv[i]; o[i]=np.sqrt(v)
    return o
def btc(M,ma=True,ev=True,hourly=False,always=False,look=30,slow=200,tgt=.4,**o):
    O=tuple(float((OPT|o)[k]) for k in OK); p=M.p[::6][:-1]; n=len(p); W=np.zeros((4,n)); V=np.zeros(n)
    if hourly: x=np.r_[0,np.diff(np.log(M.p))]; c=np.cumsum(x*x)
    for h in range(4):
        q=p[h::4]; v=eng.evol(q)
        if hourly: j=6*h+24*np.arange(len(q)); rv=np.r_[0,np.diff(c[j])]; vv=evolh(q,rv,eng.LAM)
        else: vv=v
        s=np.zeros(len(q)); s[look:]=1. if always else q[look:]/q[:-look]-1; o_=book(q,s,vv,roll(q,slow),tgt,365.,ma,ev,False,O)[0]; W[h]=np.repeat(np.r_[0.,o_],4)[4-h:][:n]; V[h::4]=np.nan_to_num(v,nan=.04)
    return W.mean(0),V
def goldpart(M,ev=True,**o):
    O=tuple(float((OPT|{k:o[k] for k in o if k in('brake','D')})[k]) for k in OK); g=M.g; D=eng.DAYS; c=g.reindex(pd.date_range(g.index[0],D[-1])).ffill(); cv=c.values; a=roll(cv,50); b=roll(cv,200); s=np.where(a>b,1.,0.)[(g.index-g.index[0]).days]; v=eng.evol(g.values); A=g.index>=D[0]; H=book(g.values[A],s[A],v[A],np.full(A.sum(),np.nan),.12,252.,False,ev,True,O)[0]
    off=(D[0]-g.index[0]).days; di=(g.index-g.index[0]).days.values; ix=np.searchsorted(di,off+np.arange(len(D)),'right')-1; HH=np.r_[np.zeros((~A).sum()),H]; fee=np.exp(.004/365*np.arange(len(D))); return HH[ix],v[ix],cv[off:off+len(D)]*fee,np.isin(off+np.arange(len(D)),di)
def inputs(M,ma=True,ev=True,nob=False,nog=False,hourly=False,G=None,always=False,**o):
    wb,vb=btc(M,ma,ev,hourly,always,**o); wg,vg,pg,ses=G if G is not None else goldpart(M,ev,**o)
    return NS(wb=wb*0 if nob else wb,vb=vb,wg=wg*0 if nog else wg,vg=np.nan_to_num(vg,nan=.01),pg=pg,ses=ses)
# ------------------------------------------------ the hourly ledger with coins and crash dollars by day, reopening rule
def _build():
    t=inspect.getsource(eng._v2.py_func).replace('@njit(cache=True)\n','').replace('def _v2(','def L2(').replace('glow,a):','glow,a,aSd,crd,refill):')
    for a,b,c in((' closed=True; fix=i+1',' closed=True; due=i+int(delay) if refill else due; fix=due+1 if refill else i+1; nope=fix if refill else nope; wait=True if refill else wait',1),('if live and (h%6==0 or i==fix):','if live and (h%6==0 or i==fix) and i>=nope:',1),('dlow=1.; sc=0.; E0=1.','dlow=1.; sc=0.; E0=1.; nope=-1',1),('aS if live','aSd[d] if live',2),('min(crash*E,','min(crd[d]*E,',1)):
        assert t.count(a)==c,(a,t.count(a)); t=t.replace(a,b)
    d=dict(np=np); exec(t,d); return njit(d['L2'])
L2=_build()
def ledger(M,I,S=None,cr=None,refill=False,coins=.375,**kw):
    a=eng.P0|kw|dict(S=coins); n=len(I.pg); sd=np.full(n+1,a['S']*a['k']) if S is None else np.r_[S,S[-1]]*a['k']; cd=np.full(n+1,a['crash']) if cr is None else np.r_[cr,cr[-1]]; a['S']=sd[0]/a['k']; a['crash']=max(cd.max(),0)
    return L2(M.p,M.H,M.L,I.wb,I.vb,I.wg,I.pg,I.ses,M.ir,M.fund,M.kd,M.km,M.sh,M.glow,tuple(float(a[x]) for x in eng.KEYS),sd,cd,refill)
# ------------------------------------------------ New York ledger of CORE with the same switches
@njit(cache=True)
def _ny(dv,f,m,v,vs,wg,pg,ses,ir,ma,ev,mult,O):
    brake,D,Tm,Ez,L1,L2_,flat=O; n=len(f); o=np.zeros(n); W=np.zeros(n); Gz=np.zeros(n); es=np.ones(n); E=1.; b=g=h=0.; e=k=1.; pfb=pfl=1.; sig=on=False; st=np.zeros(1); short=0; run=0; lastoff=0; t0=0; e0_=1.; f2=1.; lg=0.
    for i in range(n):
        e0=E
        if i: rb=f[i]/f[i-1]-1; rg=pg[i]/pg[i-1]-1; W[i]=b/E; Gz[i]=g/E; E+=b*rb+g*rg+(E-b-g)*ir[i]-(b*.0025+g*.001)*mult/365; b*=1+rb; g*=1+rg; e*=1+h*rb; k=max(k,e)
        es[i]=e
        if ses[i] and i>=30:
            fb,fl=factors(e,k,dv[i],m[i] if ma else np.nan,st,D,Tm,brake); x=dv[i]/dv[i-30]-1
            if Ez>0: sig=True if x>Ez*v[i] else False if x<-Ez*v[i] else sig
            else: sig=dv[i]>dv[i-30]
            if not sig: lastoff=i
            run=run+1 if sig else 0
            if Tm==2 and i-lastoff>30: fl=1.
            f1=.5 if L1>0 and i>=365 and e<es[i-365] else 1.
            if L2_>0:
                if sig and not on: f2=.5 if short>=2 else 1.; t0=i; e0_=e
                if on and not sig: short=short+1 if (e<e0_ and i-t0<15) else 0
            on=sig; w=0. if not sig else min((flat if flat>0 else min(.4/(vs[i]*365**.5),1.))*fb*fl*f1*f2,.85)
            cb=(abs(fb-pfb)>.1) if D==1 else fb!=pfb; cl=(abs(fl-pfl)>.1) if Tm==1 else fl!=pfl
            new=abs(w-h)>.2 or (w==0 and h>0) or (ma and cl and w!=h) or (ev and w>0 and (h==0 or cb))
            if new: h=w
            if D!=1 or new: pfb=fb
            if Tm!=1 or new: pfl=fl
            t=.5*h*E-b
            if new or abs(t)>.02*E: E-=abs(t)*(.0008+.02*v[i])*mult; b+=t
            t=.5*wg[i]*E-g
            if wg[i]!=lg or abs(t)>.02*E: E-=abs(t)*.0005*mult; g+=t; lg=wg[i]
        o[i]=E/e0-1
    return o,W,Gz
_UTC={}
def nyix(n):
    k=(eng.DAYS[0],n)
    if k not in _UTC:
        t=pd.date_range(eng.DAYS[0],periods=n,freq='h',tz='UTC').tz_convert('America/New_York').tz_localize(None); out=[]
        for h in(15,16,22):
            j=np.flatnonzero(t.hour==h); s=pd.Series(j,t[j].normalize()); s=s[~s.index.duplicated()].reindex(eng.DAYS).ffill().bfill().astype(int); out.append(s.values)
        _UTC[k]=out
    return _UTC[k]
def core(M,I,ma=True,ev=False,mult=1.,hourly=False,bad=None,res=.2,cr=None,full=False,**o):
    a,b,b2=nyix(len(M.p)); d,f=M.p[a],M.p[b] if bad is None else np.where(bad,M.p[b2],M.p[b]); v=np.nan_to_num(eng.evol(d),nan=.04); vs=v
    if hourly: x=np.r_[0,np.diff(np.log(M.p))]; c=np.cumsum(x*x); vs=np.nan_to_num(evolh(d,np.r_[0,np.diff(c[a])],eng.LAM),nan=.04)
    r,W,G=_ny(d,f,roll(d,200),v,vs,I.wg,I.pg,I.ses,M.ir,ma,ev,mult,tuple(float((OPT|o)[k]) for k in OK))
    c=.1 if cr is None else cr; y=.6*r+res*M.res+(.2-res)*M.ir+.1*M.ir+c*M.kd+(.1-c)*M.ir; return (y,W,G) if full else y
def cagr(x): return 100*np.expm1(np.log1p(np.asarray(x,'f8')).mean(-1)*365)
fall=eng.fall
def scaled(x,f,s): return f+s*(x-f)-max(s-1,0)*.015/365
calendar(CAL)
