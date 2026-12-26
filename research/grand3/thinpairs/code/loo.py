import sys,json; from model import *
ms=[m for m in sys.argv[1:] if os.path.exists(f"{D}min_{m}.npz") and os.path.exists(f"{D}ts_{m}.parquet")]; print(ms); O={}
DS=[float(x) for x in os.environ.get('DS','.05,.08').split(',')]
FE={m:feats(m) for m in ms}
for d in DS:
    L=[sample(m,d) for m in ms]; print("d",d,"fills",[len(s["net"]) for s in L]); M=fit(L); print("  chance",dict(zip(FT,np.round(M["b"][1:],2))),"\n  profit",dict(zip(FT,np.round(M["c"][1:],2))))
    acc={}
    for a,m in enumerate(ms):
        Mo=fit([s for s in L if s["m"]!=m]); nm,X,live,br=FE[m]; S=scorem(Mo,X,live); z=fills(pd.read_parquet(f"{D}ts_{m}.parquet").assign(m=m),d=d,D=2)
        for N in (3,5,10,20,40,80):
            for W in (1000,10000): f,days=income(m,z,S,nm,live,N,W/N); acc[N,W,m]=(f.v.sum()/days*30.4/W*100,int(f.ok.sum()),f.net[f.ok].mean() if f.ok.any() else 0)
            for nn,sc in (("r15",X["r15"]),("dev1d",X["dev1d"]),("r60xdev",X["r60"]*X["dev1d"])):
                if N in(5,10,20): f,days=income(m,z,np.where(live,sc,-np.inf),nm,live,N,1000/N); acc[N,nn,m]=(f.v.sum()/days*30.4/10,int(f.ok.sum()),0)
        f,days=income(m,z,np.where(live,1.,-np.inf),nm,live,1,200); n=live[:,1440:].sum(0).mean(); acc["all",0,m]=(f.v.sum()/days*30.4/(200*n)*100,int(f.ok.sum()),n)
        del S
    for N in (3,5,10,20,40,80):
        for W in (1000,10000): v=[acc[N,W,m][0] for m in ms]; print("   N",N,"W",W,"% a month by month",np.round(v,2),"mean",round(np.mean(v),2),"se",round(np.std(v,ddof=1)/len(v)**.5,2),"fills",[acc[N,W,m][1] for m in ms]) if W==1000 or N in(10,40) else 0

    print("   all eligible pairs, $200 each: % a month",[round(acc["all",0,m][0],2) for m in ms],"pairs",[round(acc["all",0,m][2]) for m in ms],"fills",[acc["all",0,m][1] for m in ms])
    for nn in("r15","dev1d","r60xdev"):
        for N in (5,10,20): v=[acc[N,nn,m][0] for m in ms]; print("   simple rank",nn,N,np.round(v,2),"mean",round(np.mean(v),2))
