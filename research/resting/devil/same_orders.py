"""Same orders (same minute, same side) on Binance ticks, on Binance ticks squeezed into minutes, and on Kraken minutes."""
import glob, numpy as np, pandas as pd, sys
from concurrent.futures import ProcessPoolExecutor
from trend import load, run
def day(f):
    b=pd.read_csv(f,usecols=["best_bid_price","best_ask_price","transaction_time"]).sort_values("transaction_time",kind="stable"); a=pd.read_csv(f.replace("bookTicker","aggTrades"),usecols=["price","quantity","transact_time"]).sort_values("transact_time",kind="stable")
    bt,B,A=b.transaction_time.values,b.best_bid_price.values,b.best_ask_price.values; tt,tp=a.transact_time.values,a.price.values; d0=bt[len(bt)//2]//86400000*86400000; at=lambda t:max(np.searchsorted(bt,t,side="right")-1,0); R=[]
    lo=pd.Series(tp).groupby(tt//60000).agg(["min","max","last"]); O=[]
    for t in range(d0+4*3600000,d0+86400000-1900000,600000):
        i=at(t);e=at(t+1800000)
        if bt[i]<t-5000: continue
        for g in (1,-1):
            lim,now,en=(B[i],A[i],A[e]) if g>0 else (A[i],B[i],B[e]); u,v=np.searchsorted(tt,[t,t+1800000]); w=(tp[u:v]<lim) if g>0 else (tp[u:v]>lim); s=1e4*g*(now-(lim if w.any() else en))/now
            m=lo.loc[t//60000:t//60000+29]; pc=lo["last"].get(t//60000-1,np.nan); x=m["min"].values.copy() if g>0 else m["max"].values.copy(); x[0]=min(x[0],pc) if g>0 else max(x[0],pc); z=(x<lim).any() if g>0 else (x>lim).any(); s2=1e4*g*(now-(lim if z else en))/now
            O.append((t//1000,g,s,w.any(),s2,z,1e4*(A[i]/B[i]-1),1e4*g*(((A[e]+B[e])/(A[i]+B[i]))-1)))
    return pd.DataFrame(O,columns="t g tick ftick minute fmin spread drift".split())
if __name__=="__main__":
    F=[f for f in sorted(glob.glob("/tmp/w/bk/*bookTicker*.zip"))]
    with ProcessPoolExecutor(3) as ex: X=pd.concat(ex.map(day,F),ignore_index=True)
    d=load("PF_XBTUSD")
    K=run(d,X.t.values,X.g.values,delay=0,mode="study"); K2=run(d,X.t.values,X.g.values,delay=0,mode="noopen")
    Z=X.merge(K[["t","g","s","f","spread"]].rename(columns=dict(s="kraken",f="fk",spread="spk")),on=["t","g"]).merge(K2[["t","g","s"]].rename(columns=dict(s="kraken_noopen")),on=["t","g"]); y=Z.t//86400
    print("orders",len(X),len(Z),"days",y.nunique())
    for c in ("tick","minute","kraken","kraken_noopen","ftick","fmin","fk","spread","spk"): m=Z.groupby(y)[c].mean(); print(c,round(float(Z[c].mean()),3),"se",round(float(m.std()/len(m)**.5),3))
    q=Z.kraken-Z.tick; m=q.groupby(y).mean(); print("kraken-binance",q.mean(),m.std()/len(m)**.5)
    a,k,c=d; dd=pd.to_datetime(k.index,unit="s").floor("D"); v=np.log((k.bid+k.ask)/2).diff().groupby(dd).std()*1e4*1440**.5; sel=pd.to_datetime(sorted((y*86400).unique()),unit="s"); print("daily vol bp: these days",v.reindex(sel).mean(),"all",v.mean())
