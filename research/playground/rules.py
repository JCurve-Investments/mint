"""MINT's engine with the playground's corrections as switches. All off = research/academy (test_rules.py). Paper research, nothing after 30 June 2025."""
import sys; sys.path.insert(0,'/home/user/mint/research/academy')
from run import *
import base
NEW=dict(brake=.15,E=0.,F1=0.,F2=0.,R1=0.,R2=0.,LA=0.); NK=list(NEW)      # F1 strength (in usual 30-day swings) at full size; F2 flips in 90 days; R1 days of the brake's memory; R2 brake reads a book without brake
@njit(cache=True)
def book2(p,s,v,vs,m,tgt,ppy,ma,ev,lag,O):
    """p prices, s 30-day move or signal, v day swing, vs swing used for the size, m 200-day average"""
    brake,Ez,F1,F2,R1,R2,LA=O; ok=False; n=len(p); H=np.zeros(n); es=np.ones((2,n)); e=np.ones(2); k=np.ones(2); h=np.zeros(2); held=np.zeros(2); pb=np.zeros(2); pl=False; pf=1.; sig=was=False; fl=np.zeros(n)
    for i in range(n):
        f2=1.
        if Ez>0 and v[i]==v[i]: sig=True if s[i]>Ez*v[i] else False if s[i]<-Ez*v[i] else sig
        else: sig=s[i]>0
        fl[i]=fl[i-1]+(sig!=was) if i else 0.; was=sig
        if F2>0 and i>90 and fl[i]-fl[i-90]>=F2: f2=.5
        lo=bool(ma and m[i]==m[i] and p[i]<m[i])
        if LA>0: ok=sig and (ok or (v[i]==v[i] and s[i]>=F1*v[i]*30**.5))                    # the doubt is lifted once in a trade
        for c in range(1,-1,-1):                                                          # c=1 the shadow book without brake, c=0 the book
            if c==1 and R2==0: continue
            if i: e[c]*=1+(held[c] if lag else h[c])*(p[i]/p[i-1]-1)
            es[c,i]=e[c]; k[c]=max(k[c],e[c]) if R1==0 else es[c,max(i-int(R1),0):i+1].max(); held[c]=h[c]
            q=1 if R2>0 else 0; b=False if c==1 else e[q]<(1-brake)*k[q]
            w=0.
            if sig and v[i]==v[i]:
                w=min(tgt/(vs[i]*ppy**.5),1.)
                if F1>0 and not ok: w*=min(s[i]/(F1*v[i]*30**.5),1.)
                w=min(w*(.5 if b else 1.)*(.5 if lo else 1.)*f2,.85)
            go=abs(w-h[c])>.2 or (w==0 and h[c]>0) or (ma and lo!=pl and w!=h[c]) or (f2!=pf and w!=h[c]) or (ev and w>0 and (h[c]==0 or (1. if b else 0.)!=pb[c]))
            if go: h[c]=w
            pb[c]=(1. if b else 0.)
        pl=lo; pf=f2; H[i]=held[0] if lag else h[0]
    return H
def ewm(p,hl):
    old=eng.LAM; r=np.r_[np.nan,p[1:]/p[:-1]-1]; return _ew(r,.5**(1/hl))
@njit(cache=True)
def _ew(r,L):
    o=np.full(len(r),np.nan); v=np.nan
    for i in range(1,len(r)): v=r[i]**2 if v!=v else L*v+(1-L)*r[i]**2; o[i]=v**.5
    return o
def tup(o): return tuple(float((NEW|{k:o[k] for k in o if k in NEW})[k]) for k in NK)
def fast(q,v,C1):
    """C1>0 larger of the 20-day and the C1-day reading; C1=-1 placebo: the same cut from 180 days earlier; C1=-2 root of the mean square of both"""
    if not C1: return v
    f=ewm(q,5. if C1<0 else C1)
    if C1==-2: return ((v*v+f*f)/2)**.5
    z=np.fmax(v,f)
    if C1==-1: k=np.nan_to_num(z/v,nan=1.); return v*np.r_[np.ones(180),k[:-180]]
    return z
def btc2(M,ma=True,ev=True,C1=0,tgt=.4,**o):
    O=tup(o); p=M.p[::6][:-1]; n=len(p); W=np.zeros((4,n)); V=np.zeros(n)
    for h in range(4):
        q=p[h::4]; v=eng.evol(q); vs=fast(q,v,C1); s=np.zeros(len(q)); s[30:]=q[30:]/q[:-30]-1
        W[h]=np.repeat(np.r_[0.,book2(q,s,v,vs,roll(q,200),tgt,365.,ma,ev,False,O)],4)[4-h:][:n]; V[h::4]=np.nan_to_num(v,nan=.04)
    return W.mean(0),V
def gold2(M,ev=True,C1=0,**o):
    O=tup({k:o[k] for k in o if k in('brake','R1','R2')}); g=M.g; D=eng.DAYS; c=g.reindex(pd.date_range(g.index[0],D[-1])).ffill(); cv=c.values; s=np.where(roll(cv,50)>roll(cv,200),1.,0.)[(g.index-g.index[0]).days]; v=eng.evol(g.values); vs=fast(g.values,v,C1); A=g.index>=D[0]
    H=book2(g.values[A],s[A],v[A],vs[A],np.full(A.sum(),np.nan),.12,252.,False,ev,True,O); off=(D[0]-g.index[0]).days; di=(g.index-g.index[0]).days.values; ix=np.searchsorted(di,off+np.arange(len(D)),'right')-1; HH=np.r_[np.zeros((~A).sum()),H]; fee=np.exp(.004/365*np.arange(len(D))); return HH[ix],v[ix],cv[off:off+len(D)]*fee,np.isin(off+np.arange(len(D)),di)
@njit(cache=True)
def _ny2(dv,f,m,v,vs,wg,pg,ses,ir,ma,ev,mult,O):
    """CORE's New York account with the same switches (academy _ny)"""
    brake,Ez,F1,F2,R1,R2,LA=O; ok=False; n=len(f); o=np.zeros(n); W=np.zeros(n); Gz=np.zeros(n); es=np.ones((2,n)); E=1.; b=g=0.; e=np.ones(2); k=np.ones(2); h=np.zeros(2); pb=np.zeros(2); pl=False; pf=1.; sig=was=False; fl=np.zeros(n); lg=0.
    for i in range(n):
        e0=E
        if i: rb=f[i]/f[i-1]-1; rg=pg[i]/pg[i-1]-1; W[i]=b/E; Gz[i]=g/E; E+=b*rb+g*rg+(E-b-g)*ir[i]-(b*.0025+g*.001)*mult/365; b*=1+rb; g*=1+rg; e[0]*=1+h[0]*rb; e[1]*=1+h[1]*rb
        es[0,i]=e[0]; es[1,i]=e[1]; fl[i]=fl[i-1] if i else 0.
        for c in range(2): k[c]=max(k[c],e[c]) if R1==0 else es[c,max(i-int(R1),0):i+1].max()
        if ses[i] and i>=30:
            x=dv[i]/dv[i-30]-1
            if Ez>0: sig=True if x>Ez*v[i] else False if x<-Ez*v[i] else sig
            else: sig=dv[i]>dv[i-30]
            fl[i]+=sig!=was; was=sig; f2=.5 if F2>0 and i>90 and fl[i]-fl[i-90]>=F2 else 1.; lo=bool(ma and m[i]==m[i] and dv[i]<m[i]); new0=False
            if LA>0: ok=sig and (ok or x>=F1*v[i]*30**.5)
            for c in range(1,-1,-1):
                q=1 if R2>0 else 0; B=False if c==1 else e[q]<(1-brake)*k[q]; w=0.
                if sig:
                    w=min(.4/(vs[i]*365**.5),1.)
                    if F1>0 and not ok: w*=min(x/(F1*v[i]*30**.5),1.)
                    w=min(w*(.5 if B else 1.)*(.5 if lo else 1.)*f2,.85)
                new=abs(w-h[c])>.2 or (w==0 and h[c]>0) or (ma and lo!=pl and w!=h[c]) or (f2!=pf and w!=h[c]) or (ev and w>0 and (h[c]==0 or (1. if B else 0.)!=pb[c]))
                if new: h[c]=w
                pb[c]=(1. if B else 0.)
                if c==0: new0=new
            pl=lo; pf=f2; t=.5*h[0]*E-b
            if new0 or abs(t)>.02*E: E-=abs(t)*(.0008+.02*v[i])*mult; b+=t
            t=.5*wg[i]*E-g
            if wg[i]!=lg or abs(t)>.02*E: E-=abs(t)*.0005*mult; g+=t; lg=wg[i]
        o[i]=E/e0-1
    return o,W,Gz
def core2(M,I,ma=True,ev=False,mult=1.,bad=None,res=.2,cr=None,full=False,C1=0,**o):
    a,b,b2=nyix(len(M.p)); d,f=M.p[a],M.p[b] if bad is None else np.where(bad,M.p[b2],M.p[b]); v=np.nan_to_num(eng.evol(d),nan=.04); vs=np.nan_to_num(fast(d,eng.evol(d),C1),nan=.04) if C1 else v
    r,W,G=_ny2(d,f,roll(d,200),v,vs,I.wg,I.pg,I.ses,M.ir,ma,ev,mult,tup(o)); c=.1 if cr is None else cr; y=.6*r+res*M.res+(.2-res)*M.ir+.1*M.ir+c*M.kd+(.1-c)*M.ir; return (y,W,G) if full else y
SW=NK+['C1','tgt']
def _in2(M,x,a,cache):
    k=(a.get('ma',True),a.get('ev',True),a.get('nob',False),a.get('nog',False))+tuple(a.get(b) for b in SW+['RH'])
    if k not in cache:
        o={b:a[b] for b in SW if b in a}; wb,vb=btc2(M,k[0],k[1],**o); gk=('g',k[1])+tuple(a.get(b) for b in('brake','R1','R2','C1'))
        if gk not in cache: cache[gk]=gold2(M,k[1],**{b:o[b] for b in o if b!='tgt'})
        wg,vg,pg,ses=cache[gk]
        if a.get('RH'): g=np.random.default_rng(int(abs(M.p[100])*1e6)%2**31); wb=wb*np.repeat(np.where(g.random(len(wb)//80+1)<.5,.5,1.),80)[:len(wb)]      # control: halved in random spells of 20 days
        I=NS(wb=wb*0 if k[2] else wb,vb=vb,wg=wg*0 if k[3] else wg,vg=np.nan_to_num(vg,nan=.01),pg=pg,ses=ses); bad=np.ones(len(eng.DAYS),bool) if x['late'] else x['bad']; cache[k]=late(I,bad) if bad is not None else I
    return cache[k]
def crashrest(kd,days,lim=-.01,size=.10):
    cr=np.full(len(kd),size); 
    for d in np.flatnonzero(kd<lim): cr[d+1:d+1+int(days)]=0.
    return cr
def one2(M,x,ver,sw,cache):
    """as run.one, for versions 2, 3, 4 and 6; also the Bitcoin holding by quarter day"""
    a=VER[ver]|sw; I=_in2(M,x,a,cache); mult=x['mult']*a.get('mult',1.); hurt=x['hurt']; crash=a.get('crash',.10); cr=crashrest(M.kd,a['C2'],size=crash) if a.get('C2') and crash>0 else None
    if 'fund' in a: M=NS(**vars(M)); M.fund=np.full_like(M.fund,a['fund'])
    if a.get('core'):
        K={b:a[b] for b in SW if b in a and b!='tgt'}|dict(ma=a.get('ma',True),ev=a.get('ev',True),bad=np.ones(len(eng.DAYS),bool) if x['late'] else x['bad'],res=a.get('res',.2),cr=crash if cr is None else cr)
        r,W,G=core2(M,I,mult=mult,full=True,**K)
        if hurt is not None: r=r-(hurt-1)*(r-core2(M,I,mult=2.*mult,**K))
        if x['ev']: r=r.copy(); r[int(x['ev']['ev'])//24]-=.1*float(x['ev']['evK'])
        return r,W/.5,dict(turn=0.,cost=0.,cash=0.,use=60*np.mean((W+G)[S0:]))
    L=ledger(M,I,None,cr,bool(a.get('refill')),**(dict(k=a.get('k',1.),coins=a.get('S',.375),crash=crash,mult=mult)|x['ev'])); E=L[:,CI]; r=E[1:]/E[:-1]-1
    if hurt is not None: r=r-(hurt-1)*np.diff(L[:,CO])/E[:-1]
    e=dict(turn=(L[-1,CT]-L[S0,CT])/(len(r)-S0)*365,cost=100*np.mean(np.diff(L[S0:,CO])/E[S0:-1])*365,use=0.,cash=0.)
    return r,I.wb.reshape(-1,4).mean(1)*a.get('k',1.),e
C_={'F1':dict(F1=1.),'F2':dict(F2=4.),'R1':dict(R1=365.),'R2':dict(R2=1.),'C1':dict(C1=5.),'C2':dict(C2=5.),'S1':dict(E=.5),'F1L':dict(F1=1.,LA=1.),'F1L2':dict(F1=1.,LA=1.,C2=5.)}
