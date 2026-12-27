"""ROUND4 final: own world, books and ledgers. Written from SPEC_V2 and the external SPEC. Paper research; everything cut at 30 June 2025."""
import os,sys,json,warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from numba import njit
from types import SimpleNamespace as NS
T=pd.Timestamp; END=T('2025-07-01'); D0=T('2015-07-21'); DAYS=pd.date_range(D0,'2025-06-30'); ND=len(DAYS); REP='/home/user/mint/research/'; OUT=REP+'round4/final/out/'; A,Z,LG='2020-01-01','2025-06-26','2015-10-01'; LAM=.5**(1/20)
def cut(x): x=x[x.index<END]; assert x.index.max()<END; return x
def rd(f,**k): return cut(pd.read_csv(f,index_col=0,parse_dates=True,**k))
@njit(cache=True)
def evol(p):
    o=np.full(len(p),np.nan); v=np.nan
    for i in range(1,len(p)): r=p[i]/p[i-1]-1; v=r*r if v!=v else LAM*v+(1-LAM)*r*r; o[i]=np.sqrt(v)
    return o
def world(fund=.03):
    a,b=[rd(f'/tmp/ext/{f}').astype(float) for f in('coinbase_btcusd_1h.csv','binance_btcusdt_1h.csv')]; a.columns=b.columns=list('ohlc'); x=pd.concat([a[a.index<b.index[0]],b]); x.index=x.index.floor('h'); x=x[~x.index.duplicated(keep='last')]
    ix=pd.date_range(D0,END-pd.Timedelta('1h'),freq='h'); before=x.c[:D0-pd.Timedelta('1h')].iloc[-1]; x=x.reindex(ix); c=x.c.ffill().fillna(before).values; p=np.r_[before,c]; lo=np.fmin(x.l.values,np.minimum(p[1:],p[:-1])); hi=np.fmax(x.h.values,np.maximum(p[1:],p[:-1])); pv=np.minimum(p[1:],p[:-1]); lo=np.where(lo<.6*pv,pv,lo)     # false print of 15 April 2017
    g=rd('/tmp/e8/raw/y_GLD.csv').close.dropna(); g.index=g.index.normalize()
    ir=pd.to_numeric(rd('/tmp/ext/dtb3.csv').iloc[:,0],errors='coerce').dropna().reindex(pd.date_range('2009-01-02','2025-06-30')).ffill(); ir=np.maximum(ir/100-.0025,0).reindex(DAYS).values/365
    f=pd.Series(.03 if isinstance(fund,str) else fund,DAYS)
    if isinstance(fund,str): q=rd('/tmp/ext/binance_btcusdt_funding.csv').iloc[:,0]; f.update(q.groupby(q.index.floor('D')).sum()*365)
    s=rd(REP+'grand3/portfolio/out/daily.csv'); r=lambda y:y.reindex(DAYS).fillna(0).values; sh=rd('/tmp/e8/raw/r4_income_crypto/t5_book_btc.csv').iloc[:,0]
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','l','c']); y=y[y.m=='GC=F']; y.index=pd.to_datetime(y.date.values); y=cut(y); gl=(y.l/y.c.shift(1)-1).clip(upper=0,lower=-.12).reindex(DAYS).fillna(0).values
    q=pd.read_csv(REP+'round4/fulltrend/out/crash_days.csv',index_col='day',parse_dates=True).worst_mark/100; kd=s['crash orders cautious'].reindex(DAYS).fillna(0); km=pd.Series(0.,DAYS); km[kd!=0]=min(q.min(),-.023); km.update(q)   # share of the account at 10% crash dollars
    return NS(p=p,H=hi,L=lo,g=g,ir=ir,fund=f.values,kd=kd.values/.10,sh=r(sh)/.0025,res=r(s['fund reserve cautious']),cat=r(s['SHRIX cautious']),glow=gl,km=np.minimum(km.values,0)/.10,x=None)
@njit(cache=True)
def book(p,s,v,lo,tgt,ppy,ma,ev,brake,lag):
    """One book; ev: every entry, exit and switch of a halving trades at once; lag 1: size decided at i is held from i+1 (gold)."""
    n=len(p); H=np.zeros(n); B=np.zeros(n); e=k=1.; h=0.; held=0.; pl=pb=False
    for i in range(n):
        if i: e*=1+(held if lag else h)*(p[i]/p[i-1]-1); k=max(k,e)
        b=e<(1-brake)*k; l=ma and lo[i]; new=h; w=0. if not(s[i]>0 and v[i]==v[i]) else min(min(tgt/(v[i]*ppy**.5),1.)*(.5 if b else 1.)*(.5 if l else 1.),.85)
        go=abs(w-h)>.2 or (w==0 and h>0) or (ma and l!=pl and w!=h)
        if ev and w>0 and (h==0 or b!=pb): go=True
        if go: h=w
        pl=l; pb=b; held=new; H[i]=held if lag else h; B[i]=b
    return H,B
def btc_books(M,ma=False,ev=False,brake=.15):
    p=M.p[::6][:-1]; n=len(p); W=np.zeros((4,n)); V=np.zeros(n)
    for h in range(4):
        q=p[h::4]; v=evol(q); s=np.zeros(len(q)); s[30:]=q[30:]>q[:-30]; m=pd.Series(q).rolling(200).mean().values; lo=np.where(m==m,q<m,False); o=book(q,s,v,lo,.4,365.,ma,ev,brake,False)[0]; W[h]=np.repeat(np.r_[0.,o],4)[4-h:][:n]; V[h::4]=np.nan_to_num(v,nan=.04)
    return W.mean(0),V
def gold_book(M,ev=False,brake=.15):
    g=M.g; c=g.reindex(pd.date_range(g.index[0],DAYS[-1])).ffill(); s=(c.rolling(50).mean()>c.rolling(200).mean()).reindex(g.index).astype(float).values; v=evol(g.values); a=g.index>=D0; H=book(g.values[a],s[a],v[a],np.zeros(a.sum(),bool),.12,252.,False,ev,brake,True)[0]
    fee=np.exp(.004/365*(DAYS-DAYS[0]).days.values); return pd.Series(H,g.index[a]).reindex(DAYS).ffill().fillna(0).values,pd.Series(v,g.index).reindex(DAYS,method='ffill').values,c.reindex(DAYS).values*fee,DAYS.isin(g.index)
# ------------------------------------------------ version 2, hourly, a place for every dollar
P0=dict(k=1.,S=.375,X=.24,Dt=0.,zc=.0375,zn=.02,zg=.02,zd=.05,lo=.20,hi=.312,crash=.10,pot=0.,sh=0.,hair=.95,mm=.01,delay=24,mult=1.,cf=.0005,slip=.0003,sv=.02,cx=.0010,ckf=.0005,both=.0002,ffee=.0025,gfee=.001,gc=.0005,bor=.05,ev=-1,phi=0.,evK=0.,fa=-1,fb=-1,refill=1.); KEYS=list(P0)    # refill 1: after a forced closing no short before the money is there; 0: as until 27 December 2026; 2: option, see below
COL='E T K N D cx ck q G cost turnb turng moves closed low peakfall short_cash S_X'.split()
@njit(cache=True)
def _v2(p,H,L,wb,vb,wg,pg,ses,ir,fund,kd,km,shd,glow,a):
    k,aS,aX,Dt,zc,zn,zg,zd,lo,hi,crash,pot,sh,hair,mm,delay,mult,cf,slip,sv,fcx,fck,both,ffee,gfee,gc,bor,ev,phi,evK,fa,fb,refill=a
    n=len(pg); R=np.zeros((n+1,18)); T=1.; D=cx=ck=q=g=K=N=0.; due=-1; fix=-1; off=-1; wait=False; cost=tb=tg=mv=cl=0.; pk=1.; pf=0.; aS*=k; aX*=k; Dt*=k; zc*=k; zn*=k; zg*=k; zd*=k; lo*=k; hi*=k; dlow=1.; sc=0.; E0=1.; bare=False; came=True      # bare: closed by the exchange and not yet back in full; came: a transfer has arrived since
    for i in range(24*n+1):
        d=i//24; h=i%24; P=p[i]; frz=fa<=i<fb; G=g*pg[d-1] if d>0 else 0.
        if h==0 and d>0:
            K+=K*kd[d-1]; E=T+D+K+N+(cx+ck)*P+G; N+=sh*shd[d-1]*E
            if ses[d-1] and not frz:
                E=T+D+K+N+(cx+ck)*P+G; t=.5*k*wg[d-1]*E
                if wg[d-1]!=(wg[d-2] if d>1 else 0.) or abs(G-t)>zg*E: c=abs(t-G)*gc*mult; T-=t-G+c; cost+=c; tg+=abs(t-G)/E; g=t/pg[d-1]; G=t
        if i==int(ev): D*=1-phi; cx*=1-phi; q*=1-phi; K*=1-evK; fix=i+24; due=i+24; wait=True; off=i+30*24 if phi>.99 else -1
        if i<24*n:
            if i==0: c=aS*fck; ck=aS/P; T-=aS+c; cost+=c; due=0; N=pot; T-=pot
            E=T+D+K+N+(cx+ck)*P+G; tc=0.; live=i>=off
            if refill>1 and bare and not came and live and (h%6==0 or i==fix):         # option, off: until the money comes sell the coins there that the rules don't want
                y=min(max((cx+ck)*P-.5*k*wb[i//6]*E,0.),cx*P); c=y*(fcx+slip+sv*vb[i//6])*mult; cx-=y/P; D+=y-c; cost+=c; E-=c
            if h==0 and abs((cx+ck)*P-(aS if live else .5*k*wb[i//6]*E/E)*E)>zc*E and not wait:         # coins back to their share
                tc=(aS if live else .5*k*wb[i//6])*E-(cx+ck)*P; c=abs(tc)*both*mult; cost+=c; T-=c
                if tc<0:                                                     # R1: exchanges keep up to C, the rest leaves the coin funds
                    y=min(-tc,max(cx*P-aX*E,0.)); z=0. if frz else min(-tc-y,ck*P); y=min(-tc-z,cx*P); c=(y*fcx+z*fck)*mult; cx-=y/P; D+=y-y*fcx*mult; ck-=z/P; T+=z-z*fck*mult; cost+=c; tc=-(y+z)
                else: y=min(tc,max(D,0.)); z=0. if frz else min(tc-y,max(T+K,0.)); cx+=y/P; D-=y*(1+fcx*mult); ck+=z/P; T-=z*(1+fck*mult); cost+=(y*fcx+z*fck)*mult; tc=y+z
            if live and (h%6==0 or i==fix) and came:
                j=i//6; S=(cx+ck)*P; X=.5*k*wb[j]*E; new=wb[j]!=(wb[j-1] if j else 0.) or i==fix or bare; gap=S-tc+q*P-X
                if bare:                                                     # not in range yet: only the short that the coins and dollars there carry at the lower limit
                    bare=D<-zd*E or cx*P<lo*E
                    if bare: X=max(X,S-max(hair*cx*P+min(D,0.),0.)*aS/(hair*lo))
                if new or tc!=0. or (h==0 and abs(gap)>zn*E):
                    if not new and abs(gap)<=zn*E: X=S-tc+q*P
                    t=X-S-q*P; net=abs(t+tc); c=(abs(t)*cf+net*(slip+sv*vb[j]))*mult; D-=c; cost+=c; q+=t/P; tb+=net/E; sc=X/E
            if live and h==0 and due<0 and (abs(D-Dt*E)>zd*E or cx*P<lo*E or cx*P>hi*E): due=i+int(delay)
            if due>=0 and i>=due and live and not frz:
                due=-1; wait=False
                if bare: came=True; fix=i+1
                if abs(D-Dt*E)>zd*E:
                    t=D-Dt*E
                    if t<0: t=-min(-t,max(T+K,0.))
                    T+=t; D-=t; mv+=1
                if cx*P<lo*E or cx*P>hi*E: t=aX*E-cx*P; t=min(t,ck*P,max(T+K,0.)); c=abs(t)*(fcx+fck+both)*mult; cx+=t/P; ck-=t/P; T-=c; cost+=c; mv+=1
            if h==0 and not frz:
                if pot>0 and abs(N-pot*E)>.2*pot*E: T+=N-pot*E; N=pot*E; mv+=1
                if crash>0:                                                  # crash dollars: last in line for cash
                    buy=max(.5*k*wg[d]*E-G,0.) if ses[d] else 0.; t=max(min(crash*E,T+K+min(D,0.)-buy-.01*E),0.)
                    if t<K-.01*E or t>K+.01*E or (t<K and T<0): T+=K-t; K=t; mv+=1
        if h==0:
            E=T+D+K+N+(cx+ck)*P+G; v=(E,T,K,N,D,cx*P,ck*P,q*P,G,cost,tb,tg,mv,cl,dlow,pf,0.,sc)
            for m in range(18): R[d,m]=v[m]
            dlow=1.; E0=E
            if i==24*n: break
        # the hour i to i+1
        E=T+D+K+N+(cx+ck)*P+G; pk=max(pk,E); net=cx+ck+q; e=E+min(net*(L[i]-P),net*(H[i]-P))+G*glow[d]*(1. if ses[d] else 0.)+K*km[d]; dlow=min(dlow,e/E0); pf=max(pf,1-e/pk)
        if q!=0.:
            closed=False
            for x in(H[i],L[i]):
                if q!=0. and hair*cx*x+D+q*(x-P)<mm*abs(q)*x: D+=q*(x-P)-.01*abs(q)*x; q=0.; cl+=1; closed=True; fix=i+1; bare=refill>0; came=not bare; due=i+int(delay) if bare else due; wait=wait or bare
            D+=q*(p[i+1]-P)
        D-=q*P*fund[d]/8760; r=ir[d]; T+=T*r/24 if T>0 else T*(r+bor/365)/24
        if D<0: D+=D*(r/24+bor/8760)
        T-=(ck*P*ffee+G*gfee)*mult/8760
    return R
def inputs(M,ma=False,ev=False,brake=.15,gbrake=None,nob=False,nog=False):
    wb,vb=btc_books(M,ma,ev,brake); wg,vg,pg,ses=gold_book(M,ev,brake if gbrake is None else gbrake)
    if nob: wb=wb*0
    if nog: wg=wg*0
    return NS(wb=wb,vb=vb,wg=wg,vg=np.nan_to_num(vg,nan=.01),pg=pg,ses=ses,risk=np.hypot(.5*(wb*vb).reshape(-1,4).mean(1),.5*np.r_[0,wg[:-1]]*np.nan_to_num(vg,nan=.01)*(252/365)**.5))
def v2(M,I,**kw):
    assert set(kw)<=set(KEYS),kw; a=P0|kw; R=pd.DataFrame(_v2(M.p,M.H,M.L,I.wb,I.vb,I.wg,I.pg,I.ses,M.ir,M.fund,M.kd,M.km,M.sh,M.glow,tuple(float(a[x]) for x in KEYS)),columns=COL,index=pd.date_range(D0,periods=ND+1)); return R
def ret(R): return pd.Series(R.E.values[1:]/R.E.values[:-1]-1,R.index[:-1])
# ------------------------------------------------ original MINT: the record's account with every identified cost
def record(M,I,mult=1.):
    p=M.p[::6]; r=p[1:]/p[:-1]-1; w=I.wb; f=np.repeat(M.fund,4)/1460; six=.5*(w*r-(w-.75)*f-.01*mult/1460-np.abs(np.diff(w,prepend=0))*(.0008+.02*I.vb)*mult); rg=np.r_[0,I.pg[1:]/I.pg[:-1]-1]; G0=np.r_[0,I.wg[:-1]]; day=p[4::4]/p[:-1:4]-1; w0=w[::4]; x=.5*w0*day+.5*G0*rg
    six[3::4]+=.5*(G0*rg-np.abs(I.wg-G0)*(.0032+.02*I.vg)*mult+(1-G0)*M.ir-G0*.004*mult/365)-.5*mult*(np.abs(w0*(day-x))*(.0008+.02*I.vb[::4])+I.ses*np.abs(G0*(rg-x))*(.0032+.02*I.vg))
    s=six.reshape(-1,4); d=pd.Series(np.prod(1+s,1)-1,DAYS)
    c=np.c_[np.zeros(ND),np.cumsum(s,1)[:,:3]].ravel(); l=(M.L.reshape(-1,6)/p[:-1,None]-1).min(1); low=(np.c_[(c+.5*w*l).reshape(-1,4).min(1)]).ravel()+.5*G0*M.glow*I.ses; e=np.cumprod(1+d.values); e0=np.r_[1,e[:-1]]
    return d,np.minimum(low,0)
# ------------------------------------------------ fund trend at New York hours (CORE)
def ny(M):
    x=pd.Series(M.p,pd.date_range(D0,periods=len(M.p),freq='h',tz='UTC')).tz_convert('America/New_York').tz_localize(None); f=lambda h:x[x.index.hour==h].pipe(lambda s:s.set_axis(s.index.normalize())).pipe(lambda s:s[~s.index.duplicated()]).reindex(DAYS).ffill().bfill().values
    lo=pd.Series(M.L,pd.date_range(D0,periods=len(M.L),freq='h',tz='UTC')).tz_convert('America/New_York').tz_localize(None); key=(lo.index+pd.Timedelta('8h')).normalize(); return f(15),f(16),lo.groupby(key).min().reindex(DAYS).values
@njit(cache=True)
def _ny(dv,f,m,v,wg,pg,ses,ir,ma,ev,brake,mult,vg,nob,fa,fb):
    n=len(f); o=np.zeros(n); W=np.zeros(n); Gz=np.zeros(n); E=1.; b=g=h=0.; e=k=1.; pl=pb=False; lg=0.
    for i in range(n):
        e0=E
        if i: rb=f[i]/f[i-1]-1; rg=pg[i]/pg[i-1]-1; W[i]=b/E; Gz[i]=g/E; E+=b*rb+g*rg+(E-b-g)*ir[i]-(b*.0025+g*.001)*mult/365; b*=1+rb; g*=1+rg; e*=1+h*rb; k=max(k,e)
        if ses[i] and i>=30 and not fa<=i<fb:
            lo=ma and m[i]==m[i] and dv[i]<m[i]; br=e<(1-brake)*k; w=0. if not dv[i]>dv[i-30] else min(min(.4/(v[i]*365**.5),1.)*(.5 if br else 1.)*(.5 if lo else 1.),.85)
            if nob: w=0.
            new=abs(w-h)>.2 or (w==0 and h>0) or (ma and lo!=pl and w!=h) or (ev and w>0 and (h==0 or br!=pb))
            if new: h=w
            pl=lo; pb=br; t=.5*h*E-b
            if new or abs(t)>.02*E: E-=abs(t)*(.0008+.02*v[i])*mult; b+=t
            t=.5*wg[i]*E-g
            if wg[i]!=lg or abs(t)>.02*E: E-=abs(t)*.0005*mult; g+=t; lg=wg[i]
        o[i]=E/e0-1
    return o,W,Gz
def fundtrend(M,I,ma=True,ev=False,brake=.15,mult=1.,nob=False,fz=None):
    d,f,l=ny(M); fz=fz or (-1,-1); v=np.nan_to_num(evol(d),nan=.04); m=pd.Series(d).rolling(200).mean().values; o,W,G=_ny(d,f,m,v,I.wg,I.pg,I.ses,M.ir,ma,ev,brake,mult,I.vg,nob,*fz); low=np.minimum(W*(l/np.r_[f[0],f[:-1]]-1)+G*M.glow*I.ses,0); return NS(r=o,W=W,G=G,low=low,risk=np.hypot(W*v,G*I.vg*(252/365)**.5))
# ------------------------------------------------ rulers
def cagr(x): return 100*np.expm1(np.log1p(np.asarray(x,float)).mean(-1)*365)
def fall(x): e=np.cumprod(1+np.asarray(x,float),-1); return 100*np.max(1-e/np.maximum(np.maximum.accumulate(e,-1),1),-1)
def lowfall(r,low): e=np.cumprod(1+r); e0=np.r_[1,e[:-1]]; pk=np.maximum.accumulate(e0); return max(100*np.max(1-e0*(1+low)/pk),fall(r))
@njit(cache=True)
def _fl(x,c,d,m,cost):
    n=len(x); o=np.empty(n); K=np.empty(n); W=pk=1.; k=min(1.,m*d)
    for i in range(n):
        K[i]=k; r=c[i]+k*(x[i]-c[i]); W*=1+r; pk=max(pk,W); kd=k*(1+x[i])/(1+r); kn=max(0.,min(1.,m*(1-(1-d)*pk/W))); z=cost*abs(kn-kd); W*=1-z; o[i]=(1+r)*(1-z)-1; k=kn
    return o,K
def floor(x,c,d,m=5.5,cost=.001): return _fl(np.asarray(x,float),np.asarray(c,float),d,m,cost)
def cb(n,B=2000,L=91,seed=11): g=np.random.default_rng(seed); return ((g.integers(0,n,(B,n//L+1))[...,None]+np.arange(L))%n).reshape(B,-1)[:,:n]
def pl(o): return {str(k):pl(v) for k,v in o.items()} if isinstance(o,dict) else [pl(v) for v in o] if isinstance(o,(list,tuple,np.ndarray)) else (None if isinstance(o,(float,np.floating)) and o!=o else round(float(o),4) if isinstance(o,(float,np.floating)) else o.item() if isinstance(o,np.generic) else o)
def save(n,o): json.dump(pl(o),open(OUT+n+'.json','w'),indent=1)
