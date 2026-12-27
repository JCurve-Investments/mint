"""PLAN team's own engine: MINT, MINT + 200-day, their recorded and refined accounts, written from the external SPEC and SPEC_V2. No import of any earlier code."""
import numpy as np, pandas as pd
from numba import njit
END=pd.Timestamp('2025-07-01'); T=pd.Timestamp; D0=T('2015-07-21'); DAYS=pd.date_range(D0,'2025-06-30'); LAM=.5**(1/20); OUT='/home/user/mint/research/round4/plan/out/'; RAW='/tmp/e8/raw/'; REP='/home/user/mint/research/'
def cut(x): x=x[x.index<END]; assert x.index.max()<END; return x
def hourly():
    a,b=[pd.read_csv(f'/tmp/ext/{f}',index_col=0,parse_dates=True).astype(float) for f in('coinbase_btcusd_1h.csv','binance_btcusdt_1h.csv')]
    x=cut(pd.concat([a[a.index<b.index[0]],b])); return x[~x.index.duplicated()]
def btc6():
    """price at 00,06,12,18 = close of the last hourly bar finished by then; one closing mark at the end"""
    x=hourly().close; x.index=x.index+pd.Timedelta('1h'); g=pd.date_range(D0,END,freq='6h'); return x.reindex(x.index.union(g)).ffill().reindex(g)
def gold(src='future'):
    s=pd.read_csv('/tmp/ext/gold_gcf_daily.csv',index_col=0,parse_dates=True).close if src=='future' else pd.read_csv(RAW+'y_GLD.csv',index_col=0,parse_dates=True).close
    s.index=s.index.normalize(); return cut(s.dropna())
def bill():
    s=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna(); return np.maximum(cut(s).reindex(pd.date_range('2009-01-02','2025-06-30')).ffill()/100-.0025,0)
def funding(real):
    f=pd.Series(.03,DAYS)
    if real: x=cut(pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv',index_col=0,parse_dates=True).iloc[:,0]); f.update(x.groupby(x.index.floor('D')).sum()*365)
    return f
@njit(cache=True)
def evol(p):
    o=np.full(len(p),np.nan); v=np.nan
    for i in range(1,len(p)):
        r=p[i]/p[i-1]-1; v=r*r if v!=v else LAM*v+(1-LAM)*r*r; o[i]=np.sqrt(v)
    return o
@njit(cache=True)
def book(p,sig,vol,low,tgt,ppy,ma,mode,band,cap,bk,cutf,bandrel,storm,cost):
    """One book. mode 0 original, 1 FIRST, 2 SCALE, 3 STORM, 4 EVENT, 5 band = bandrel of the larger size. Returns size held after each decision, wish, brake state, index"""
    n=len(p); H=np.zeros(n); W=np.zeros(n); B=np.zeros(n); e=k=1.; h=0.; pl=False; pb=False; sq=np.sqrt(ppy)
    for i in range(n):
        if i: e*=1+h*(p[i]/p[i-1]-1); k=max(k,e)
        b=e<(1-bk)*k; lo=ma and low[i]; f=(cutf if b else 1.)*(.5 if lo else 1.)
        w=0. if not(sig[i]>0 and vol[i]==vol[i]) else min(min(tgt/(vol[i]*sq),1.)*f,cap)
        bd=band*f if mode==2 else (min(band,bandrel*max(w,h)) if mode==5 else band)
        go=abs(w-h)>bd or (w==0 and h>0) or (ma and lo!=pl and w!=h)
        if mode in(1,3,4) and h==0 and w>0: go=True
        if mode==3 and h==0 and w>0 and b and vol[i]*sq>=storm: go=False
        if mode==4 and b!=pb and w>0: go=True
        if go: h=w
        pl=lo; pb=b; H[i]=h; W[i]=w; B[i]=b
    return H,W,B
def books(P,ma=False,mode=0,band=.2,cap=.85,bk=.15,cutf=.5,bandrel=.25,storm=1.,look=30):
    """four books on the 6-hour grid; returns their size in force from each mark to the next (4 x marks), wish, brake, trend"""
    p=np.asarray(P,float)[:-1]; n=len(p); R=[np.zeros((4,n)) for _ in range(4)]
    for h in range(4):
        q=p[h::4]; v=evol(q); s=np.zeros(len(q)); s[look:]=q[look:]>q[:-look]; m=pd.Series(q).rolling(200).mean().values; lo=np.where(m==m,q<m,False)
        o=book(q,s,v,lo,.4,365.,ma,mode,band,cap,bk,cutf,bandrel,storm,0.)
        for X,x in zip(R,(o[0],o[1],o[2],s)): X[h]=np.repeat(np.r_[0.,x],4)[4-h:][:n]
    return R
def gold_size(g,mode=0,band=.2):
    """size in force AFTER each calendar day's close (decision of one session, filled at the next close), and daily volatility"""
    c=g.reindex(pd.date_range(g.index[0],DAYS[-1])).ffill(); s=(c.rolling(50).mean()>c.rolling(200).mean()).reindex(g.index).astype(float); v=pd.Series(evol(g.values),g.index); a=g.index>=D0; q=g[a]
    # brake uses the size really held (decision of the session before)
    H=gbook(q.values,s[a].values,v[a].values,mode,band); return pd.Series(H,q.index).reindex(DAYS).ffill().fillna(0),v.reindex(DAYS).ffill()
@njit(cache=True)
def gbook(p,sig,vol,mode,band):
    n=len(p); H=np.zeros(n); e=k=1.; dec=0.; held=0.
    for i in range(n):
        if i: e*=1+held*(p[i]/p[i-1]-1); k=max(k,e)
        new=dec                      # yesterday's decision is filled at this close
        b=e<.85*k; w=0. if not sig[i]>0 else min(min(.12/(vol[i]*252**.5),1.)*(.5 if b else 1.),.85)
        if abs(w-dec)>band or (w==0 and dec>0) or(mode>0 and dec==0 and w>0): dec=w
        held=new; H[i]=held
    return H
def record(P,H,g,Gs,gv,F,tb,mult=1.,parts=False):
    """recorded account: 50/50 every day, every identified cost. Daily returns."""
    p=np.asarray(P,float); r=p[1:]/p[:-1]-1; n=len(DAYS); w=H.mean(0); q=p[:-1]; sv=np.zeros(4*n)
    for h in range(4): sv[h::4]=np.nan_to_num(evol(q[h::4]),nan=.04)
    f=np.repeat(F.values,4)/1460; six=.5*(w*r-(w-.75)*f-.01/1460-np.abs(np.diff(w,prepend=0))*(.0008+.02*sv)*mult)
    c=g.reindex(pd.date_range(g.index[0],DAYS[-1])).ffill().reindex(DAYS).values; rg=np.r_[0,c[1:]/c[:-1]-1]; G=Gs.values; G0=np.r_[0,G[:-1]]; sg=gv.fillna(.01).values; ses=DAYS.isin(g.index)
    day=(p[4::4]/p[:-1:4]-1); w0=w[::4]; R=.5*w0*day+.5*G0*rg
    x=.5*(G0*rg-np.abs(G-G0)*(.0032+.02*sg)*mult+(1-G0)*tb/365-G0*.004/365)-.5*mult*(np.abs(w0*(day-R))*(.0008+.02*sv[::4])+ses*np.abs(G0*(rg-R))*(.0032+.02*sg))
    six[3::4]+=x; d=pd.Series(np.prod(1+six.reshape(-1,4),1)-1,DAYS)
    return (d,w0,G0,day,rg) if parts else d
@njit(cache=True)
def _ref(r,X,G,rg,ses,sv,sg,f,tb,ctr,slip,fund_g,fee_g,cfund,at_fund,zt,zc,ccoin,pair):
    """refined ledger, values as shares of a moving account: coins S, contract Q, gold V, cash the rest"""
    nd=len(rg); E=1.; S=pair; Q=X[0]-S; V=0.; o=np.zeros(nd); lx=X[0]; lg=0.; E-=abs(Q)*0
    for d in range(nd):
        e0=E
        for s in range(4):
            i=4*d+s; x=X[i]
            if s==0:                                             # corrections at midnight
                if abs(S-pair*E)>zc*E: a=pair*E-S; E-=abs(a)*(ccoin+.0002+ctr); S+=a; Q-=a
                if x==lx and abs(S+Q-x*E)>zt*E: t=x*E-S-Q; E-=abs(t)*(ctr+slip+.02*sv[i]); Q+=t
            if x!=lx: t=x*E-S-Q; E-=abs(t)*(ctr+slip+.02*sv[i]); Q+=t; lx=x
            S1=S*(1+r[i]); q1=Q*r[i]; E+=S1-S+q1-Q*f[d]/1460; S=S1; Q=Q*(1+r[i])
        V1=V*(1+rg[d]); E+=(V1-V)-V*fund_g/365-at_fund*E*cfund/365+(E-S-V)*tb[d]/365; V=V1
        if G[d]!=lg or (ses[d] and abs(V-G[d]*E)>zt*E): t=G[d]*E-V; E-=abs(t)*(fee_g+slip*0+.0007+.02*sg[d]); V+=t; lg=G[d]
        o[d]=E/e0-1
    return o
def refined(P,H,g,Gs,gv,F,tb,scale=1.,at_fund=.135,pair=.375,zt=.02,zc=.0375):
    """refined form (SPEC_V2 G): contract .05%, slippage .03% + .02 x volatility, coins .05 to .10%, coin funds .25% a year, gold .05% a trade + slippage and .10% a year, zones 2 and 3.75 points, T-bills on idle money"""
    p=np.asarray(P,float); r=p[1:]/p[:-1]-1; w=H.mean(0); q=p[:-1]; sv=np.zeros(len(q))
    for h in range(4): sv[h::4]=np.nan_to_num(evol(q[h::4]),nan=.04)
    c=g.reindex(pd.date_range(g.index[0],DAYS[-1])).ffill().reindex(DAYS).values; rg=np.r_[0,c[1:]/c[:-1]-1]; sg=gv.fillna(.01).values
    return pd.Series(_ref(r,.5*w*scale,.5*Gs.values*scale,rg,DAYS.isin(g.index),sv,sg,F.values,np.asarray(tb,float),.0005,.0003,.001,.0005,.0025,at_fund*scale,zt*scale,zc*scale,.0010,pair*scale),DAYS)
def growth(x): return 100*np.expm1(np.log1p(np.asarray(x,float)).mean(-1)*365)
def fall(x):
    e=np.cumprod(1+np.asarray(x,float),-1); k=np.maximum(np.maximum.accumulate(e,-1),1); return 100*np.max(1-e/k,-1)
A,B_=T('2020-01-01'),T('2025-06-26')
