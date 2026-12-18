"""Stage 1 robustness: 10 years of DAILY gold futures (GC=F, Yahoo). Same protocol: chronological, pre-test selection, untouched test."""
import json,urllib.request,warnings,numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
r=json.loads(urllib.request.urlopen(urllib.request.Request("https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=1d&range=10y",headers={"User-Agent":"Mozilla/5.0 mint-research"}),timeout=60).read())["chart"]["result"][0]
q=r["indicators"]["quote"][0]; df=pd.DataFrame({"o":q["open"],"h":q["high"],"l":q["low"],"c":q["close"]},index=pd.to_datetime(r["timestamp"],unit="s",utc=True).normalize()).dropna()
print("daily bars",len(df),df.index[0].date(),"->",df.index[-1].date())
c=df["c"]; lr=np.log(c).diff(); x=pd.DataFrame(index=df.index)
for k in (1,5,20,60): x[f"r{k}"]=np.log(c).diff(k)
x["vol20"]=lr.rolling(20).std()*np.sqrt(20); x["volratio"]=x["vol20"]/(lr.rolling(120).std()*np.sqrt(20)); x["trend100"]=c/c.rolling(100).mean()-1
x["range"]=((df["h"]-df["l"])/c).rolling(5).mean()
X=x.values; TEST=pd.Timestamp("2023-01-01",tz="UTC"); out={}
for H in (1,5):
    fr=np.log(c.shift(-H)/df["o"].shift(-1)).values; y=(fr>0).astype(float); valid=np.isfinite(X).all(1)&np.isfinite(fr); t=df.index; n=len(y)
    def wf(C,starts,ends):
        p=np.full(n,np.nan)
        for s,e in zip(starts,ends):
            te=np.where((t>=s)&(t<e)&valid)[0]; first=np.searchsorted(t,s); tr=np.where(valid&(np.arange(n)+H<first))[0]
            if len(te)==0 or len(tr)<500: continue
            sc=StandardScaler().fit(X[tr]); m=LogisticRegression(C=C,max_iter=500).fit(sc.transform(X[tr]),y[tr]); p[te]=m.predict_proba(sc.transform(X[te]))[:,1]
        return p
    yrs=pd.date_range(pd.Timestamp("2018-01-01",tz="UTC"),TEST,freq="YS"); vs,ve=list(yrs[:-1]),list(yrs[1:])          # validation folds: yearly, pre-test only
    best=None
    for C in (0.01,0.1,1.0):
        p=wf(C,vs,ve); m=np.isfinite(p); 
        if m.sum()<300: continue
        ll=-np.mean(y[m]*np.log(np.clip(p[m],1e-6,1))+(1-y[m])*np.log(np.clip(1-p[m],1e-6,1)))
        if best is None or ll<best[0]: best=(ll,C,float(y[m].mean()),m.sum(),p)
    ll,C,base,nv,pv=best; mv=np.isfinite(pv); clim=-np.mean(y[mv]*np.log(base)+(1-y[mv])*np.log(1-base))
    ms=list(pd.date_range(TEST,t[-1]+pd.Timedelta(days=1),freq="MS")); me=ms[1:]+[t[-1]+pd.Timedelta(days=1)]
    p=wf(C,ms,me); te=np.isfinite(p)&valid&(t>=TEST); yt=y[te]; tr_base=float(y[valid&(np.arange(n)+H<np.searchsorted(t,TEST))].mean())
    bs=lambda pp:float(np.mean((pp-yt)**2)); bss=1-bs(p[te])/bs(np.full(te.sum(),tr_base))
    # baselines + model with costs (0.18% conservative; 0.05% futures-like)
    mom=np.sign(np.nan_to_num(x["r5"].values)); res={}
    sides={"always up":np.ones(n),"always down":-np.ones(n),"momentum (5d)":mom,"logistic (trade every day, side=sign(p-0.5))":np.where(p>0.5,1.0,-1.0)}
    for k,s in sides.items():
        s=np.where(te,s,0.0); idx=np.arange(0,n,H); out_=[]
        for off in range(H):
            ii=np.arange(off,n,H); ii=ii[(s[ii]!=0)&np.isfinite(fr[ii])]; out_.append((s[ii]*fr[ii]))
        g=np.concatenate(out_); hit=float(((np.concatenate([s[np.arange(off,n,H)][(s[np.arange(off,n,H)]!=0)&np.isfinite(fr[np.arange(off,n,H)])] for off in range(H)])>0)==(np.concatenate([fr[np.arange(off,n,H)][(s[np.arange(off,n,H)]!=0)&np.isfinite(fr[np.arange(off,n,H)])] for off in range(H)])>0)).mean())
        res[k]={"n":int(len(g)//1),"hit":round(hit,3),"gross_pct":round(100*g.mean(),4),"net_pct_at_0.18":round(100*(g.mean()-0.0018),4),"net_pct_at_0.05":round(100*(g.mean()-0.0005),4)}
    out[H]={"logloss_val":round(ll,5),"val_climatology":round(clim,5),"C":C,"test_days":int(te.sum()),"test_up_share":round(float(yt.mean()),3),"model_BSS_vs_climatology":round(bss,5),"model_hit_rate":round(float(((p[te]>0.5)==(yt>0)).mean()),4),"strategies":res}
print(json.dumps(out,indent=1))
json.dump(out,open("research/stage1/gold_daily.json","w"),indent=1)
