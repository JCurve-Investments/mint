"""FUSION-1 engine: one Bitcoin book with every switch, the exchange ledger, the New York fund account, and accounts made of both.
With the switches of research/preserve set it gives the same numbers (test_rules4.py). Paper research, nothing after 30 June 2025."""
import sys; sys.path.insert(0,'/home/user/mint/research/preserve')
from rules2 import *
import run
OFF=dict(sig=1.,vol=1.,G=.5,brake=.15,ma=1.,NS=0.,LS=0.,tgt=.4,cap=.85,flat=.55,XT=0.); KO=list(OFF)       # G: 0 no gentle entry, .5 half dose, 1 full dose; XT 1: 200-day cut counts only while strength<1 (LS), see size()
@njit(cache=True)
def size(x,v,b,lo,ppy,O):
    sig,vol,G,brake,ma,NS,LS,tgt,cap,flat,XT=O
    if v!=v or (sig>0 and not x>0): return 0.
    w=min(tgt/(v*ppy**.5),1.) if vol>0 else flat; s=min(max(x/(v*30**.5),0.),1.); f=1-G+G*s; l=.5 if lo and not (LS>0 and s>=1.) else 1.; z=(.5 if b else 1.)*l; return min(w*(min(f,z) if NS>0 else f*z),cap)
@njit(cache=True)
def bookx(p,x,v,m,O):
    """x move over the look scaled to 30 days; p prices of one start hour"""
    n=len(p); H=np.zeros(n); e=k=1.; h=0.; pb=pl=False; brake=O[3]; ma=O[4]
    for i in range(n):
        if i: e*=1+h*(p[i]/p[i-1]-1); k=max(k,e)
        b=e<(1-brake)*k; lo=bool(ma>0 and m[i]==m[i] and p[i]<m[i]); w=size(x[i],v[i],b,lo,365.,O)
        if abs(w-h)>.2 or (w==0 and h>0) or (ma>0 and lo!=pl and w!=h) or (w>0 and (h==0 or b!=pb)): h=w
        pb=b; pl=lo; H[i]=h
    return H
def move(q,L):
    s=np.zeros(len(q)); s[L:]=q[L:]/q[:-L]-1; return s*(30/L)**.5
def btcx(M,looks=(30,),hours=(0,1,2,3),**o):
    O=tuple(float((OFF|o)[k]) for k in KO); p=M.p[::6][:-1]; n=len(p); W=[]; V=np.zeros(n)
    for h in range(4):
        q=p[h::4]; v=eng.evol(q); V[h::4]=np.nan_to_num(v,nan=.04); m=roll(q,200)
        if h in hours: W+=[np.repeat(np.r_[0.,bookx(q,move(q,L),v,m,O)],4)[4-h:][:n] for L in looks]
    return np.mean(W,0),V
@njit(cache=True)
def _nyx(f,wt,v,trade,wg,pg,ses,ir,mult,hurt,mid):
    """account at the broker: coin funds after the books' mean size wt, gold fund, T-bills; one order a day"""
    n=len(f); o=np.zeros(n); W=np.zeros(n); Z=np.zeros(n); E=1.; b=g=0.; lw=lg=0.; C=0.; mk=1.          # mid: price at the end of the UTC day. Every day is marked there, as the exchange account is; else a blend of the two looks calmer than it is
    for i in range(n):
        e0=E
        if i: rb=f[i]/f[i-1]-1; rg=pg[i]/pg[i-1]-1; E+=b*rb+g*rg+(E-b-g)*ir[i]-(b*.0025+g*.001)*mult/365; b*=1+rb; g*=1+rg
        if ses[i] and i>=30:
            t=.5*wt[i]*E-b
            if wt[i]!=lw or abs(t)>.02*E: c=abs(t)*(.0008+.02*v[i])*mult*hurt[i]; E-=c; C+=c/E; b+=t; lw=wt[i]
            t=.5*wg[i]*E-g
            if wg[i]!=lg or abs(t)>.02*E: c=abs(t)*.0005*mult*hurt[i]; E-=c; C+=c/E; g+=t; lg=wg[i]
        e1=E+b*(mid[i]/f[i]-1); o[i]=e1/mk-1; mk=e1; W[i]=b/E; Z[i]=g/E
    return o,W,Z,C
def fundx(M,x,I,looks=(30,),shift=0,**o):
    O=tuple(float((OFF|o)[k]) for k in KO); a,b,b2=nyix(len(M.p)); n=len(M.p)-1; ii=np.clip(a+shift,0,n); fi=np.clip(b+shift,0,n); bad=np.ones(len(a),bool) if x['late'] else x['bad']; d=M.p[ii]; f=M.p[fi] if bad is None else np.where(bad,M.p[np.clip(b2+shift,0,n)],M.p[fi])
    v=eng.evol(d); m=roll(d,200); w=np.mean([bookx(d,move(d,L),v,m,O) for L in looks],0); r,W,G,C=_nyx(f,w,np.nan_to_num(v,nan=.04),I.ses,I.wg,I.pg,I.ses,M.ir,x['mult'],np.ones(len(d)) if x['hurt'] is None else x['hurt'],M.p[24::24][:len(d)]); W=np.r_[0.,W[:-1]]; G=np.r_[0.,G[:-1]]      # W, G: held when the day begins
    lo=M.L.reshape(-1,24).min(1)/M.p[:-1:24]-1; return r,W,G,C,np.minimum(W*lo+G*M.glow*I.ses,0)
def gold5(M,pairs,brake):
    """gold books of several nearby pairs of averages, one after another, mean size"""
    g=M.g; D=eng.DAYS; c=g.reindex(pd.date_range(g.index[0],D[-1])).ffill(); cv=c.values; v=eng.evol(g.values); A=g.index>=D[0]; off=(D[0]-g.index[0]).days; di=(g.index-g.index[0]).days.values; ix=np.searchsorted(di,off+np.arange(len(D)),'right')-1; O=tup(dict(brake=brake)); H=[]
    for a,b in pairs: s=np.where(roll(cv,a)>roll(cv,b),1.,0.)[di]; H.append(np.r_[np.zeros((~A).sum()),book3(g.values[A],s[A],v[A],v[A],np.full(A.sum(),np.nan),.12,252.,False,True,True,O,0.,0.,.85)][ix])
    return np.mean(H,0)
GP5=((35,140),(42,170),(50,200),(60,240),(70,280))
def inp(M,x,cache,nog=False,gp=None,**o):
    k=('B',)+tuple(sorted((a,str(b)) for a,b in o.items()))
    if k not in cache: cache[k]=btcx(M,**o)
    gb=o.get('brake',.15); gv=o.get('vol',1.); g=('G',gb)
    if g not in cache: cache[g]=gold3(M,True,brake=gb)
    wb,vb=cache[k]; wg,vg,pg,ses=cache[g]
    if gp is not None:
        if ('P',gb,gp) not in cache: cache['P',gb,gp]=gold5(M,GP5 if gp==5 else gp,gb)
        wg=cache['P',gb,gp]
    if not gv: wg=np.where(wg>0,.75,0.)
    I=NS(wb=wb,vb=vb,wg=wg*0 if nog else wg,vg=np.nan_to_num(vg,nan=.01),pg=pg,ses=ses); bad=np.ones(len(eng.DAYS),bool) if x['late'] else x['bad']; return late(I,bad) if bad is not None else I
CL=eng.COL.index('low'); CX=eng.COL.index('closed')
def account(M,x,s,cache):
    """s: form switches. home = share at exchanges (1 all, 0 all funds), k = size of the whole trend account, res/crash as shares, crashout: crash dollars kept beside (CORE's frame)
    -> daily returns, lowest point inside the day (less than 0), dict"""
    s=dict(s); key=('acc',)+tuple(sorted((a,str(b)) for a,b in s.items()))
    if key in cache: return cache[key]
    home=s.pop('home',1.); k=s.pop('k',1.); res=s.pop('res',0.); frame=s.pop('frame',0.); crash=s.pop('crash',.10); coins=s.pop('coins',.375); kin=s.pop('kin',1.); shift=s.pop('shift',0); nog=s.pop('nog',False); rf=s.pop('refill',1); gp=s.pop('gp',None); rest=s.pop('rest',0); n=len(M.kd)
    I=inp(M,x,cache,nog,gp,**s); full=crashrest(M.kd,rest,size=crash) if rest else np.full(n,crash); ci=0.*full if frame else full; R=[]; ex=0.; cost=0.; hold=0.; use=0.; closed=0.; evK=x['ev'].get('evK',0.); d0=int(x['ev']['ev'])//24 if x['ev'] else -1; 
    if home>0:
        L=ledger(M,I,None,ci,rf,**(dict(k=kin,coins=coins,crash=max(ci.max(),1e-9),mult=x['mult'])|x['ev'])); E=L[:,CI]; r=E[1:]/E[:-1]-1
        if x['hurt'] is not None: r=r-(x['hurt']-1)*np.diff(L[:,CO])/E[:-1]
        low=np.minimum(L[1:,CL]-1,np.minimum(r,0)); R.append((home,r,low)); cost+=home*np.mean(np.diff(L[S0:,CO])/E[S0:-1]); ex=home*((np.abs(L[:,4])+L[:,5]+L[:,3])/E)[S0:].max(); hold=hold+home*.5*I.wb.reshape(-1,4).mean(1)*kin; use+=home*np.mean((np.abs(L[:,5]+L[:,6]+L[:,7])+L[:,8])[S0:]/E[S0:]); closed=L[-1,CX]-L[S0,CX]
    if home<1:
        o={a:b for a,b in s.items() if a!='hours'}; Q=[fundx(M,x,I,shift=z,**o) for z in(shift if isinstance(shift,tuple) else (shift,))]; r,W,G,lo=[np.mean([q[j] for q in Q],0) for j in(0,1,2,4)]; C=np.mean([q[3] for q in Q]); W*=kin; G*=kin; r=M.ir+kin*(r-M.ir); lo=lo*kin; c=np.minimum(ci,np.maximum(1-W-G,0)); r=r+c*(M.kd-M.ir); lo=np.minimum(lo+c*np.minimum(M.km,0),np.minimum(r,0))
        if d0>=0: r=r.copy(); r[d0]-=c[d0]*evK
        R.append((1-home,r,lo)); cost+=(1-home)*C/n; hold=hold+(1-home)*W; use+=(1-home)*np.mean((W+G)[S0:])
    if len(R)==2 : r=R[0][0]*R[0][1]+R[1][0]*R[1][1]; low=R[0][0]*R[0][2]+R[1][0]*R[1][2]
    else: _,r,low=R[0]
    if frame:                                                              # CORE's frame: trend share `frame`, reserve, T-bills, crash dollars beside
        y=frame*r+res*M.res+full*M.kd+(1-frame-res-full)*M.ir; low=frame*low+full*np.minimum(M.km,0)
        if d0>=0: y=y.copy(); y[d0]-=full[d0]*evK
        r=y; hold=hold*frame; use*=frame; cost*=frame; ex*=frame
    if k!=1: r=M.ir+k*(r-M.ir); low=k*low; hold=hold*k; use*=k; cost*=k; ex*=k
    cache[key]=(r,np.minimum(low,np.minimum(r,0)),dict(cost=36500*cost,exch=100*ex,use=100*use,hold=hold,closed=closed)); return cache[key]
def tidy(r,low,ir,e,P=None,ep=None):
    """every measure of AP's list for one counted history"""
    f=float(fall(r)); W=np.cumprod(1+r); W0_=np.r_[1,W[:-1]]; pk=np.maximum.accumulate(np.r_[1,W])[:-1]; fl=max(f,100*float(np.max(1-W0_*(1+low)/pk))); x=r-ir; sd=x.std(); dn=np.sqrt(np.mean(np.minimum(x,0)**2)); ny=len(r)//365; Y=100*np.expm1(np.log1p(r[:365*ny]).reshape(ny,365).sum(1)); w=np.r_[1,W]; u=w<np.maximum.accumulate(w)*(1-1e-12); i=np.arange(len(w)); last=np.maximum.accumulate(np.where(~u,i,0))
    return dict(ret=float(cagr(r)),fall=f,infall=fl,wyear=Y.min(),lossy=100*(Y<0).mean(),sharpe=x.mean()/max(sd,1e-9)*365**.5,sortino=x.mean()/max(dn,1e-9)*365**.5,under=float((i-last).max()),sw=100*sd*365**.5,cost=e['cost'],exch=e['exch'],use=e['use'],closed=e['closed'])
CANDS={'X0':dict(G=0.),'X1':{},'H1':dict(home=.5),'H2':dict(looks=(20,25,30,35,40)),'H3':dict(NS=1.),'H4':dict(LS=1.),'H5':dict(home=.5,looks=(20,25,30,35,40)),'H6':dict(home=.5,looks=(20,25,30,35,40),LS=1.),'H7':dict(home=.5,looks=(20,25,30,35,40),NS=1.),'H8':dict(home=.5,looks=(20,25,30,35,40),frame=.6,res=.2)}
L5=(20,25,30,35,40); _7=dict(home=.5,looks=L5,NS=1.); _5=dict(_7,gp=5,rest=5,shift=(-5,-2,0))
CYC2={'H5':CANDS['H5'],'H7':_7,'C1':dict(_7,gp=5),'C2':dict(_7,rest=5),'C3':dict(home=.5,looks=L5,brake=9.),'C4':dict(_7,shift=(-5,-2,0)),'C5':_5,'C6':dict(_5,frame=.6,res=.2)}
_r=dict(_7,rest=5)
CYC3={'H7':_7,'D1':_r,'D2':dict(_r,home=1.),'D3':dict(home=.5,looks=L5,brake=9.,rest=5),'D4':dict(_r,frame=.6,res=.2),'D5':dict(_r,refill=2)}
RIVS={f'{b}k{int(100*k)}':dict(CANDS[b],k=k) for b in('X0','X1') for k in(.85,.7,.55,.4,.25)}
OLD={'V1':'1','V2':'2','V3':'3','V4':'4'}
