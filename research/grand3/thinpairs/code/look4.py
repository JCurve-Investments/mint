from dyn import *
A=[]
for m in sys.argv[1:]:
    if not(os.path.exists(f"{D}min_{m}.npz") and os.path.exists(f"{D}ts_{m}.parquet")): continue
    nm,X,live,br=feats(m); R=pd.read_parquet(f"{D}ts_{m}.parquet").assign(m=m)
    for d in (.03,.05,.08):
        z=fills(R,d=d,D=2); i,j=at(z,nm,m); k=(i>=0)&(j>1440); z=z[k]; i,j=i[k],j[k]
        for n,x in X.items(): r,nl=ranks(x,live) if d==.03 else RK[n]; RK=globals().setdefault("RK",{}); RK[n]=(r,nl); z["rk_"+n]=r[i,j]/nl[j]; z["f_"+n]=x[i,j]
        z["br"]=br[j]; A.append(z.assign(d=d,npairs=nl.mean()))
Z=pd.concat(A); Z.to_parquet(f"{D}look4.parquet"); print(Z.m.unique(), Z.groupby("m").npairs.first().round().to_dict())
for d in (.03,.05,.08):
    z=Z[Z.d==d]; print("=== d",d,cl(z)); a=np.minimum(.5*z.under,200)*z.net/100; tot=a.sum()
    for n in [c for c in z.columns if c.startswith("rk_")]:
        q=z[n]; print("  ",n,"share of fills / of dollars in the top 5, 10, 20, 50% of pairs:",[f"{(q<x).mean():.2f}/{a[q<x].sum()/tot:.2f}" for x in(.05,.1,.2,.5)],"net there",round(z.net[q<.1].mean(),2))
