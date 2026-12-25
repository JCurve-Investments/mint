"""B: when is trading dear? Depth within 1% on both sides, sampled days January 2023 to June 2025."""
from lib import *
O={}; RM=relmin(); rel=np.concatenate(list(RM.values())); N=heads(); nt=np.sort(((N.t-pd.Timestamp("1970-01-01"))//pd.Timedelta("1min")).values); M=real("actual"); w=mint(M)["wb"]; dw=.5*np.abs(np.diff(w,prepend=0)); mk=((M.t6[:-1]-pd.Timestamp("1970-01-01"))//pd.Timedelta("1min")).values
t0=int(pd.Timestamp("2022-12-25").timestamp()//60); t1=int(END.timestamp()//60); L=[]
def pr(s):
    m=pd.read_parquet(f"{RAW}/trend/m_{s}USDT.parquet"); m=m[(m.t>=t0)&(m.t<t1)].drop_duplicates("t").set_index("t").reindex(np.arange(t0,t1)); p=np.log(m.h/m.l).fillna(0).values.astype(float)**2; return p,m.c.ffill().values.astype(float)
bp,bc=pr("BTC")
def last(x,n): c=np.r_[0,np.cumsum(x)]; i=np.arange(len(x)); return (c[i]-c[np.maximum(i-n,0)])/n       # the n minutes before minute i
for s in "BTC ETH SOL LINK LTC AVAX".split():
    d=pd.read_parquet(D+f"depth_{s}.parquet").groupby("t")[["bid","ask"]].mean(); d=d[(d.index>=t0)&(d.index<t1)]; x=np.log(np.minimum(d.bid,d.ask)); g=x.reindex(np.arange(t0,t1)); p=pr(s)[0] if s!="AVAX" else bp
    gg=g[::-1].rolling(5,min_periods=3).mean()[::-1]; y=gg.values; day=np.arange(t0,t1)//1440; dm=g.groupby(day).mean(); pv=dm.dropna().shift(); lev=pd.Series(day).map(pv).values; i=np.flatnonzero(np.isfinite(y)&np.isfinite(lev)&((np.arange(t0,t1)%5)==0)); tt=np.arange(t0,t1)[i]
    now=g.shift(1).rolling(10,min_periods=3).mean().values[i]; near=np.zeros(t1-t0); 
    for r in rel[(rel>=t0+5)&(rel<t1-10)]: near[max(r-t0-2,0):r-t0+5]=1
    lo,hi=np.searchsorted(nt,tt-30),np.searchsorted(nt,tt,side="right"); cnt=(hi-lo); b=np.clip(np.searchsorted(nt,tt)-np.searchsorted(nt,tt-43200),1,None)/1440.; ns=np.log((cnt+.5)/(b+.5)); ns=np.where(tt*60<pd.Timestamp("2025-02-01").timestamp(),ns,0)
    h=pd.get_dummies((tt//60)%24,dtype=float).values[:,1:]; lg=lambda a:np.log(a+1e-10); base=np.c_[h,lev[i]]; vol=np.c_[lg(last(p,10))[i],lg(last(p,60))[i],lg(last(p,1440))[i]]; X={"hour + last day":base,"+ range":np.c_[base,vol],"+ range + release":np.c_[base,vol,near[i]],"+ range + release + news":np.c_[base,vol,near[i],ns],"+ range + depth now":np.c_[base,vol,now],"depth now alone":np.c_[base,now]}
    Y=y[i]; dy=tt//1440; tr0=tt*60<pd.Timestamp("2024-01-01").timestamp(); R={}; F={}
    for k,Z in X.items():
        ok=np.isfinite(Z).all(1); f=np.full(len(Y),np.nan)
        for a,b_ in (("2024-01-01","2024-07-01"),("2024-07-01","2025-01-01"),("2025-01-01","2025-07-01")): u=pd.Timestamp(a).timestamp()/60; v=pd.Timestamp(b_).timestamp()/60; tr=ok&(tt<u-1440); te=ok&(tt>=u)&(tt<v); f[te]=ols(Z[tr],Y[tr])(Z[te])
        F[k]=(Y-f)**2
    k0=np.all([np.isfinite(v) for v in F.values()],0)
    for k in X:
        dd=pd.Series((F["hour + last day"]-F[k])[k0]).groupby(dy[k0]).agg(["sum","size"]); ix=bidx(len(dd),10,500); se=(dd["sum"].values[ix].sum(1)/dd["size"].values[ix].sum(1)).std(); R[k]=dict(error=float(F[k][k0].mean()),gain_pct=float(100*(1-F[k][k0].mean()/F["hour + last day"][k0].mean())),se_pct=float(100*se/F["hour + last day"][k0].mean()))
    v=np.exp(Y); rm=near[i]>0; hv=lg(last(p,60))[i]; q=pd.qcut(hv,5,labels=False); O[s]=dict(forecast=R,depth_musd=dict(median=np.median(v)/1e6,release=np.median(v[rm])/1e6,p1=np.quantile(v,.01)/1e6,by_range_fifth=[float(np.median(v[q==j])/1e6) for j in range(5)]),n=len(Y)); print(s,clean(O[s]),flush=True)
    if s=="BTC":
        at=pd.Series(np.exp(g.values),np.arange(t0,t1)).reindex(mk); z=at.notna().values&(dw>0); D1=at.values[z]; W=dw[z]; tot=dw[mk>=t0].sum()/2.5; med=np.nanmedian(np.exp(g.values)); O["MINT"]=dict(orders_seen=int(z.sum()),turnover_a_year=float(tot),cost_pts={str(A):float(100*np.sum(W*.5*(A*W/D1)*.01)/W.sum()*tot) for A in (1e4,1e5,1e6,1e7)},cost_pts_worst_depth={str(A):float(100*tot*.5*(A*W.mean()/np.quantile(D1,.05))*.01) for A in (1e4,1e5,1e6,1e7)}); print("MINT walking the book, points a year",clean(O["MINT"]))
save("b",O)
