"""Devil's Advocate: trend orders, Kraken minutes, own code."""
import numpy as np, pandas as pd, sys
W="/tmp/w/d/"
def load(s):
    k=pd.read_parquet(W+f"book_{s}.parquet").drop_duplicates("t").set_index("t").sort_index(); c=pd.read_parquet(W+f"trade_{s}.parquet").drop_duplicates("t").set_index("t").sort_index(); ix=np.arange(k.index[0],k.index[-1]+60,60); return ix[0],k.reindex(ix),c.reindex(ix)
def run(s,times,sides=None,wait=30,mode="study",delay=1):
    a,k,c=load(s) if isinstance(s,str) else s; B,A=k.bid.values,k.ask.values; o,h,l,v,cl=(c[x].values for x in "ohlvc"); R=[]
    for j,t in enumerate(times):
        i=(t-a)//60+delay
        if i<1500 or i+wait+1>=len(B) or not np.isfinite([B[i],A[i],B[i+wait],A[i+wait],cl[i-1441],cl[i-1]]).all(): continue
        g=(1 if cl[i-1]>cl[i-1441] else -1) if sides is None else sides[j]; lim=B[i] if g>0 else A[i]; now=A[i] if g>0 else B[i]
        L=l[i:i+wait].copy(); H=h[i:i+wait].copy(); L[~(v[i:i+wait]>0)]=np.inf; H[~(v[i:i+wait]>0)]=-np.inf
        fake=(o[i]<lim) if g>0 else (o[i]>lim)        # previous close already beyond the limit: first-minute "fill" can be the carried open
        ext=L if g>0 else H
        if mode=="noopen" and fake and ext[0]==o[i]: ext[0]=np.inf if g>0 else -np.inf
        if mode=="deep": lim2=lim*(1-g*1e-4*float(sys.argv[1] if len(sys.argv)>1 else 1))
        else: lim2=lim
        if mode=="nofirst": ext[0]=np.inf if g>0 else -np.inf
        w=(ext<lim2) if g>0 else (ext>lim2); f=bool(w.any()); ex=lim if f else (A[i+wait] if g>0 else B[i+wait]); R.append((t,g,1e4*g*(now-ex)/now,f,1e4*(A[i]/B[i]-1),fake,int(f and np.argmax(w)==0)))
    return pd.DataFrame(R,columns="t g s f spread fake first".split())
if __name__=="__main__":
    for s in ("PF_XBTUSD","PF_ETHUSD"):
        d=load(s); a,k,c=d; B=k.bid.values; print(s,"book missing",np.isnan(B).mean(),"bid and ask both unchanged from last minute",float(((k.bid.diff()==0)&(k.ask.diff()==0)).mean()),"zero volume minutes",float((~(c.v>0)).mean()),"open==prev close",float((c.o==c.c.shift()).mean()))
        T=np.arange((a//21600+5)*21600,k.index[-1]-7200,21600)
        for m in ("study","noopen","deep","nofirst"):
            X=run(d,T,mode=m); se=X.groupby(X.t//(28*86400)).s.agg(["sum","size"]); e=(((se["sum"]-X.s.mean()*se["size"])**2).sum())**.5/len(X); print(m,"before fees %.2f (%.2f) fill %.3f after fees %.2f spread %.2f fake-open %.3f first-min fills %.3f"%(X.s.mean(),e,X.f.mean(),X.s.mean()+3*X.f.mean(),X.spread.mean(),X.fake.mean(),X["first"].mean()))
        X=run(d,T); print("by hour",{h:round(float(v),2) for h,v in X.groupby(X.t//3600%24).s.mean().items()},"by half-year",{str(h):round(float(v),2) for h,v in X.groupby(pd.to_datetime(X.t,unit="s").dt.to_period("Q")).s.mean().items()})
        X=run(d,np.arange(T[0],T[-1],3600)); print("hourly orders before fees",X.s.mean(),X.f.mean(),len(X)); 
