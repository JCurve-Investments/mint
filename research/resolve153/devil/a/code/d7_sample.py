"""Devil A: five of the twelve sampled entries again from raw prices, own code."""
import numpy as np,pandas as pd; from scipy import stats as st
R="/tmp/e8/raw"; END=pd.Timestamp("2025-07-01"); STORE="/home/user/wt/ll06yn/research/timemachine/data/store"
rel=pd.DatetimeIndex(sorted(set(pd.concat([pd.to_datetime(pd.read_csv(f"{STORE}/e_{k}_release.csv.gz").t).dt.tz_localize(None) for k in("cpi","nfp","fomc")]).dt.normalize()))); rel=rel[rel<END]
def qse(x,t):
    q=pd.Series(np.asarray(x)).groupby(np.asarray(pd.DatetimeIndex(t).to_period("Q").astype(str))).agg(["sum","size"]); v=np.mean(x); return round(float(v),4),round(float(np.sqrt(((q["sum"]-v*q["size"])**2).sum())/len(x)),4),len(x)
# 1 heavy moves without a release faded 5 sessions
d=pd.read_parquet(f"{R}/r153_micro/yf.parquet"); d=d[d.t<END]; L=[]
for s,a in d.groupby("s"):
    a=a.drop_duplicates("t").set_index("t").sort_index(); r=np.log(a.adj).diff(); sd=r.clip(-.3,.3).rolling(60).std().shift(1); hv=a.v/a.v.rolling(60).median().shift(1); k=(r.abs()>1.5*sd)&(hv>1.65)&~a.index.isin(rel); f=np.log(a.adj).shift(-6)-np.log(a.adj).shift(-1); L.append((-100*np.sign(r)*f)[k].dropna())
x=pd.concat(L); print("GOLDVOL theirs .138 (.066) n 13334:",qse(x.values,x.index))
# 2 rises with company
G=pd.read_parquet(f"{R}/r153_quant/new.parquet",columns=["date","adj","m","kind"]); G=G[G.kind.str.startswith("share_")&~G.kind.isin(["share_TR","share_US","share_BR"])&(G.date<END)]
A={"with":[],"without":[]}
for c,g in G.groupby("kind"):
    if c[-2:] not in ("DE","GB","JP","FR","AU","CA","HK","IN"): continue
    P=g.drop_duplicates(["date","m"]).pivot(index="date",columns="m",values="adj").ffill(limit=5); up=(P>P.shift(100)).astype(float).where(P.shift(100).notna()); 
    if P.shape[1]<7: continue
    l=np.log(P); v=l.diff().clip(-.3,.3).ewm(halflife=20,min_periods=20).std(); y=((l.shift(-31)-l.shift(-1))/(v*30**.5)).clip(-8,8); n=up.notna().sum(axis=1); 
    for m in P: o=(up.sum(axis=1)-up[m].fillna(0))/(n-1); k=(up[m]==1)&(n>6)&y[m].notna(); A["with"].append(y[m][k&(o>=.5)]); A["without"].append(y[m][k&(o<.5)])
a,b=(pd.concat(A[k]) for k in("with","without")); bl=lambda z:(z.index-pd.Timestamp("1960-01-01")).days//182; ga,gb=(z.groupby(bl(z)).agg(["sum","size"]) for z in(a,b)); J=ga.join(gb,how="outer",lsuffix="a",rsuffix="b").fillna(0).values; q=np.random.default_rng(1).integers(0,len(J),(3000,len(J))); S=J[q].sum(1); print("MARKETS1 theirs +.045 (.050):",round(a.mean()-b.mean(),3),round(float((S[:,0]/S[:,1]-S[:,2]/S[:,3]).std()),3))
# 3 reserve of POKER-BTC: few aggressive buyers against the next five days, 81 coins
u=pd.read_parquet(f"{R}/r153_risk/um1d.parquet"); u=u[u.date<END]; C=u.drop_duplicates(["s","date"]).pivot(index="date",columns="s",values="c"); T=u.drop_duplicates(["s","date"]).assign(z=lambda q:-np.log(q.tb/(q.v-q.tb))).replace([np.inf,-np.inf],np.nan).pivot(index="date",columns="s",values="z"); C=C.drop(columns="BTCUSDT",errors="ignore");T=T[C.columns]; z=(T-T.shift(1).rolling(90,min_periods=60).mean())/T.shift(1).rolling(90,min_periods=60).std(); y=np.log(C.shift(-5)/C); E=pd.DataFrame(dict(z=z.stack(),y=y.stack())).dropna(); e=E.groupby(level=1).rank(pct=True); e=(e-e.groupby(level=1).transform("mean"))/e.groupby(level=1).transform("std"); w=e.z*e.y; print("POKER-BTC reserve theirs -.011 (.014):",qse(w.dropna().values,w.dropna().index.get_level_values(0)))
# 4 release tomorrow in a plain risk forecast, 12 markets
import json,glob
Y=pd.read_parquet(f"{R}/tech1/yahoo.parquet",columns=["date","h","l","adj","m"]); names=[m for m in ("ZN=F","ZB=F","ZF=F","ZT=F","6E=F","6J=F","6B=F","6A=F","6C=F","6S=F","SI=F","HG=F","EURUSD=X","JPY=X","XLF","XLU","XLK","IWM","TLT") if m in set(Y.m)]; O=[]
for m in names:
    a=Y[Y.m==m].drop_duplicates("date").set_index("date").sort_index(); a=a[(a.h>a.l)&(a.index>="1997")]; v=np.log(a.h/a.l)**2/(4*np.log(2)); X=np.c_[np.ones(len(v)),np.log(v),np.log(v.rolling(5).mean()),np.log(v.rolling(22).mean())]; e=np.r_[np.isin(a.index[1:].normalize(),rel),False].astype(float); X1=np.c_[X,e]; y=np.log(v.shift(-1)).values; f=[np.full(len(v),np.nan) for _ in range(2)]
    for i in range(522,len(v),21):
        for q,Z in enumerate((X,X1)):
            k=np.isfinite(Z[:i-1]).all(1)&np.isfinite(y[:i-1]); be=np.linalg.lstsq(Z[:i-1][k],y[:i-1][k],rcond=None)[0]; lv=np.mean(np.exp(y[:i-1][k]-Z[:i-1][k]@be)); f[q][i:i+21]=np.exp(Z[i:i+21]@be)*lv
    r=v.shift(-1).values; ql=lambda h:r/h-np.log(r/h)-1; dl=pd.Series(ql(f[0])-ql(f[1]),a.index).dropna(); O.append(dl.rename(m))
D=pd.concat(O,axis=1); x=D.mean(axis=1).dropna(); print("S6-H5 theirs +.0033 (.0007), 23 of 29 better:",qse(x.values,x.index),"better",int((D.mean()>0).sum()),"of",D.shape[1])
