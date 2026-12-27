"""Kraken, step B. usage: kr2.py cand  (list possible fills, from Binance bars as a coarse sieve, no outcome)   kr2.py price  (H3: Kraken's own trades around each)"""
import sys,os,glob,json,io,zipfile,subprocess,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
from kridx import get,D
S=set(json.load(open("/home/user/w/data/r3/principle/list_spot.json"))); I=json.load(open(D+"kr_idx.json")); NM={"XBT":"BTC","XDG":"DOGE"}
def kl(sym,iv,per,mon):
    k="monthly" if mon else "daily"
    for _ in range(3):
        r=subprocess.run(["curl","-s","-m","60","-w","%{http_code}",f"https://data.binance.vision/data/spot/{k}/klines/{sym}/{iv}/{sym}-{iv}-{per}.zip"],capture_output=True).stdout
        if r[-3:]==b"404": return None
        if r[-3:]==b"200":
            try: z=zipfile.ZipFile(io.BytesIO(r[:-3])); x=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,2,3]).values.astype(float); t=x[:,0]/(1e6 if x[0,0]>1e14 else 1e3); return np.column_stack([t,x[:,1],x[:,2]])
            except Exception: pass
    return None
def sieve(x,sec,A,Qa):
    """rows whose price is over 4.5% under the highest value of this and the previous bar"""
    def two(a,c,f): s=pd.Series(a[:,c],index=(a[:,0]//sec).astype(int)); s=s[~s.index.duplicated()]; k=(x.t.values//sec).astype(int); return f(s.reindex(k).values,s.reindex(k-1).values)
    hi=two(A,1,np.fmax); lo=two(Qa,2,np.fmin) if Qa is not None else 1.; return x[x.p.values<.955*hi/lo]
if __name__=="__main__" and sys.argv[1]=="cand":
    MS=[str(p) for p in pd.period_range("2023-01","2025-06",freq="M")]; R=[]; ex=ThreadPoolExecutor(8); QS={"GBP":"GBPUSDT","EUR":"EURUSDT","AUD":"AUDUSDT","XBT":"BTCUSDT","ETH":"ETHUSDT"}
    def hours(sym): v=[a for a in ex.map(lambda m:kl(sym,"1h",m,True),MS) if a is not None]; return np.vstack(v) if v else None
    Qh={q:hours(s) for q,s in QS.items()}; H={}; day={}
    def mins(sym,d):
        if (sym,d) not in day: day[sym,d]=kl(sym,"1m",d,False)
        return day[sym,d]
    for f in sorted(glob.glob(D+"kr/*.parquet")):
        b,q=os.path.basename(f)[:-8].split("_"); sym=NM.get(b,b)+"USDT"
        if sym not in S: print("not on Binance",b); continue
        if sym not in H: H[sym]=hours(sym)
        if H[sym] is None: continue
        X=pd.read_parquet(f).sort_values("t"); x=X[X.sell&(X.t>X.t.min()+7*86400)]; x=x[x.t<1751328000]
        if not len(x): continue
        x=sieve(x,3600,H[sym],Qh.get(q)); n1=len(x); K=[]
        x=x.assign(d=pd.to_datetime(x.t,unit="s").dt.strftime("%Y-%m-%d")); ds=sorted(set(x.d)); list(ex.map(lambda d:mins(sym,d),ds)); [mins(QS[q],d) for d in ds if q in QS]
        for d,g in x.groupby("d"):
            a=mins(sym,d); w=mins(QS[q],d) if q in QS else None
            if a is None or (q in QS and w is None): continue
            K.append(sieve(g,60,a,w))
        k=pd.concat(K) if K else x.iloc[:0]; print(b,q,len(X),n1,len(k),flush=True); R.append(k.assign(b=b,q=q))
        for z in [z for z in day if z[0]==sym]: day.pop(z)
    R=pd.concat(R); R.to_parquet(D+"kr_cand.parquet"); print(len(R),"trades,",R.assign(m=R.t//60).groupby(["b","q","m"]).ngroups,"minutes")
def around(key,a,b,cap=6):
    """trades of one pair from a to b seconds"""
    out=[]; s=int(a*1e9)
    for _ in range(cap):
        r=get(f"Trades?pair={key}&count=1000&since={s}")
        if not r: break
        x=r[[k for k in r if k!="last"][0]]; out+=[(float(y[2]),float(y[0]),y[3]=="s",y[6]) for y in x]
        if len(x)<1000 or out[-1][0]>b: break
        s=int(r["last"])
    return np.array([(t,p,s,i) for t,p,s,i in out],float).reshape(-1,4)
if __name__=="__main__" and sys.argv[1]=="price":
    C=pd.read_parquet(D+"kr_cand.parquet"); QK={"USDT":"USDTZUSD","USDC":"USDCUSD","GBP":"ZGBPZUSD","EUR":"ZEURZUSD","AUD":"AUDUSD","XBT":"XXBTZUSD","ETH":"XETHZUSD"}; f=D+"kr_fills.json"; O=json.load(open(f)) if os.path.exists(f) else []; done={(r["b"],r["q"],r["ev"]) for r in O}; EV=[]
    for (b,q),g in C.sort_values("t").groupby(["b","q"]):
        last=-1e9; grp=[]
        for r in g.itertuples():
            if r.t-last>300:
                if grp: EV.append((b,q,grp))
                grp=[]; last=r.t
            grp.append((r.t,r.p,r.q))
        if grp: EV.append((b,q,grp))
    import zlib; EV.sort(key=lambda e:zlib.crc32(f"{e[0]}{e[1]}{int(e[2][0][0])}".encode())); print(len(EV),"possible events",flush=True); T={}      # random order, so that a stop leaves a fair sample
    for b,q,g in EV:
        t0=g[0][0]; t1=g[-1][0]; ev=round(t0,3)
        if (b,q,ev) in done: continue
        w=I[f"{b}/{q}"]; u=around(w["usdkey"],t0-130,t1+3); 
        if len(u) and u[-1,0]<t1+3 and len(u)>=1000: continue
        o=dict(b=b,q=q,ev=ev,t=t0)
        if q in('USDT','USDC') and (not len(u) or min(p for _,p,_ in g)>.97*u[:,1].max()): O.append(o); json.dump(O,open(f,'w'),default=float); continue      # nowhere near 5% under
        k=around(QK[q],t0-900,t1+1,3)
        if (b,q) not in T: T[b,q]=pd.read_parquet(D+f"kr/{b}_{q}.parquet").sort_values("t")
        X=T[b,q]; tt=X.t.values; hit=None
        def fair(t):
            i=np.searchsorted(u[:,0],t)-1; j=np.searchsorted(k[:,0],t)-1
            return (u[i,1]/k[j,1],k[j,1],u[i,3]) if i>=0 and j>=0 and t-u[i,0]<=120 else None
        for dl in (2,10,60):
            for t,p,v in g:
                F=fair(t-dl); j=np.searchsorted(tt,t-dl)-1
                if F is None or j<0: continue
                bid=np.floor(min(.95*F[0],X.p.values[j])/w["step"]+1e-6)*w["step"]
                if p<bid-.99*w["step"]:
                    y=u[(u[:,2]>0)]; e=np.searchsorted(y[:,0],t+dl); c=[]
                    if e>0 and t+dl-y[e-1,0]<=120: c.append(y[e-1,1])
                    if e<len(y) and y[e,0]<=t+dl+600: c.append(y[e,1])
                    if not c: u2=around(w["usdkey"],t+dl,t+dl+600,1); y2=u2[u2[:,2]>0] if len(u2) else u2; c=[y2[0,1]] if len(y2) else []
                    ii=slice(np.searchsorted(tt,np.floor(t)),np.searchsorted(tt,np.floor(t)+1)); xp,xq,xs=X.p.values[ii],X.q.values[ii],X.sell.values[ii].astype(bool); un=float((xp*xq)[xs&(xp<bid)].sum()); o[f"d{dl}"]=dict(at=t,p=p,bid=bid,fair=F[0],sale=(min(c)/F[1]) if c else None,under=un*F[1]); break
        if any(x in o for x in("d2","d10","d60")) and len(u):
            z=get(f"Trades?pair={w['usdkey']}&count=1&since={int((t0-7*86400)*1e9)}"); i0=z[[x for x in z if x!="last"][0]][0][6] if z else None; i=max(np.searchsorted(u[:,0],t0)-1,0); n=int((X.t.values>t0-7*86400).sum()-(X.t.values>t0).sum()); o["share"]=n/max(1.,u[i,3]-i0) if i0 else None
        O.append(o); json.dump(O,open(f,"w"),default=float)
        if len(O)%50==0: print(len(O),flush=True)
