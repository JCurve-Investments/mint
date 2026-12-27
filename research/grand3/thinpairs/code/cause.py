import sys,json; from sim import *
M="2020-09 2020-12 2021-03 2021-07 2022-02 2022-06 2023-01 2023-04 2023-10 2024-03 2024-08 2025-02".split()
if __name__=="__main__":
    R=load(M); O={}; z60=fills(R,D=60); z2=fills(R,D=2); O["fast 2s"]=cl(z2); O["one minute old"]=cl(z60)
    # a slow fill is 'stale' when the same trade is no longer 5% under the price of 2 seconds before
    st=z60.p>=z60.F2*.95; O["slow fills that are stale"]=dict(share=round(float(st.mean()),2),stale=cl(z60[st]),true=cl(z60[~st]))
    # the sweep: all seller trades of the same pair within the same second
    S=R[R.sell].assign(sec=np.floor(R.t[R.sell]),pair=R.b[R.sell]+R.q[R.sell]).groupby(["pair","sec"]).agg(prints=("p","size"),lo=("p","min"),hi=("p","max"),usd=("usd","sum"),ms=("t",lambda t:1000*(t.max()-t.min())))
    j=S.reindex(pd.MultiIndex.from_frame(z2[["pair","sec"]])).reset_index(drop=True); z2=z2.reset_index(drop=True)
    O["sweep"]=dict(median_usd=round(j.usd.median()),q25=round(j.usd.quantile(.25)),q75=round(j.usd.quantile(.75)),one_instant=round(float((j.ms<=5).mean()),2),share_of_day_volume=round(float((j.usd/z2.thinvol).median()),3),lowest_under_fair=round(float((100*(j.lo/z2.F2-1)).median()),1),trades_that_day=round(z2.ntr.median()))
    f=z2.F2; c=lambda x:round(float((100*(x/f-1)).median()),2); O["where the thin pair trades next, % from fair before (median)"]=dict(after60s=c(z2.thin60),after600s=c(z2.thin600)); O["busy pair, % from fair before (mean)"]={k:round(float((100*(z2[k]/f-1)).mean()),2) for k in("c2","c10","c60","c300","c900","c3600")}
    h=(z2.t//3600%24).astype(int); O["net by six hours (UTC)"]={f"{a}-{a+6}":cl(z2[(h>=a)&(h<a+6)]) for a in(0,6,12,18)}; s=z2.t%60; O["share in the first 2 s of a minute (chance .033)"]=round(float((s<2).mean()),3); O["first 5 s of an hour (chance .0014)"]=round(float((z2.t%3600<5).mean()),4)
    r=z2.pair.map(z2.pair.value_counts()); O["share of fills from the 10% busiest pairs"]=round(float(z2.pair.value_counts().pipe(lambda v:v.iloc[:max(1,len(v)//10)].sum()/v.sum())),2)
    O["by quote"]={q:cl(g) for q,g in z2.groupby("q")}; O["by month"]={q:cl(g) for q,g in z2.groupby("m")}
    O["by coin's fall in the 60 s before"]={n:cl(z2[k]) for n,k in (("under .5%",z2.dn60>-.005),(".5 to 2",(z2.dn60<=-.005)&(z2.dn60>-.02)),("over 2",z2.dn60<=-.02))}
    O["by daily volume of the thin pair"]={str(k):cl(g) for k,g in z2.groupby(pd.cut(z2.thinvol,[0,1e4,1e5,1e6,1e12]))}
    json.dump(O,open("../out/cause.json","w"),indent=1,default=float); [print(k,json.dumps(v,default=float)) for k,v in O.items()]
