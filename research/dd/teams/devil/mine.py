"""Devil's Advocate: own rebuild of MINT from raw files. Nothing imported from dd.py."""
import numpy as np, pandas as pd, json, glob, zipfile, io, os
R="/tmp/e8/raw/"; END=pd.Timestamp("2025-07-01"); S0=pd.Timestamp("2015-10-01")
def rawbtc():
    f="/tmp/work/devil/btc.parquet"
    if os.path.exists(f): return pd.read_parquet(f).px
    c=pd.DataFrame(json.load(open(R+"cb.json"))).drop_duplicates(0); a=pd.Series(c[4].astype(float).values,pd.to_datetime(c[0],unit="s")+pd.Timedelta("1h")).sort_index()
    L=[]
    for z in sorted(glob.glob(R+"spot/BTCUSDT-1h-*.zip")):
        Z=zipfile.ZipFile(z); d=pd.read_csv(io.BytesIO(Z.read(Z.namelist()[0])),header=None); d=d[pd.to_numeric(d[0],errors="coerce").notna()]; t=d[0].astype("int64"); t=np.where(t>10**14,t//10**6,t//1000); L.append(pd.Series(d[4].astype(float).values,pd.to_datetime(t,unit="s")+pd.Timedelta("1h")))
    b=pd.concat(L).sort_index(); s=pd.concat([a[a.index<b.index[0]],b]); s=s[~s.index.duplicated()]; g=pd.date_range("2015-07-21",END,freq="6h"); s=s[s.index<=END]; s=s.reindex(s.index.union(g)).ffill().reindex(g); s.to_frame("px").to_parquet(f); return s
def ew(r,half=20):
    l=.5**(1/half); v=np.nan; o=np.empty(len(r))
    for i,x in enumerate(r):
        if x==x: v=x*x if v!=v else l*v+(1-l)*x*x
        o[i]=v
    return np.sqrt(o)
def onebook(p,sig,size,mult=None,band=.2,cap=.85):
    n=len(p); w=np.zeros(n); e=k=1.; h=0.; last=1.
    for i in range(n):
        if i: e*=1+h*(p[i]/p[i-1]-1); k=max(k,e)
        m=1. if mult is None else mult[i]; t=0. if not sig[i] or size[i]!=size[i] else min(size[i]*m*(.5 if e<.85*k else 1),cap)
        if (t==0 and h>0) or abs(t-h)>band or (m!=last and t>0): h=t
        last=m; w[i]=h
    return w
def btcbooks(s,rule=None,look=30):
    """list of 4 Series (own hour marks) and the average on the 6-hour grid"""
    W=[]; V=[]
    for h in (0,6,12,18):
        q=s[s.index.hour==h]; q=q[q.index<END]; r=q.pct_change().values; v=ew(r); sg=(q>q.shift(look)).values; w=onebook(q.values,sg,np.minimum(.4/(v*365**.5),1),None if rule is None else rule(q)); W.append(pd.Series(w,q.index)); V.append(pd.Series(v,q.index))
    g=s.index[:-1]; return pd.concat([w.reindex(g).ffill().fillna(0) for w in W],axis=1), pd.concat(V).sort_index().reindex(g)
def state(n=200,low=.5): return lambda q: np.where(q.values<q.rolling(n).mean().values,low,1.)
def rawgold(src="GCF"): d=pd.read_csv(R+f"b1/{src}.csv",parse_dates=["date"]).set_index("date"); x=d.adj if src=="GLD" else d.close; x=x[x>0].dropna(); return x[(x.index<END)&(x.index>="2013-01-01")]
def goldbook(g,cal=True):
    """decision at each session close; fill at the next close. Averages over calendar days (last known close)."""
    c=g.reindex(pd.date_range(g.index[0],g.index[-1])).ffill(); s=(c.rolling(50).mean()>c.rolling(200).mean()).reindex(g.index).values; v=ew(g.pct_change().values); return g,s,np.minimum(.12/(v*252**.5),1),v
def tb(): s=pd.read_csv(R+"t3/dtb3.csv",index_col=0,parse_dates=True).iloc[:,0]; return (pd.to_numeric(s,errors="coerce").dropna()/100)
def sim(s,W,V,gold,mult=1.,fund=.03,goldlate=0,start="2015-07-21",reset=True,wgover=None):
    """Real dollars: positions drift, are reset to target at 00:00 (Bitcoin) and at session closes (gold), and every dollar traded pays. goldlate=1 books gold a day late as dd.py does."""
    g,sg,sz,gv=gold; m=g.index>="2015-07-20" ; gg=g[m]; dec=onebook(gg.values,sg[m],sz[m]) if wgover is None else wgover[m]; held=np.r_[0.,dec[:-1]]      # target in force after this close
    at={d+pd.Timedelta(days=1+goldlate):i for i,d in enumerate(gg.index)}; T=tb(); T=T.reindex(pd.date_range("2015-01-01",END)).ffill().shift(1).values; t0=pd.Timestamp("2015-01-01")
    w=W.mean(axis=1).values; p=s.values; v=np.nan_to_num(V.values,nan=.04); E=1.; B=G=0.; tg=0.; O={}; prev=1.; wl=0.; tick=s.index; A=np.zeros(4)
    for i in range(len(p)):
        t=tick[i]
        if i:
            r=p[i]/p[i-1]-1; E+=B*r; A[0]+=B*r/prev; B*=1+r; f=(-(w[i-1]-.75)*fund-.01)*.5*E/1460; E+=f; 
        if t.hour==0:
            j=at.get(t)
            if j is not None and j>0:
                r=gg.values[j]/gg.values[j-1]-1; E+=G*r; G*=1+r; tg=held[j]; x=.5*tg*E; E-=abs(x-G)*(.0032+.02*gv[m][j])*mult; G=x
            if i: E+=((.5*E-G)*max(T[(t-t0).days-1],0)-G*.004)/365; O[t-pd.Timedelta(days=1)]=E/prev-1; prev=E
        if i<len(p)-1 and (w[i]!=wl or (t.hour==0 and reset)): x=.5*w[i]*E; E-=abs(x-B)*(.0008+.02*v[i])*mult; B=x; wl=w[i]
    return pd.Series(O)[S0:]
def cash(ix): T=tb().reindex(pd.date_range("2015-01-01",END)).ffill().shift(1); return (T/365).reindex(ix)
def mdd(x): e=np.cumprod(1+np.asarray(x,float),-1); pk=np.maximum(np.maximum.accumulate(e,-1),1); return (1-e/pk).max(-1)
def cagr(x): return np.expm1(np.log1p(np.asarray(x,float)).mean(-1)*365)
def st(x): return dict(cagr=round(100*cagr(x),2),sh=round(x.mean()/x.std()*365**.5,3),fall=round(100*mdd(x),2),worst=round(-100*x.min(),2))
def bidx(n,B=1000,L=91,seed=77): a=np.random.default_rng(seed).integers(0,n-L+1,(B,n//L)); return (a[...,None]+np.arange(L)).reshape(B,-1)
def rpf(x,c): return 365*(np.log1p(x)-np.log1p(c)).mean(-1)/mdd(x)
def gain(a,q,B=1000,L=91,seed=77,c=None):
    """paired redraws at equal volatility: point, median gain, error, p, typical falls"""
    c=cash(q.index).values if c is None else c; a=np.asarray(a,float); q_=np.asarray(q,float); z=c+(a-c)*q_.std()/a.std(); j=bidx(len(q_),B,L,seed); A,Q,C=z[j],q_[j],c[j]; d=rpf(A,C)-rpf(Q,C); return dict(point=round(rpf(z,c)-rpf(q_,c),3),gain=round(float(np.median(d)),3),se=round(d.std(),3),p=round(float((d<=0).mean()),3),eqvol=round(36500*(z-q_).mean(),2),eqse=round(36500*(A-Q).mean(1).std(),2),falls=[round(100*float(np.median(mdd(t))),1) for t in (A,Q)])
def resize(a,c,k,sp=.015): return c+k*(a-c)-max(k-1,0)*sp/365
def root(f,t,lo=.02,hi=6.):
    for _ in range(45):
        m=(lo+hi)/2; lo,hi=(m,hi) if f(m)<t else (lo,m)
    return lo
