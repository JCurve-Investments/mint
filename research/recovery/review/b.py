from my import *
btc=hourly(RAW+"/spot"); grid=btc.reindex(pd.date_range(btc.index[0],LOCK,freq="h")); print("missing hours since 2019",int(grid["2019":].isna().sum()),"on days",sorted({str(x.date()) for x in grid["2019":][grid["2019":].isna()].index})[:40])
ob=options(RAW+"/skew.jsonl",btc); k=ob.K/ob.F; g=pd.date_range(ob.d.min(),ob.d.max())
ab=med(ob[(k-1).abs()<.06]).reindex(g); put=med(ob[~ob.call&(k>.8)&(k<.96)]).reindex(g); call=med(ob[ob.call&(k>1.04)&(k<1.25)]).reindex(g)
iv1=pd.read_csv(RAW+"/btc_atm_iv_1d.csv",index_col=0,parse_dates=True).iloc[:,0]
def show(nm,l,base): n=len(l)//2; r=boot(l); print(f"{nm:52s} n={len(l)} base={base:.4f} gain={l.mean():.5f} ({100*l.mean()/base:.1f}%) halves={l[:n].mean():.4f},{l[n:].mean():.4f} se={r['se']:.4f} p91={r['p']:.4f} p182={boot(l,182)['p']:.4f} NWt={nw(l):.2f}")
H=["h1","h5","h22"];K=["k1","k2","k3","k4"]
def table(kind):
    r=np.log(grid if kind=="study" else grid.ffill(limit=6)).diff()**2; v=r.groupby(r.index.ceil("D")).sum(); d=feats(v,ab)
    rr=((call-put)/ab).reindex(d.index).ffill(limit=3); d["k1"]=rr; d["k2"]=rr-rr.shift(5); d["k4"]=np.log(iv1.reindex(d.index).ffill(limit=3)/ab.reindex(d.index).ffill(limit=3)); d=d["2019-06-01":]; return d[np.isfinite(d[H+K+["y"]]).all(axis=1)]
for kind in ("study","outages filled"):
    b=table(kind); X=b[H+K].values; Y=b.y.values; print("=====",kind,len(b),b.index[0].date(),b.index[-1].date(),"frozen on rows to",b.index[495].date())
    ad=wf(X,Y); fr=wf(X,Y,every=10**9); sc=wf(X,Y,mode="scale"); ba=wf(b[H].values,Y); bf=wf(b[H].values,Y,every=10**9); m=np.isfinite(ad); y=Y[m]; S=lambda a,c:pd.Series(QL(y,a[m])-QL(y,c[m]),b.index[m]); B=lambda a:QL(y,a[m]).mean()
    h=S(ba,ad); show("H2 (study .01749, .23672)",h,B(ba)); show("  k3 only",S(ba,wf(b[H+["k3"]].values,Y)),B(ba))
    r=S(fr,ad); show("R8 (study .01617, .23540, p .0018)",r,B(fr)); print("    by year",r.groupby(r.index.year).mean().round(4).to_dict())
    show("  only level refreshed vs frozen",S(fr,sc),B(fr)); show("  full refit vs level refreshed",S(sc,ad),B(sc)); show("  plain base: refit vs frozen",S(bf,ba),B(bf)); show("  FROZEN options model vs refit plain base",S(ba,fr),B(ba))
    for w in (365,500,730): show(f"  rolling {w}-day window vs expanding",S(ad,wf(X,Y,window=w)),B(ad))
    # ridge as registered for H2 (penalty 1, standardised)
    print("  freeze-date sweep, same evaluation days (last 1100 rows):"); a=len(Y)-1100
    for s0 in range(300,1101,100):
        t=np.arange(s0-4); bb,kk=fit(np.c_[np.ones(len(t)),X[t]],Y[t]); f=kk*np.exp(np.c_[np.ones(len(X)),X]@bb); l=(QL(Y,f)-QL(Y,ad))[-1100:]; q=boot(l); print(f"    frozen after {s0} rows ({b.index[s0-5].date()}): gain {l.mean():.4f} p {q['p']:.4f}")
    print("  original style: first fit at s0, evaluated from s0"); 
    for s0 in range(300,1101,100): f1,a1=wf(X,Y,start=s0,every=10**9),wf(X,Y,start=s0); n=np.isfinite(f1); l=QL(Y[n],f1[n])-QL(Y[n],a1[n]); q=boot(l); print(f"    {s0} ({b.index[s0].date()}): {l.mean():.4f} p {q['p']:.4f} halves {l[:len(l)//2].mean():.4f} {l[len(l)//2:].mean():.4f}")
    # H2 by registered ridge
    def ridge(F):
        out=np.full(len(Y),np.nan)
        for i in range(500,len(Y)):
            if (i-500)%30==0: t=np.arange(i-4); mu,sg=F[t].mean(0),F[t].std(0); Z=(F[t]-mu)/sg; ly=np.log(Y[t]); be=np.linalg.solve(Z.T@Z+np.eye(F.shape[1]),Z.T@(ly-ly.mean())); g=lambda A:np.exp((A-mu)/sg@be+ly.mean()); kk=np.mean(Y[t]/g(F[t]))
            out[i]=kk*g(F[i:i+1])[0]
        return out
    A,N=ridge(b[H].values),ridge(X); show("  H2 with the registered ridge penalty",S(A,N),B(A))
    if kind=="study": h.to_pickle("h2.pkl")
