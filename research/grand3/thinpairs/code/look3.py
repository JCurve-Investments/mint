from money import *; import sys
M="2020-09 2020-12 2021-03 2021-07 2022-02 2022-06 2023-01 2023-04 2023-10 2024-03 2024-08 2025-02".split(); R=load(M); have=sorted(R.m.unique()); print(have); P=pdload(have)
pr=lambda x:{k:float(v) for k,v in x.items() if k in("n","pm","net","se","won","usd_mo","days")}
np_=P.groupby("q").apply(lambda g:g.groupby("m").apply(lambda h:h[h.tick<=.005].groupby(["b"]).ngroups).mean()); print("pairs a month",np_.round().to_dict())
for d in (.05,.08,.12):
    z=fills(R,d=d,D=2); print("== d",d,pr(cl(z)))
    for q,g in z.groupby("q"): print("  ",q,pr(cl(g)),"% a month on all pairs of this quote",round(cl(g).get("usd_mo",0)/200/np_[q]*100,2))
    for c,ths in (("rng",(.03,.05,.1)),("dn60",(.01,.03)),("dn300",(.02,)),("bdn60",(.003,))):
        for th in ths: k=(R[c]<th) if c=="rng" else (R[c]>-th); print("   only if",c,th,pr(cl(fills(R,d=d,D=2,keep=k))))
Q={"dollar":["USDC","FDUSD","TUSD","BUSD"],"coin":["BTC","ETH","BNB"],"dollar+coin":["USDC","FDUSD","TUSD","BUSD","BTC","ETH","BNB"],"TRY":["TRY"]}
for n,q in Q.items():
    for d in (.05,.08):
        z=fills(R,d=d,D=2,keep=(R.rng<.1))
        for mode in ("c3","c5"):
            S=score(P,q,14,mode)
            print(n,d,mode,{N:(rep(*run(z,S,N,1000),1000).get("pct_month"),rep(*run(z,S,N,10000),10000).get("pct_month")) for N in(10,25,50,100)})
