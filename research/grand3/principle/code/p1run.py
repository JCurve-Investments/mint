from p1 import *
part=sys.argv[1]; end,a,b=dict(design=("2015-12-31","1996","2015-12-31"),confirm=("2025-06-30","2016","2025-06-30"))[part]
cl,nv,q,ret,T,miss,vol=frames(end); z=zed(q); O=dict(funds=len(cl.columns),missing=miss,share_missing=float(z[a:b].notna().sum(1).mean()))
o,w,bb=book(z,ret,T,a=a,b=b); O["MAIN net"]=st(o.ex); O["gross"]=st(o.long-o.base); O["cost a year"]=round(float(o.cost.mean()*25200),2)
O["double cost"]=st(o.ex-o.cost)
nr=nv.pct_change().where(lambda x:x.abs()<.3); gr=cl.pct_change()-nr   # price change minus asset value change = gap closing
c=lambda R:st(((w-bb)[a:b]*R.fillna(0)[a:b]).sum(1)); O["split: gap closing"]=c(gr); O["split: asset value change"]=c(nr); O["split: payouts"]=c(ret-cl.pct_change().where(ret.notna()))
for g in ("mu","bo","eq"):
    k=[x for x in cl.columns if T[x]==g]; oo,_,_=book(z[k],ret[k],T,a=a,b=b); O["group "+g]=st(oo.ex)
rng=np.random.default_rng(3); pl=[]
for _ in range(30): pl.append(st(book(pd.DataFrame(rng.normal(size=z.shape),z.index,z.columns).where(z.notna()),ret,T,a=a,b=b)[0].eval("long-base"))["pts"])
O["random z gross: mean, sd, max"]=[round(float(f(pl)),2) for f in (np.mean,np.std,np.max)]
O["gap taken 60 sessions early, gross"]=st(book(z.shift(60),ret,T,a=a,b=b)[0].eval("long-base"))
pr=ret.copy(); pr=pr+ (w.shift(-0)>0)*0.025/252; O["planted 2.5"]=st(((w-bb)*pr.fillna(0)).sum(1)[a:b]-o.cost)
O["other side: dearest fifth, gross"]=st(book(-z,ret,T,a=a,b=b)[0].eval("long-base"))
for n,kw in {"same-day close (not allowed)":dict(lag=0),"5 sessions later":dict(lag=5),"hold 13 weeks":dict(H=13),"hold 26 weeks":dict(H=26),"tenth":dict(frac=.1),"third":dict(frac=.33)}.items(): O["net, "+n]=st(book(z,ret,T,a=a,b=b,**kw)[0].ex)
O["years"]={int(y):round(float(g.sum()*100),1) for y,g in o.ex.groupby(o.index.year)}
json.dump(O,open(f"../out/p1_{part}.json","w"),indent=1); [print(k,v) for k,v in O.items()]; o.to_csv(f"{D}../p1_{part}.csv")
