"""Devil B: own power check. Real MINT base; planted streams and overlays; standard test against volatility-weighted and tail-robust tests. No import of the method team's code."""
import json, os, sys, numpy as np, pandas as pd
from scipy import stats as st
R="/tmp/e8/raw"; HERE=os.path.dirname(os.path.abspath(__file__)); END=pd.Timestamp("2025-07-01")
x=pd.read_parquet(f"{R}/t3/best.parquet").fillna(0); e=pd.read_parquet(f"{R}/t3/exposure.parquet"); px=pd.read_parquet(f"{R}/t3/px.parquet"); assert x.index.max()<END and px.index.max()<END
x=x["2015-07-20":"2025-06-30"]; m=x.best.values; hb=e.btc.reindex(x.index).fillna(0).values; rb=px.btc.reindex(x.index).fillna(0).values; T=len(m); N=500; g=np.random.default_rng(424242); L=91; G=T//L
def gain_t(b,n):
    """equal-risk gain, delta-method influence function, 91-day clusters. b,n: [N,T]"""
    mb,mn,sb,sn=b.mean(1,keepdims=True),n.mean(1,keepdims=True),b.std(1,keepdims=True),n.std(1,keepdims=True); k=sb/sn; v=36500*(mn*k-mb)
    inf=k*(n-mn)-(b-mb)+mn*k*(((b-mb)**2-sb**2)/(2*sb**2)-((n-mn)**2-sn**2)/(2*sn**2)); c=inf[:,:G*L].reshape(len(b),G,L).mean(2); return v[:,0],36500*c.std(1,ddof=1)/G**.5
def mt(d): c=d[:,:G*L].reshape(len(d),G,L).mean(2); return c.mean(1)/(c.std(1,ddof=1)/G**.5)
def ewv(d,hl=20):
    a=.5**(1/hl); v=np.empty_like(d); s=np.full(len(d),1.)*(d[:,:60]**2).mean(1)
    for t in range(d.shape[1]): v[:,t]=s; s=a*s+(1-a)*d[:,t]**2
    return np.sqrt(v)
B=np.broadcast_to(m,(N,T)); O={}
# --- streams: two kinds of truth (constant mean; mean moving with volatility), three amounts of volatility change
for vs,lab in ((.16,"method team's volatility"),(.08,"half as variable"),(0.,"constant volatility")):
    a=np.zeros(N); z=np.empty((N,T)); u=g.standard_normal((N,T))
    for t in range(T): a=.975*a+vs*u[:,t]; z[:,t]=np.exp(a)
    S=z*g.standard_t(4,(N,T))/2**.5; sd=S.std(1,keepdims=True); S=S/sd; vol=z/sd
    for truth in ("constant mean","mean follows volatility"):
        def mk(k): return S+(k/365**.5)*(1. if truth=="constant mean" else vol/np.sqrt((vol**2).mean(1,keepdims=True)))
        acc=lambda s: B+.2*m.std()*s
        ks=np.linspace(0,2.6,14); gm=[gain_t(B,acc(mk(k)))[0].mean() for k in ks]; row={}
        def tests(k):
            s=mk(k); v,se=gain_t(B,acc(s)); w=1/ewv(s); q=s*w; r=np.clip(q,-2.5,2.5); return dict(account=v/se,own_mean=mt(s),vol_weighted=mt(q),vol_weighted_robust=mt(r))
        t0=tests(float(np.interp(0,gm,ks))); crit={c:np.quantile(z_,.95) for c,z_ in t0.items()}
        for tgt in (0,.5,1,2,4):
            k=float(np.interp(tgt,gm,ks)); t1=tests(k); row[f"+{tgt}"]=dict(stream_sharpe=round(k,2),account_nominal=float((t1["account"]>1.645).mean()),account_holm226=float((t1["account"]>st.norm.isf(.05/226)).mean()),same_alarm={c:float((t1[c]>crit[c]).mean()) for c in t1})
        O[f"stream | {lab} | {truth}"]=row; print(lab,"|",truth); [print("  ",a_,b_) for a_,b_ in row.items()]
# --- overlays, planted clue on next five days, half-lives 5 and 20
v=pd.Series(rb).ewm(halflife=20,min_periods=5).std().shift(1).bfill().values; y=np.clip(rb/v,-6,6)
def clue(rho,h,hl,n=N,seed=5):
    q=np.random.default_rng(seed); c=np.r_[0,np.cumsum(y)]; F=np.zeros(T); F[:T-h]=(c[h+1:]-c[1:T-h+1])[:T-h]; F=(F-F.mean())/F.std(); phi=.5**(1/hl); X=np.empty((n,T)); X[:,0]=q.standard_normal(n); u=q.standard_normal((n,T))
    for t in range(1,T): X[:,t]=phi*X[:,t-1]+(1-phi**2)**.5*u[:,t]
    return np.clip(rho*F+(1-rho**2)**.5*X,-2.5,2.5)
legb=x.btc.values
def account(z,f,scale=1.,cost=.001,cap=True,center=False):
    zz=np.c_[np.zeros(len(z)),z[:,:-1]]
    if f=="book":
        a=.5**.5; s_=np.empty_like(z); q=np.zeros(len(z))
        for t in range(T): q=a*q+(1-a)*z[:,t]; s_[:,t]=q
        w=np.clip(np.c_[np.zeros(len(z)),s_[:,:-1]]*.10/365**.5/v,-1.5,1.5); s=w*rb-np.abs(np.diff(w,axis=1,prepend=0))*cost; return B[:len(z)]+scale*m.std()*s/s.std(1,keepdims=True)
    mult=np.clip(1+.5*zz,0,2) if f=="size" else np.where(zz<-.84,0.,1.); mult=1+scale*(mult-1); w=hb*mult; w=np.minimum(w,.85) if cap else w; return B[:len(z)]+.5*np.where(hb>1e-9,w/np.maximum(hb,1e-9)-1,0)*legb-.5*np.abs(np.diff(w-hb,axis=1,prepend=0))*cost
for h,hl in ((5,5),(20,20)):
    for rho in (0,.03,.07,.11,.15):
        z=clue(rho,h,hl); r={}
        for nm,k in {"own book 20%":dict(f="book",scale=.2),"own book 10%":dict(f="book",scale=.1),"size":dict(f="size"),"size no cost":dict(f="size",cost=0),"size no cost no cap":dict(f="size",cost=0,cap=False),"size x.25":dict(f="size",scale=.25),"filter":dict(f="filter")}.items():
            a,se=gain_t(B,account(z,**k)); r[nm]=dict(gain=round(float(a.mean()),2),found=round(float((a/se>1.645).mean()),2),rejected=round(float((a+1.645*se<=0).mean()),2))
        zz=np.c_[np.zeros(N),z[:,:-1]]; r["clue test found"]=float((mt(zz*y)>1.686).mean()); O[f"overlay horizon {h} half-life {hl} link {rho}"]=r; print(h,hl,rho,{a:(b["gain"],b["found"],b["rejected"]) if isinstance(b,dict) else b for a,b in r.items()})
json.dump(O,open(f"/tmp/work/devil_b/part_power.json","w"),indent=1)
