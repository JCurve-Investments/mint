import sys; sys.path.insert(0,"."); from queue_ticks import *
def one(f):
    b=pd.read_csv(f,usecols=["best_bid_price","best_ask_price","transaction_time"],dtype=float).sort_values("transaction_time",kind="stable"); a=pd.read_csv(f.replace("bookTicker","aggTrades")).sort_values("transact_time",kind="stable")
    bt=b.transaction_time.values.astype(np.int64);B=b.best_bid_price.values;A=b.best_ask_price.values;tt=a.transact_time.values.astype(np.int64);tp=a.price.values.astype(float);d0=bt[0]//86400000*86400000;at=lambda t:max(np.searchsorted(bt,t,side="right")-1,0);R=[]
    for t in range(d0+18000000,d0+86400000-2000000,300000):
        g=1 if A[at(t)]>A[at(t-14400000)] else -1; r={"day":f[-14:-4]}
        for s in (-10,-5,-2,0,2,5,10,20,30):
            i=at(t+1000*s); lim=B[i] if g>0 else A[i]; now=A[i] if g>0 else B[i]; u,v=np.searchsorted(tt,[t,t+1800000]); w=tp[u:v]<lim if g>0 else tp[u:v]>lim; e=at(t+1800000); ex=lim if w.any() else (A[e] if g>0 else B[e]); r[s]=1e4*g*(now-ex)/now
            if s==0:
                u=np.searchsorted(tt,t+60000); w=tp[u:v]<lim if g>0 else tp[u:v]>lim; ex=lim if w.any() else (A[e] if g>0 else B[e]); r["late1"]=1e4*g*(now-ex)/now
        R.append(r)
    return pd.DataFrame(R)
if __name__=="__main__":
    F=sorted(glob.glob(R+"/*bookTicker*.zip"))
    with ProcessPoolExecutor(3) as ex: X=pd.concat(ex.map(one,F))
    print(len(X),X.drop(columns="day").mean().round(3).to_dict()); print("se",X.groupby("day").mean().std().div(24**.5).round(3).to_dict())
