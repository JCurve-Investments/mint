import pandas as pd,numpy as np,sys,json
D="/home/user/w/data/r3/principle/"
def cl(x): 
    if not len(x): return dict(n=0)
    g=x.groupby(x.t//86400).net.agg(["sum","count"]); m=g["sum"].sum()/g["count"].sum(); se=(((g["sum"]-m*g["count"])**2).sum())**.5/g["count"].sum()
    u=np.minimum(.5*x.usd,200); mo=x.m.nunique()
    return dict(n=len(x),per_month=round(len(x)/mo),days=len(g),net=round(float(m),3),se=round(float(se),3),won=round(float((x.net>0).mean()),2),usd_net=round(float((x.net*u).sum()/u.sum()),3),usd_month=round(float((x.net*u).sum()/100/mo)),median_usd=round(float(x.usd.median())))
def load(ms): return pd.concat([pd.read_parquet(f"{D}p9_{m}.parquet") for m in ms])
if __name__=="__main__":
    X=load(sys.argv[1:]); r=X[X.kind=="real"]
    for d in (.02,.03,.05):
        x=r[r.d==d]; print(d,"real",cl(x)); print("   gap before within 1%",cl(x[x.gap.abs()<1])); print("   and over $50 traded",cl(x[(x.gap.abs()<1)&(x.usd>50)])); o=X[(X.kind=="old")&(X.d==d)]; print("   old fair",cl(o[o.gap.abs()<1])) if len(o) else 0; ks=[x.move>-.5,(x.move<=-.5)&(x.move>-2),x.move<=-2]; print("   by coin's own move in the minute: over -.5, -.5 to -2, under -2",[cl(x[k]).get("net") for k in ks],[int(k.sum()) for k in ks])
        for q,g in x[x.gap.abs()<1].groupby("q"): print("      ",q,cl(g))
