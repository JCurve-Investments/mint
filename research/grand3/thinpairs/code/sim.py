import pandas as pd,numpy as np,os
D="/home/user/w/data/r3/thinpairs/"; COST=.40
def load(ms): return pd.concat([pd.read_parquet(f"{D}tk_{m}.parquet").assign(m=m) for m in ms if os.path.exists(f"{D}tk_{m}.parquet")],ignore_index=True)
def fills(R,d=.05,D=2,keep=None,maxtick=.005,cool=300,cost=COST,ex=None,own=True,depth=None):
    """one row a fill. keep: mask (True = our order was there). depth: per-row distance instead of d"""
    dd=d if depth is None else depth; F=R[f"F{D}"].values; lim=F*(1-dd)
    if own: lim=np.fmin(lim,R[f"own{D}"].values)
    st=R.step.values; bid=np.floor(lim/st+1e-6)*st; k=R.sell.values&(R.p.values<np.minimum(bid-.99*st,bid*(1-.0002)))&(R.tick.values<=maxtick)&np.isfinite(F)&(bid>0)
    if keep is not None: k&=np.asarray(keep)
    z=R[k].assign(bid=bid[k],sec=np.floor(R.t.values[k])); 
    if not len(z): return z.assign(net=[],amt=[],under=[],pair=[],day=[])
    z["pair"]=z.b+z.q; und=z.groupby(["pair","sec"]).usd.sum(); z=z.sort_values(["pair","t"]).drop_duplicates(["pair","sec"]); z["under"]=und.reindex(pd.MultiIndex.from_frame(z[["pair","sec"]])).values
    keep_=[]; lp=None; lt=0
    for p,t in zip(z.pair.values,z.sec.values):
        ok=p!=lp or t-lt>=cool
        if ok: lp,lt=p,t
        keep_.append(ok)
    z=z[keep_].copy(); xc=ex or f"x{D}"; z["net"]=100*(z[xc]/z.bid-1)-cost; z["day"]=z.t//86400; return z
def cl(z,u=200):
    if len(z)<3: return dict(n=len(z))
    g=z.groupby("day").net.agg(["sum","count"]); m=g["sum"].sum()/g["count"].sum(); se=(((g["sum"]-m*g["count"])**2).sum())**.5/g["count"].sum(); a=np.minimum(.5*z.under,u); mo=z.m.nunique()
    return dict(n=len(z),pm=round(len(z)/mo),days=len(g),net=round(m,2),se=round(se,2),won=round((z.net>0).mean(),2),worst=round(z.net.min(),1),usdnet=round((z.net*a).sum()/a.sum(),2),usd_mo=round((z.net*a).sum()/100/mo),med_under=round(z.under.median()))
