import sys; sys.path.insert(0,"/home/user/wt/e8/research/ideal/v1")
from my import *
import csv,io
import v1 as V      # pure functions only: no data file is read on import
F=V.F; CAP=.85; HOURS=(0,6,12,18); ann=365**.5
cb={pd.Timestamp(x[0],unit="s")+pd.Timedelta(hours=1):float(x[4]) for x in json.load(open("/home/user/wt/e8/research/ideal/filter/data/cb.json")) if pd.Timestamp(x[0],unit="s")<pd.Timestamp("2017-08-17")}
s=pd.concat([pd.Series(cb),hourly(RAW+"/spot")[pd.Timestamp("2017-08-17 01:00"):]]).sort_index(); s=s[~s.index.duplicated()]
p=s.reindex(pd.date_range("2015-07-21",LOCK,freq="6h"),method="ffill"); BASE=V.signal
on_sig=lambda q:BASE("A0","btc",q.values[None])[0]>0
def book(h,sig=None,cm=1.,band=.2,on_change=None):
    q=p[p.index.hour==h]; x=q.values[None]; f=None if sig is None else np.asarray(sig(q),float); V.signal=(lambda r,a,y:BASE(r,a,y)) if f is None else (lambda r,a,y:f[None])
    try: H,_,C,_=V.leg("btc",x,np.ones_like(x,bool),0*x,0*x,"A0",cost_mult=cm,band=band,cap=CAP,on_change=(f is not None) if on_change is None else on_change)
    finally: V.signal=BASE
    H=pd.Series(H[0],q.index); ho=H.reindex(p.index).ffill().shift(1).fillna(0); ref=q.reindex(p.index).ffill().shift(1); return (ho*p.diff()/ref).fillna(0)-pd.Series(C[0],q.index).reindex(p.index).fillna(0)-ho*.03/1460
day=lambda z:z.groupby((z.index-pd.Timedelta(seconds=1)).normalize()).sum()
def books(sig=None,a="2015-10-01",z="2025-06-30",**k): return pd.concat([day(book(h,sig,**k)) for h in HOURS],axis=1).mean(axis=1)[a:z]
sh=lambda x:x.mean()/x.std()*ann
def gain(x,y): return 100*(sh(y)-sh(x))*x.std()*ann
def gboot(x,y,L=91,B=4000):
    x,y=np.asarray(x),np.asarray(y); n=len(x); g=np.random.default_rng(3); a=g.integers(0,n,(B,int(np.ceil(n/L)))); M=[]
    for v in (x,x*x,y,y*y): c=np.r_[0,np.cumsum(np.r_[v,v])]; M.append((c[a+L]-c[a]).sum(1)/(a.shape[1]*L))
    sx,sy=np.sqrt(M[1]-M[0]**2),np.sqrt(M[3]-M[2]**2); b=100*ann*ann*(M[2]/sy-M[0]/sx)*sx; return b.std()
def rep(nm,a,b): print(f"{nm:60s} gain={gain(a,b):+.2f} se={gboot(a,b):.2f}")
base=books(); print("base sharpe",sh(base),"(study 1.657)")
if __name__=="__main__":
    # trades
    l=np.log(p.values); T=[]
    for h in HOURS:
        q=p[p.index.hour==h]; o=on_sig(q); e=np.flatnonzero(np.diff(np.r_[0,o.astype(int),0]))
        for a,b in zip(e[::2],e[1::2]):
            i,j=p.index.get_loc(q.index[a]),p.index.get_loc(q.index[min(b,len(q)-1)])
            if j>i and p.index[i]>=pd.Timestamp("2015-10-01"): T.append((p.index[i],l[i:j+1]-l[i]))
    print("trades",len(T)); steps=sum(len(t[1])-1 for t in T); beh=np.concatenate([t[1][:-1] for t in T]); W=np.concatenate([np.diff(t[1])*400 for t in T]); mo=np.concatenate([[str(t[0])[:7]]*(len(t[1])-1) for t in T]); first=np.concatenate([np.r_[True,np.zeros(len(t[1])-2,bool)] for t in T])
    print("steps",steps,"counted 'behind' by study",(beh<=0).mean(),"of which the entry step itself",(first).sum()/(beh<=0).sum()); print("return/day: ahead",W[beh>0].mean(),"study-behind",W[beh<=0].mean(),"truly behind",W[beh<0].mean(),"entry step",W[first].mean(),"true share behind",(beh<0).mean())
    def diffse(u,v,w): 
        a,b=w[u].mean(),w[v].mean(); inf=np.where(u,(w-a)/u.sum(),0)-np.where(v,(w-b)/v.sum(),0); g=pd.Series(inf).groupby(mo).sum(); return a-b,np.sqrt((g**2).sum())
    print("ahead minus truly behind (month clustered)",diffse(beh>0,beh<0,W))
    for k,n in ((2,"12h"),(4,"1d"),(20,"5d")): x=np.array([t[1][k] if len(t[1])>k else t[1][-1] for t in T]); y=np.array([t[1][k] for t in T if len(t[1])>k+1]); print(n,"average move since buy: all trades %.2f%%, only if up %.2f%% (study's 'waiting pays')"%(100*x.mean(),100*y[y>0].mean()))
    def behind(q,f=.5):
        o=on_sig(q); v=q.values; r=np.zeros(len(v)); w=False
        for i in range(len(v)):
            if o[i] and not w: e0=v[i]
            r[i]=o[i]*(f if v[i]<(e0 if o[i] else 0) else 1); w=o[i]
        return r
    b=books(behind); rep("R3 bitcoin (study +0.91)",base,b); rep("  no trading costs",books(cm=0),books(behind,cm=0))
    # permission: how much does the 0.2 band block a volatility forecast (d5)
    r2=np.log(s.reindex(pd.date_range(s.index[0],LOCK,freq="h"))).diff()**2; rv=r2.groupby(r2.index.ceil("D")).sum(); fut=rv.rolling(5).mean().shift(-5)
    def pf(src,T_=.4):
        def f(q): r=q.pct_change(); e=np.sqrt((r**2).ewm(halflife=20,adjust=False).mean()*365).values; n=np.sqrt(src.reindex(q.index.normalize()).values*365); return on_sig(q)*np.nan_to_num(np.where(np.isfinite(n),np.clip(T_/n,0,1)/np.clip(T_/e,0,1),1),nan=1)
        return f
    A,Z="2020-10-15","2025-06-20"
    for band in (.2,.05,0.): rep(f"d5 perfect 5-day volatility foresight, band {band}",books(a=A,z=Z,band=band),books(pf(fut),A,Z,band=band,on_change=False))
    for band in (.2,.05): rep(f"  same, full history 2015-10 on, band {band}",books(z=Z,band=band),books(pf(fut),"2015-10-01",Z,band=band,on_change=False))
    # planner
    src=open("/home/user/wt/e8/research/eight/run.py").read(); i=src.index("def plan_policy"); exec(src[i:src.index("def exits")],globals()); f0=pd.Timestamp("2017-01-01"); a0=books(a="2017-01-01")
    def pl(**k):
        def f(q): o=plan_policy(q.values,0,.0209,q.index,f0,**k); return np.where(np.isnan(o),on_sig(q).astype(float),o)
        return f
    rep("S1 planner (study -4.20)",a0,books(pl(),"2017-01-01")); rep("R6a prior 0 + cash (study -8.13)",a0,books(pl(prior=0.,cash=.6*.025/365),"2017-01-01")); rep("  cash only, old prior",a0,books(pl(cash=.6*.025/365),"2017-01-01")); rep("  prior 0 only",a0,books(pl(prior=0.),"2017-01-01"))
    sh_=[]
    for h in HOURS:
        q=p[p.index.hour==h]; o=plan_policy(q.values,0,.0209,q.index,f0); on=on_sig(q); k=np.isfinite(o); sh_.append(pd.DataFrame({"y":q.index.year[k],"on":on[k],"s":o[k]}))
    print("planner share when trend off, by year\n",pd.concat(sh_).query("~on").groupby("y").s.mean().round(2).to_dict()); print("S1 off-trend holdings cost: planner forced to 0 when trend off:"); rep("  S1 x trend",a0,books(lambda q:pl()(q)*on_sig(q),"2017-01-01"))
