from my import *
eth=hourly(RAW+"/coins/ETH"); btc=hourly(RAW+"/spot")
oe=options(RAW+"/eth_atm.jsonl",eth); ae=med(oe)
ob=options(RAW+"/skew.jsonl",btc); k=ob.K/ob.F; g=pd.date_range(ob.d.min(),ob.d.max())
ab=med(ob[(k-1).abs()<.06]).reindex(g); put=med(ob[~ob.call&(k>.8)&(k<.96)]).reindex(g); call=med(ob[ob.call&(k>1.04)&(k<1.25)]).reindex(g)
iv1=pd.read_csv(RAW+"/btc_atm_iv_1d.csv",index_col=0,parse_dates=True).iloc[:,0]
ef=feats(dayvar(eth,1),ae); H=["h1","h5","h22"]
def cmp(d,A,B,nm,**kw):
    f=wf(d[A].values,d.y.values); h=wf(d[B].values,d.y.values,**kw); k=np.isfinite(f); y=d.y.values[k]; l=pd.Series(QL(y,f[k])-QL(y,h[k]),d.index[k]); show(nm,l,QL(y,f[k]).mean()); return l
def show(nm,l,base):
    n=len(l)//2; print(f"{nm:44s} n={len(l)} base={base:.4f} gain={l.mean():.5f} ({100*l.mean()/base:.1f}%) halves={l[:n].mean():.4f},{l[n:].mean():.4f} | "+" ".join(f"L{L}:p={boot(l,L)['p']:.4f}" for L in (30,91,182,365))+f" NWt={nw(l):.2f}")
q=ef["2019-06-01":].dropna(subset=H+["k3","y"]); q=q.assign(liv=q.k3+.5*np.log(q.rv.rolling(1).mean()))
print("== R5 ETH"); r5=cmp(q,H,H+["k3"],"ETH R5 (study: 0.01291, base .2388)"); print(r5.groupby(r5.index.year).mean().round(4).to_dict())
q60=q.dropna(); cmp(q60,H+["h60"],H+["h60","k3"],"ETH R5, base also has 60-day variance")
s=wf(q[H].values,q.y.values); s2=wf(q[H].values,q.y.values,window=365); k=np.isfinite(s); y=q.y.values[k]
show("ETH: base on last 365d vs base expanding",pd.Series(QL(y,s[k])-QL(y,s2[k]),q.index[k]),QL(y,s[k]).mean())
print("== BTC"); bf=feats(dayvar(btc,0),ab); rr=((call-put)/ab).reindex(bf.index).ffill(limit=3); bf["k1"]=rr; bf["k2"]=rr-rr.shift(5); bf["k4"]=np.log(iv1.reindex(bf.index).ffill(limit=3)/ab.reindex(bf.index).ffill(limit=3))
K=["k1","k2","k3","k4"]; b=bf["2019-06-01":].dropna(subset=H+K+["y"])
h2=cmp(b,H,H+K,"BTC H2 (study .01749, base .23672)"); print(h2.groupby(h2.index.year).mean().round(4).to_dict()); b3=cmp(b,H,H+["k3"],"BTC k3 only")
X=b[H+K].values; Y=b.y.values; ad=wf(X,Y); fr=wf(X,Y,every=10**9); sc=wf(X,Y,mode="scale"); k=np.isfinite(ad); y=Y[k]; S=lambda a,c:pd.Series(QL(y,a[k])-QL(y,c[k]),b.index[k])
print("== R8, frozen fit ends",b.index[495].date()); r8=S(fr,ad); show("R8 (study .01617, base .23540)",r8,QL(y,fr[k]).mean()); print(r8.groupby(r8.index.year).mean().round(4).to_dict())
show("  frozen slopes, only level rescaled vs frozen",S(fr,sc),QL(y,fr[k]).mean()); show("  full refit vs level-rescaled",S(sc,ad),QL(y,sc[k]).mean())
Xb=b[H].values; bfz=wf(Xb,Y,every=10**9); bad=wf(Xb,Y); show("  plain base (no options): refit vs frozen",S(bfz,bad),QL(y,bfz[k]).mean()); show("  frozen with options vs refit plain base",S(bad,fr),QL(y,bad[k]).mean())
print("mean y/forecast frozen",(y/fr[k]).mean(),"refit",(y/ad[k]).mean(),"rescaled",(y/sc[k]).mean())
for s0 in (365,730,1000):
    f1=wf(X,Y,start=s0,every=10**9); a1=wf(X,Y,start=s0); kk=np.isfinite(f1); l=QL(Y[kk],f1[kk])-QL(Y[kk],a1[kk]); show(f"  R8 with first fit at {s0} rows",pd.Series(l,b.index[kk]),QL(Y[kk],f1[kk]).mean())
print("== independence"); j=pd.concat([r5.rename("e"),b3.rename("b"),h2.rename("h")],axis=1).dropna(); print("n",len(j),"daily gain corr\n",j.corr().round(2).to_string()); m=j.resample("QE").mean(); print("quarterly corr",m.corr().round(2).to_dict()["e"])
u=pd.concat([np.log(q.y).rename("a"),np.log(b.y).rename("b"),q.k3.rename("ka"),b.k3.rename("kb")],axis=1).dropna(); print("corr of ETH/BTC target",u.a.corr(u.b).round(2),"of k3",u.ka.corr(u.kb).round(2))
Z=j.assign(o=1); be=np.linalg.lstsq(np.c_[np.ones(len(j)),j.b],j.e,rcond=None)[0]; print("ETH gain on BTC gain: intercept",be[0].round(5),"slope",be[1].round(2)); res=j.e-be[1]*j.b; print("ETH gain left after BTC's",boot(res))
q2=q.assign(kb=b.k3.reindex(q.index)).dropna(subset=H+["k3","kb","y"]); cmp(q2,H,H+["kb"],"ETH predicted with BITCOIN's option input"); cmp(q2,H+["kb"],H+["kb","k3"],"ETH's own option input on top of BTC's")
big=r5.sort_values(ascending=False); print("share of R5 total from best 5% of days",big[:len(big)//20].sum()/r5.sum()); 
for nm,l in (("R5",r5),("R8",r8),("H2",h2)): 
    x=[l.drop(l[l.index.year==t].index).mean() for t in sorted(set(l.index.year))]; print(nm,"drop-one-year gains",np.round(x,4))
