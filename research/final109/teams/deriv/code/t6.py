"""S1-STATE as a weekly ranking of coins not used for it. Forecast frozen: nine features, logistic, refit each quarter on the past; one pooled forecast a coin, next 7 days."""
from cm import *;import fast
old={x for x in fast.lists()[1]} if hasattr(fast,"lists") else set(pd.read_parquet(f"{N_}/k15.parquet",columns=["s"]).s.unique())
old|={"BTCUSDT"}
H=pd.concat([pd.read_parquet(f"{NEW}/h1_60.parquet",columns=["s","t","h","l","c"])]+[pd.read_parquet(f"{N_}/{n}.parquet",columns=["s","t","h","l","c"]) for n in("h1_early","h1_new")]).drop_duplicates(["s","t"]);H=H[~H.s.isin(old)];print("coins",H.s.nunique())
ix=pd.date_range("2020-01-01",END,freq="h")[:-1];Z={};R={}
for s,a in H.groupby("s"):
    a=a.assign(d=pd.to_datetime(a.t.astype("int64")*60,unit="s")).set_index("d").sort_index()[["c","h","l"]].astype(float);a=a[~a.index.duplicated()].asfreq("h")
    F_=fast.feat_h(a);F_=F_[F_.index.hour==23];y1=np.log(a.c.shift(-24)/a.c).reindex(F_.index)
    if F_.notna().all(axis=1).sum()<400:continue
    z=fast.wf(F_,y1,h=1,mt=250);z.index=z.index.normalize();Z[s]=z;c=a.c[a.c.index.hour==23];c.index=c.index.normalize();R[s]=c.pct_change(fill_method=None).clip(-.9,3)
Z=pd.DataFrame(Z).reindex(pd.date_range("2020-06-01",END-D));R=pd.DataFrame(R).reindex(Z.index);n=(Z.notna()).sum(axis=1);print("coins a day",n.groupby(n.index.year).mean())
def book(L,cost):
    sig=Z.rolling(3,min_periods=1).mean().where(Z.notna());rk=sig.rank(axis=1,pct=True);m=n>=9;w=((rk>2/3).astype(float)-(rk<=1/3).astype(float));w=w.div(w.abs().sum(axis=1),axis=0).where(m,0.).fillna(0)
    W=0;
    for k in range(L):h=w.where(np.repeat(((np.arange(len(w))%L)==k)[:,None],w.shape[1],1)).ffill().fillna(0);W=W+h/L
    W=W.shift(1).fillna(0);g=(W*R.fillna(0)).sum(axis=1);return g,W.diff().abs().sum(axis=1)
g,t=book(7,0);k=n.shift(1)>=9;x={c:(g-c*.001*t)[k] for c in(0,1,2)};print("days",k.sum(),"turnover a year",t[k].mean()*365)
for c in x:print("cost x",c,r4(boot(x[c])),r4(res.sr(x[c])))
print("since 2022",r4(res.sr(x[1]["2022":])),"to 2021",r4(res.sr(x[1][:"2021"])));y=np.log1p(R).shift(-1);P={s:(Z[s],y[s]) for s in Z};print("honest link",{a:r4(v) for a,v in honest(P).items()})
o=J(x[0],x[1],x[2],"S1-STATE");print({k:o[k] for k in("eq_pp","se","hi","x2cost_pp","gross_pp","window","link_with_mint")})
