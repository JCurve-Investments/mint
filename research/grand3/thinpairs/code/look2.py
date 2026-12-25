import sys; from money import *
ms=sys.argv[1:]; R=pd.concat([pd.read_parquet(f"{D}ts_{m}.parquet").assign(m=m) for m in ms if os.path.exists(f"{D}ts_{m}.parquet")],ignore_index=True); have=sorted(R.m.unique()); print(have); P=pdload(have)
for d in (.03,.04,.05,.07,.1,.15):
    print(d,{D_:{k:float(v) for k,v in cl(fills(R,d=d,D=D_)).items() if k in("pm","net","se","won","usd_mo","days")} for D_ in(1,2,5,60)})
Q3=["USDC","FDUSD","TUSD","BUSD"]
for d in (.03,.05,.1):
    z=fills(R,d=d,D=2)
    for N in (10,20,50,100): 
        print(d,N,"W=1000",rep(*run(z,score(P,Q3),N,1000),1000),"W=10000",rep(*run(z,score(P,Q3),N,10000),10000)["pct_month"])
