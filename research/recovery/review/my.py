"""Independent reviewer code. Reads only raw files that end 2025-06-30; never imports the study's lib/engine loaders."""
import glob, json, zipfile, numpy as np, pandas as pd
from scipy.special import ndtr
from scipy import stats as st
RAW="/tmp/e8/raw"; D=pd.Timedelta(days=1); LOCK=pd.Timestamp("2025-07-01")
def hourly(d):
    L=[]
    for f in sorted(glob.glob(d+"/*.zip")):
        z=zipfile.ZipFile(f)
        for ln in z.open(z.namelist()[0]).read().decode().splitlines():
            x=ln.split(",")
            if x[0].isdigit(): L.append((int(x[0])//(1000 if len(x[0])>14 else 1),float(x[4])))
    s=pd.Series(dict(L)).sort_index(); s.index=pd.to_datetime(s.index,unit="ms")+pd.Timedelta(hours=1)
    assert s.index.max()<=LOCK; return s
def dayvar(s,fill):
    s=s.reindex(pd.date_range(s.index[0],s.index[-1],freq="h"))
    if fill: s=s.ffill(limit=6)
    r=np.log(s).diff()**2; lab=r.index.ceil("D"); g=r.groupby(lab); v=g.sum(); v[g.count()<20]=np.nan; return v
def impvol(p,F,K,T,call):
    a,b=np.full(len(p),.02),np.full(len(p),6.)
    def bs(s):
        q=s*np.sqrt(T); d1=np.log(F/K)/q+q/2; c=F*ndtr(d1)-K*ndtr(d1-q); return np.where(call,c,c-F+K)
    bad=(p<=bs(a))|(p>=bs(b))
    for _ in range(45):
        m=(a+b)/2; lo=bs(m)<p; a=np.where(lo,m,a); b=np.where(lo,b,m)
    m=(a+b)/2; m[bad]=np.nan; return m
def options(file,spot):
    R=[]
    for ln in open(file):
        d,n,x=json.loads(ln); _,e,K,cp=n.split("-")
        for t,c,v in x: R.append((d,e,float(K),cp=="C",t,c,v))
    o=pd.DataFrame(R,columns="d e K call t c v".split()); o.d=pd.to_datetime(o.d); o["u"]=pd.to_datetime(o.t,unit="ms")+pd.Timedelta(hours=1)
    assert (o.u<=o.d).all() and o.d.max()<=LOCK
    o["S"]=o.u.map(spot); o["T"]=(pd.to_datetime(o.e,format="%d%b%y")+pd.Timedelta(hours=8)-o.u)/pd.Timedelta(days=365); o=o.dropna()
    near=o[(o.K/o.S-1).abs()<.06] if "skew" in file else o
    m=near[near.call].merge(near[~near.call],on=["d","K","u"]); m["b"]=m.K/(1-(m.c_x-m.c_y))/m.S_x
    b=m.groupby("d").b.median(); b=b[(b>.95)&(b<1.1)].reindex(pd.date_range(o.d.min(),o.d.max())); b=b.fillna(b.rolling(5,min_periods=1).median()).fillna(1)
    o["F"]=o.S*o.d.map(b); o["iv"]=impvol((o.c*o.F).values,o.F.values,o.K.values,o["T"].values,o.call.values); return o.dropna()
def wmed(q):
    q=q.sort_values("iv"); c=q.v.cumsum().values; return q.iv.values[(c<c[-1]/2).sum()]
def med(o): return o.groupby("d")[["iv","v"]].apply(wmed)
QL=lambda y,f:y/f-np.log(y/f)-1
def fit(X,y): b=np.linalg.lstsq(X,np.log(y),rcond=None)[0]; return b,np.mean(y/np.exp(X@b))
def wf(X,y,start=500,h=5,every=30,mode="refit",ridge=0,window=None):
    X=np.c_[np.ones(len(y)),X]; f=np.full(len(y),np.nan); b0=None
    for i in range(start,len(y)):
        if (i-start)%every==0:
            t=np.arange(0 if window is None else max(0,i-h+1-window),i-h+1)
            if mode=="refit" or b0 is None: b,k=fit(X[t],y[t])
            if b0 is None: b0,k0=b,k
            if mode=="scale": b=b0; k=np.mean(y[t]/np.exp(X[t]@b0))
        f[i]=k*np.exp(X[i]@b)
    return f
def feats(rv,atm):
    d=pd.DataFrame({"rv":rv}); 
    for n in (1,5,22,60): d[f"h{n}"]=np.log(d.rv.rolling(n).mean())
    d["k3"]=np.log(atm.reindex(d.index).ffill(limit=3)/np.sqrt(d.rv.rolling(20).mean()*365)); d["y"]=d.rv.rolling(5).mean().shift(-5); return d
def boot(d,L=91,B=10000,seed=7):
    d=np.asarray(d,float); n=len(d); g=np.random.default_rng(seed); c=np.r_[0,np.cumsum(np.r_[d,d])]; k=int(np.ceil(n/L)); a=g.integers(0,n,(B,k)); s=(c[a+L]-c[a]).sum(1)/(k*L)  # circular
    return dict(gain=d.mean(),se=s.std(),p=float((s-d.mean()>=d.mean()).mean()))
def nw(d,L=91):
    d=np.asarray(d,float); e=d-d.mean(); n=len(d); v=e@e/n+2*sum((1-j/(L+1))*(e[j:]@e[:-j])/n for j in range(1,L+1)); return d.mean()/np.sqrt(v/n)
