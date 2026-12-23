from my import *
btc=hourly(RAW+"/spot"); eth=hourly(RAW+"/coins/ETH"); grid=btc.reindex(pd.date_range(btc.index[0],LOCK,freq="h"))
r=np.log(grid).diff()**2; v=r.groupby(r.index.ceil("D")).sum(); H=["h1","h5","h22"];K=["k1","k2","k3","k4"]
ob=options(RAW+"/skew.jsonl",btc); k=ob.K/ob.F; g=pd.date_range(ob.d.min(),ob.d.max())
ab=med(ob[(k-1).abs()<.06]).reindex(g); put=med(ob[~ob.call&(k>.8)&(k<.96)]).reindex(g); call=med(ob[ob.call&(k>1.04)&(k<1.25)]).reindex(g)
iv1=pd.read_csv(RAW+"/btc_atm_iv_1d.csv",index_col=0,parse_dates=True).iloc[:,0]
d=feats(v,ab); rr=((call-put)/ab).reindex(d.index).ffill(limit=3); d["k1"]=rr; d["k2"]=rr-rr.shift(5); d["k4"]=np.log(iv1.reindex(d.index).ffill(limit=3)/ab.reindex(d.index).ffill(limit=3)); d=d["2019-06-01":]; b=d[np.isfinite(d[H+K+["y"]]).all(axis=1)]
e=feats(dayvar(eth,1),med(options(RAW+"/eth_atm.jsonl",eth)))["2019-06-01":].dropna(subset=H+["k3","y"])
def wfx(q,F,drop,every=30,start=500):
    X=np.c_[np.ones(len(q)),q[F].values]; Y=q.y.values; bad=((q.index>=drop[0])&(q.index<=drop[1])) if drop else np.zeros(len(q),bool); f=np.full(len(q),np.nan)
    for i in range(start,len(q)):
        if (i-start)%every==0: t=np.arange(i-4); t=t[~bad[t]]; bb,kk=fit(X[t],Y[t])
        f[i]=kk*np.exp(X[i]@bb)
    return pd.Series(f,q.index)
def out(nm,q,A,N,frm=None):
    m=A.notna(); l=(QL(q.y,A)-QL(q.y,N))[m]; l=l[frm:] if frm else l; n=len(l)//2; r=boot(l); print(f"{nm:62s} n={len(l)} gain={l.mean():.5f} ({100*l.mean()/QL(q.y,A)[m].mean():.1f}%) halves={l[:n].mean():.4f},{l[n:].mean():.4f} p={r['p']:.4f} p182={boot(l,182)['p']:.4f}"); return l
cr=("2020-03-04","2020-04-05")
for dr in (None,cr):
    print("--- training rows of the March 2020 crash", "kept" if dr is None else "left out in both models")
    r8=out("R8 refit vs frozen",b,wfx(b,H+K,dr,10**9),wfx(b,H+K,dr)); h2=out("H2 BTC options vs base",b,wfx(b,H,dr),wfx(b,H+K,dr)); b3=out("BTC implied/realised only",b,wfx(b,H,dr),wfx(b,H+["k3"],dr)); r5=out("R5 ETH",e,wfx(e,H,dr),wfx(e,H+["k3"],dr))
    j=pd.concat([r5.rename("e"),b3.rename("b"),h2.rename("h")],axis=1).dropna(); print("   gain corr ETH vs BTC same input",round(j.e.corr(j.b),2),"H2",round(j.e.corr(j.h),2),"| 91-day block means",round(j.resample('91D').mean().corr().loc['e','b'],2)); s=np.polyfit(j.b,j.e,1)[0]; print("   ETH gain not explained by BTC gain",boot(j.e-s*j.b))
q=e.assign(kb=b.k3.reindex(e.index)).dropna(subset=["kb"]); out("ETH with BTC's option input instead of its own",q,wfx(q,H,None),wfx(q,H+["kb"],None)); out("ETH own option input added to BTC's",q,wfx(q,H+["kb"],None),wfx(q,H+["kb","k3"],None))
print("target corr",np.corrcoef(np.log(q.y),np.log(b.y.reindex(q.index).fillna(q.y)))[0,1])
