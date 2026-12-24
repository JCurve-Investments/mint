"""GOLD-CALM, TRENDFUND-like filter check and VV-FLOW / MAG-NEWS value of size accuracy. Own code."""
from common_b import *
F1=pd.read_parquet(f"{RAW}/tech1/yahoo.parquet"); n=pd.read_parquet(f"{RAW}/r153_quant/new.parquet"); D=pd.concat([F1[["date","m","adj","kind"]],n[["date","m","adj","kind"]]]); D=D[D.date<END].drop_duplicates(["m","date"]); W=D.pivot(index="date",columns="m",values="adj"); W.index=W.index.astype("datetime64[ns]"); W=W[W.index.dayofweek<5]["1998":]; kind=D.drop_duplicates("m").set_index("m").kind.astype(str)
N,O={},{}
for m in W:
    c=W[m].dropna()
    if len(c)<1500: continue
    r=c.pct_change().clip(-.3,.3).fillna(0); v=r.rolling(20).std(); on=(c.rolling(50).mean()>c.rolling(200).mean()).astype(float); k=.1/252**.5/r.ewm(halflife=20,min_periods=60).std().expanding(60).median(); s=(r.ewm(halflife=20,min_periods=60).std().expanding(60).median()/r.ewm(halflife=20,min_periods=60).std()*.8).clip(upper=1); calm=(v<v.rolling(252,min_periods=126).median()).astype(float); f=lambda q:(q*s*k).shift(2)*r-(q*s*k).shift(1).diff().abs()*.0005; N[m]=f(on*calm)[252:]; O[m]=f(on)[252:]
N,O=pd.DataFrame(N),pd.DataFrame(O); m=N.shape[1]; sf=lambda q:np.nanmean(q,0)/np.nanstd(q,0)*252**.5
def avg(Z): a,o=Z[:,:m],Z[:,m:]; d=sf(a)-sf(o); w=np.isfinite(a).sum(0); k=np.isfinite(d); return np.average(d[k],weights=w[k])
J=np.c_[N.values,O.values]; d=sf(N.values)-sf(O.values); print("GOLD-CALM markets",m,"share better",round((d>0).mean(),2)); v,e=rep("mean over markets, trend with calm filter less trend",avg(J),boot(avg,J,63,200))
g=[c for c in ("GC=F","GLD","IAU","SI=F","PL=F","HG=F") if c in N]; print({c:round(float(d[list(N).index(c)]),2) for c in g}); 
q=[i for i,c in enumerate(N) if c in ("GC=F",)]
if q: x=np.c_[N.iloc[:,q[0]],O.iloc[:,q[0]]]; x=x[np.isfinite(x).all(1)]; rep("gold alone",sr(x[:,0],252)-sr(x[:,1],252),boot(lambda z:sr(z[:,0],252)-sr(z[:,1],252),x,63))
print("  points for MINT 4.65x: mean",round(4.65*v,2),"error",round(4.65*e,2))
print("VV-FLOW: value of a better swing forecast on Bitcoin's size (30-day rule)")
P=btc()["2015-07-20":]; r=P.pct_change().fillna(0); lv=np.log(r.ewm(halflife=20,min_periods=20).std()); fut=np.log(r.rolling(5).std().shift(-5)); err=fut-lv; on=(P>P.shift(30)).astype(float); 
def pts(share):
    """share of the error removed by an oracle mix (over-states: it knows the coming 5 days)"""
    s=np.exp(lv+share*err); h=(on*(.45/365**.5/s).clip(upper=1)).shift(1).fillna(0); return h*r-h.diff().abs().fillna(0)*.001
o=pts(0.); best=pd.read_parquet(f"{RAW}/t3/best.parquet"); M=best.best.dropna(); ex=best.fillna(0)
for sh in (.01,.02,.035,.05,.1,.2,.5):
    y=pts(sh); d=(y-o).reindex(M.index).fillna(0); g=lambda Z:14*(sr(Z[:,1],365)/ (sr(Z[:,0],365))*1. -1)*1.88/1.88 if 0 else 36500*(Z[:,1].mean()/Z[:,1].std()*Z[:,0].std()-Z[:,0].mean()); Z=np.c_[M.values,(M+.5*d).values]; b=boot(g,Z,91,800); print(f"  remove {sh:.1%} of the log error (oracle): {g(Z):+.3f} ({b.std():.3f}) points, upper {g(Z)+1.645*b.std():+.3f}")
