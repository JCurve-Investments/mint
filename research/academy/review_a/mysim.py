"""Independent rebuild (review_a). Own 6-hour ledger and books; nothing imported from base.py / eng.py. Data cut at 30 June 2025."""
import numpy as np,pandas as pd
from numba import njit
END=pd.Timestamp('2025-07-01'); D0=pd.Timestamp('2015-07-21'); DAYS=pd.date_range(D0,'2025-06-30'); N=len(DAYS)
def rd(f):
    x=pd.read_csv(f,index_col=0,parse_dates=True); x=x[x.index<END]; assert x.index.max()<END; return x
def real():
    a=rd('/tmp/ext/coinbase_btcusd_1h.csv'); b=rd('/tmp/ext/binance_btcusdt_1h.csv'); a.columns=b.columns=list('ohlc'); x=pd.concat([a[a.index<b.index[0]],b]).astype(float); x.index=x.index.floor('h'); x=x[~x.index.duplicated(keep='last')]
    c=x.c.reindex(pd.date_range(D0-pd.Timedelta('48h'),END-pd.Timedelta('1h'),freq='h')).ffill(); six=c.values[47::6]; assert len(six)==4*N+1   # price at 0,6,12,18 h = close of the hour before
    hi=x.h.reindex(pd.date_range(D0,END-pd.Timedelta('1h'),freq='h')).values.reshape(-1,6); hi=np.fmax(np.fmax.reduce(hi,1),np.maximum(six[1:],six[:-1]))
    g=rd('/tmp/e8/raw/y_GLD.csv').close.dropna(); g.index=g.index.normalize(); b=pd.to_numeric(rd('/tmp/ext/dtb3.csv').iloc[:,0],errors='coerce').dropna().reindex(pd.date_range('2009-01-02','2025-06-30')).ffill(); ir=np.maximum(b/100-.0025,0).reindex(DAYS).values/365
    f=rd('/tmp/ext/binance_btcusdt_funding.csv').iloc[:,0]; f=(f.groupby(f.index.floor('D')).sum()*365).reindex(DAYS)
    s=rd('/home/user/mint/research/grand3/portfolio/out/daily.csv'); kd=s['crash orders cautious'].reindex(DAYS).fillna(0).values/.1
    return dict(p=six,hi=hi,g=g,ir=ir,fund_real=f,fund=np.full(N,.03),kd=kd,res=s['fund reserve cautious'].reindex(DAYS))
@njit(cache=True)
def vol(p):
    v=np.full(len(p),np.nan); lam=.5**.05
    for i in range(1,len(p)): r2=(p[i]/p[i-1]-1)**2; v[i]=r2 if i==1 else lam*v[i-1]+(1-lam)*r2
    return np.sqrt(v)
@njit(cache=True)
def trend(q,on_raw,ref,v,target,year,half,now,brake,delay):
    """desired position after the decision at each step. on_raw: 1 on, 0 off. ref: 200-day mean (nan none). now = corrected brake. delay = steps before a decision is held."""
    n=len(q); out=np.zeros(n); wealth=top=1.; hold=0.; prev=0.; wasB=wasL=False
    for i in range(n):
        if i: wealth*=1+(out[i-2] if delay and i>1 else 0. if delay else out[i-1])*(q[i]/q[i-1]-1); top=max(top,wealth)
        B=wealth<top*(1-brake); L=half and ref[i]==ref[i] and q[i]<ref[i]; w=0.
        if on_raw[i]>0 and v[i]==v[i]: w=min(target/(v[i]*np.sqrt(year)),1.)*(.5 if B else 1.)*(.5 if L else 1.); w=min(w,.85)
        act=abs(w-hold)>.2 or (w==0 and hold>0) or (half and L!=wasL and w!=hold) or (now and w>0 and (hold==0 or B!=wasB))
        if act: hold=w
        out[i]=hold; wasB=B; wasL=L
    return out
@njit(cache=True)
def zone(q,v,look,z):
    n=len(q); s=np.zeros(n); c=0.
    for i in range(look,n):
        m=q[i]/q[i-look]-1
        if z==0: c=1. if m>0 else 0.
        elif m>z*v[i]: c=1.
        elif m<-z*v[i]: c=0.
        s[i]=c
    return s
def rmean(x,n): c=np.r_[0,np.cumsum(x)]; o=np.full(len(x),np.nan); o[n-1:]=(c[n:]-c[:-n])/n; return o
def coinbook(p,half,now,z=0.,brake=.15,start=0):
    n=(len(p)-1); W=np.zeros((4,n)); V=np.zeros(n)
    for h in range(4):
        q=p[:-1][h::4]; v=vol(q); s=zone(q,v,30,z); m=rmean(q,200)
        o=np.r_[np.zeros(start),trend(q[start:],s[start:],m[start:],v[start:],.4,365.,half,now,brake,0)]
        W[h,h:]=np.repeat(o,4)[:n-h]; V[h::4]=np.nan_to_num(v,nan=.04)
    return W.mean(0),V
def goldbook(gp,ses,half_now,cal,brake=.15):
    """gp trading-day prices with history, ses positions of these prices in calendar days (may be negative), cal calendar days"""
    full=np.full(ses[-1]-ses[0]+1,np.nan); full[ses-ses[0]]=gp; full=pd.Series(full).ffill().values; s=(rmean(full,50)>rmean(full,200)).astype(float)[ses-ses[0]]; v=vol(gp); a=ses>=0
    o=trend(gp[a],s[a],np.full(a.sum(),np.nan),v[a],.12,252.,False,half_now,brake,1); o=np.r_[0.,o[:-1]]; w=np.full(cal,np.nan); w[ses[a]]=o; w=pd.Series(w).ffill().fillna(0).values; pr=np.r_[full,np.full(max(cal-ses[-1]-1,0),full[-1])][-ses[0]:][:cal]; op=np.zeros(cal,bool); op[ses[a]]=True; return w,pr,op
@njit(cache=True)
def ledger(p,hi,wb,vb,wg,pg,op,ir,fund,kd,S,crash,k,mult,wait):
    """account by day. One coin pile, one swap, gold, crash money, bills; exchange margin D earns nothing, is swept when beyond 5%."""
    n=len(pg); Eo=np.ones(n+1); T=1.; D=C=q=g=K=0.; cx=.24*k; shut=-1; closed=0; cost=np.zeros(n+1); turn=0.
    C=S[0]*k/p[0]; T-=S[0]*k*(1.0005); 
    for i in range(4*n+1):
        d=i//4; h=i%4; P=p[i]
        if h==0 and d>0:
            K*=1+kd[d-1]; G=g*pg[d-1]; E=T+D+K+C*P+G
            if op[d-1]:
                t=.5*k*wg[d-1]*E
                if d>1 and wg[d-1]!=wg[d-2] or abs(t-G)>.02*k*E: c=abs(t-G)*.0005*mult; T-=t-G+c; g=t/pg[d-1]; cost[d]+=c/E
            Eo[d]=T+D+K+C*P+g*pg[d-1]
        if i==4*n: break
        G=g*pg[d-1] if d>0 else 0.; E=T+D+K+C*P+G; moved=False
        if h==0:
            t=S[d]*k*E-C*P
            if abs(t)>.0375*k*E and shut<0: c=abs(t)*.0009*mult; C+=t/P; T-=t+c; cost[d]+=c/E; moved=True   # .0005-.001 commission + .0002
            if abs(D)>.05*k*E: T+=D; D=0.
            u=max(min(crash*E,T+K+min(D,0.)-(max(.5*k*wg[d]*E-G,0.) if op[d] else 0.)-.01*E),0.)
            if abs(u-K)>.01*E: T-=u-K; K=u
        if shut>=0 and i>=shut: shut=-1; reopen=True
        else: reopen=False
        if shut<0:
            X=.5*k*wb[i]*E; gap=X-(C+q)*P; new=reopen or wb[i]!=(wb[i-1] if i else 0.)
            if new or moved or (h==0 and abs(gap)>.02*k*E):
                c=abs(gap)*(.0008+.02*vb[i])*mult; D-=c; q+=gap/P; cost[d]+=c/E; turn+=abs(gap)/E
        if q<0:                                                                              # squeeze: exchange coins 24% (of coins' share .64) carry the short
            x=hi[i]; col=.95*(.24/.375)*C*x+D
            if col+q*(x-P)<.01*abs(q)*x: D+=q*(x-P)-.01*abs(q)*x; q=0.; closed+=1; shut=i+(5 if wait else 1)
        D+=q*(p[i+1]-P); D-=q*P*fund[d]/1460
        T*=1+(ir[d] if T>0 else ir[d]+.05/365)/4
        if D<0: D*=1+(ir[d]+.05/365)/4
        T-=(C*P*.36*.0025+G*.001)*mult/1460
    return Eo,cost,closed,turn
def run(M,ma=True,now=True,z=0.,S=.375,op=False,crash=.1,k=1.,mult=1.,brake=.15,nob=False,nog=False,start=0,fund=None):
    f=M['fund'] if fund is None else fund; ck=(ma,now,z,brake,start); c=M.setdefault('_c',{})
    if ck not in c: c[ck]=coinbook(M['p'],ma,now,z,brake,start)
    if ('g',now,brake) not in c: c['g',now,brake]=goldbook(M['gp'],M['gs'],now,len(f),brake)
    wb,vb=c[ck]; wg,pg,o=c['g',now,brake]; n=len(f); s=np.full(n,S)
    if op: a=pd.Series(f).rolling(30,min_periods=1).mean().shift(1).fillna(.03).values; s=np.where(a>M['ir']*365,.375,.30)
    E,cst,cl,tn=ledger(M['p'],M['hi'],wb*(not nob),vb,wg*(not nog),pg,o,M['ir'],f,M['kd'],s,crash,k,mult,op); r=E[1:]/E[:-1]-1; return r,cst,cl,tn
def cagr(r): return 100*np.expm1(np.log1p(r).mean(-1)*365)
def fall(r): e=np.r_[1,np.cumprod(1+r)]; return 100*np.max(1-e/np.maximum.accumulate(e))
def equal(x,y,f):
    """x less y a year, x brought to y's swing, loan bills+1.5%"""
    q=(y-f).std(-1)/(x-f).std(-1); q=q[...,None] if np.ndim(q) else q; return cagr(f+q*(x-f)-np.maximum(q-1,0)*.015/365)-cagr(y)
def realM(fund='3%'):
    M=real(); M['gs']=(M['g'].index-D0).days.values; M['gp']=M['g'].values
    if fund=='real': M['fund']=M['fund_real'].fillna(.03).values
    return M
