import pandas as pd,numpy as np,zipfile,glob,os,sys,json
D="/home/user/w/data/r3/principle/"
def binance(p):
    c=f"{D}{p}.npy"
    if not os.path.exists(c):
        o=[]
        for f in sorted(glob.glob(f"{D}k/{p}-1m-*.zip")):
            z=zipfile.ZipFile(f); x=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,1,2,3,4,7],dtype=str)
            x=x[x[0].str.isdigit()].astype(float).values; x[:,0]=np.where(x[:,0]>1e14,x[:,0]/1e6,x[:,0]/1e3); o.append(x)
        np.save(c,np.concatenate(o))
    v=np.load(c); return v[v[:,0]<1751328000]
def value(v):
    s=pd.Series(v[:,4],pd.to_datetime(v[:,0],unit="s")); return s.rolling("24h",min_periods=720).median().values
def run(v,d,frac=.2,hold=7*86400,cost=.002,shift=0,val=None):
    """v: time,open,high,low,close,turnover. bid at V(1-d) known at bar i, filled in bar i+1"""
    V=value(v) if val is None else val; t,h,l,c=v[:,0],v[:,2],v[:,3],v[:,4]; n=len(t); R=[]
    bid=V[:-1]*(1-d); hit=np.flatnonzero(l[1:]<bid*(1-.0002))+1; i=0; k=0
    # an order above the market would be a taker: bid is capped at the last close
    while k<len(hit):
        j=hit[k]
        if j<i or t[j]-t[j-1]>3600: k+=1; continue
        b=min(V[j-1]*(1-d),c[j-1]); tg=V[j-1]*(1-d*frac)
        if not l[j]<b*(1-.0002): k+=1; continue
        e=np.searchsorted(t,t[j]+hold); q=np.flatnonzero(h[j+1:e]>tg*1.0002)
        x=j+1+q[0] if len(q) else min(e,n-1); px=tg if len(q) else c[x]
        R.append((t[j],V[j-1],b,px,(px/b-1-cost)*100,(t[x]-t[j])/3600,100*(l[j:x+1].min()/b-1),v[j,5])); i=x+1; k=np.searchsorted(hit,i)
    return pd.DataFrame(R,columns="t V bid px net hours worst turn".split())
def tab(P,d,loader=binance,cap=False,**k):
    o=[]
    for p in P:
        v=loader(p); x=run(v,d,val=np.minimum(value(v),1.0) if cap else None,**k); x.insert(0,"p",p); o.append(x)
    x=pd.concat(o).sort_values("t"); x["ep"]=(x.t.diff().fillna(1e9)>7*86400).cumsum(); x["T"]=pd.to_datetime(x.t,unit="s"); return x
def summ(x):
    if not len(x): return dict(fills=0)
    g=x.groupby("ep").net.agg(["sum","count"]); m=g["sum"].sum()/g["count"].sum(); se=(((g["sum"]-m*g["count"])**2).sum())**.5/g["count"].sum()
    return dict(fills=len(x),episodes=len(g),net=round(m,2),se=round(se,2),won=round((x.net>0).mean(),2),worst_fill=round(x.net.min(),1),per_episode_mean=round(x.groupby("ep").net.mean().mean(),2),hours_median=round(x.hours.median(),1),worst_mark=round(x.worst.min(),1))
DES="USDCUSDT BUSDUSDT TUSDUSDT PAXUSDT USDPUSDT USDSUSDT USDSBUSDT FDUSDUSDT DAIUSDT XUSDUSDT USD1USDT".split()
if __name__=="__main__":
    O={}
    X=tab(DES,.01); X.to_csv("../out/p5_design_fills.csv",index=False); O["design 1%"]=summ(X); print(X.groupby(X["T"].dt.strftime("%Y-%m")).net.agg(["count","mean","min"]).round(2).T.to_string()); print(X.groupby("p").net.agg(["count","mean","min"]).round(2))
    for d in (.003,.005,.02,.03): O[f"{d}"]=summ(tab(DES,d))
    O["UST beside"]=summ(tab(["USTUSDT"],.01)); O["with UST"]=summ(tab(DES+["USTUSDT"],.01)); O["SUSD beside (synthetic)"]=summ(tab(["SUSDUSDT"],.01))
    json.dump(O,open("../out/p5_design.json","w"),indent=1); [print(k,v) for k,v in O.items()]
