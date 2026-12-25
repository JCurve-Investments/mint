"""Money that moves: every minute the waiting dollars stand behind the N pairs where a sweep is most likely, judged from data up to the minute before."""
import sys; from elig import *
QD=['USDC','FDUSD','TUSD','BUSD']
def cumroll(x,n,f): return getattr(pd.DataFrame(x.T).rolling(n,min_periods=1),f)().values.T
def feats(m,nmax=None):
    Z=np.load(f"{D}min_{m}.npz"); nm=[a.replace("_","") for a in Z["names"]]; F=Z["fair"]; c=Z["close"]; v=np.nan_to_num(Z["usd"]); live=np.isfinite(F)&(cumroll(np.isfinite(c).astype(np.float32),1440,"sum")>0)
    ok,rat,v7=table(m,QD); T=lambda a,f:np.repeat(np.array(a.reindex(columns=nm).fillna(f).values.T),1440,axis=1)[:,:F.shape[1]]; live&=T(ok.astype(float),0)>.5; ratio=T(rat,1.).astype(np.float32)
    own=pd.DataFrame((c*F).T).ffill().values.T; gap=own/F-1; bh=np.where(np.isfinite(Z["busyhigh"]),Z["busyhigh"],F); bl=np.where(np.isfinite(Z["busylow"]),Z["busylow"],F)
    r15=cumroll(bh,15,"max")/cumroll(bl,15,"min")-1; r60=cumroll(bh,60,"max")/cumroll(bl,60,"min")-1; r1d=cumroll(bh,1440,"max")/cumroll(bl,1440,"min")-1
    dev=np.where(np.isfinite(c),np.abs(c-1),0).astype(np.float32); st=np.load(f"{D}state_{m}.npz")
    X=dict(r15=r15,r60=r60,r1d=r1d,dev15=cumroll(dev,15,"max"),dev60=cumroll(dev,60,"max"),dev1d=cumroll(dev,1440,"max"),under=-gap,vol1d=np.log1p(np.maximum(cumroll(v,1440,"sum"),0)),ntr=cumroll(np.isfinite(c).astype(np.float32),60,"sum")); X["ratio"]=ratio; X["shock"]=cumroll(np.where(np.isfinite(c),np.maximum(1-c,0),0),1440,"max")
    return nm,{k:np.nan_to_num(a.astype(np.float32),nan=0,posinf=0,neginf=0) for k,a in X.items()},live,st["breadth"]
def ranks(s,live):
    """rank 0 = highest score among live pairs, minute by minute"""
    s=np.where(live&np.isfinite(s),s,-np.inf); return (-s).argsort(0,kind="stable").argsort(0,kind="stable"),live.sum(0)
def at(z,nm,m):
    t0=pd.Timestamp(m+"-01").timestamp(); ix={n:i for i,n in enumerate(nm)}; i=np.array([ix.get(p,-1) for p in z.pair]); j=((z.t.values-t0)//60).astype(int)-1; return i,j      # last finished minute before the fill
