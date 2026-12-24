"""US test, fixed before looking: M1 as first published (quarterly vintages 1980 to January 2020), 3-month growth against its last 36 months; long/short S&P 500 for the next three months from daily closes, less T-bills, constant risk, .05% a side."""
from common_b import *; import glob
n=pd.read_parquet(f"{RAW}/r153_quant/new.parquet"); a=n[n.m=="^GSPC"].set_index("date").adj; a.index=pd.DatetimeIndex(a.index).astype("datetime64[ns]"); b_=cs(f"{RAW}/f109_slow/y/^GSPC.csv").iloc[:,0]; s=pd.concat([a,b_[b_.index>a.index[-1]]]).sort_index(); s=s[~s.index.duplicated()]; print(s.index[0],s.index[-1],len(s))
tb=cs(f"{RAW}/f109_slow/fred/TB3MS.csv").iloc[:,0].astype(float)/1200
rev=None; Q=[]
fs=sorted(glob.glob(f"{RAW}/f109_devil_b/us/*.csv")); last=pd.to_numeric(cs(fs[-1]).iloc[:,0],errors="coerce")
def z_(m): x=np.log(m).diff(3); return ((x-x.shift(1).rolling(36,min_periods=18).mean())/x.shift(1).rolling(36,min_periods=18).std()).clip(-2.5,2.5)
for f in fs:
    v=pd.Timestamp(f.split("/")[-1][:-4]); m=pd.to_numeric(cs(f).iloc[:,0],errors="coerce").dropna(); z=z_(m).dropna(); 
    if len(z)<12: continue
    t0=(v+pd.offsets.MonthEnd(0)); t1=t0+pd.offsets.MonthEnd(3); p0,p1=s.asof(t0),s.asof(t1); r=np.log(s[:t0]).diff().tail(120).std()*252**.5; ex=p1/p0-1-3*tb.asof(t0); Q.append((v,z.iloc[-1],(v.year-z.index[-1].year)*12+v.month-z.index[-1].month,ex,r))
T=pd.DataFrame(Q,columns="v z age ex vol".split()).set_index("v"); T["h"]=(T.z*.1/T.vol).clip(-1.5,1.5); T["x"]=T.h*T.ex-T.h.diff().abs().fillna(0)*.0005; T["long"]=.1/T.vol*T.ex; print(T.age.value_counts().to_dict(),len(T))
for nm,q in (("all",T),("1980-1999",T[:"1999"]),("2000-2020",T["2000":])):
    rep(f"{nm} SR first-published M1",sr(q.x,4),boot(lambda y:sr(y[:,0],4),q.x.values[:,None],4)); 
    e=q.h*(q.ex-T.ex.shift(1).expanding(8).mean().reindex(q.index)); e=e.dropna(); rep("   own drift removed",sr(e,4),boot(lambda y:sr(y[:,0],4),e.values[:,None],4)); print("   link of clue with next quarter",round(q[["z","ex"]].corr(method="spearman").iloc[0,1],3))
print("SAME RECIPE, revised figures of January 2020")
m=pd.to_numeric(cs(f"{RAW}/f109_devil_b/us_revised.csv").iloc[:,0],errors="coerce").dropna(); zr=z_(m)
for nm,a in (("1980-2020",1980),("1963-1979",1963)):
    q=[]
    for v in pd.date_range(f"{a}-01-01","2019-10-31" if a==1980 else "1979-10-31",freq="QE-JAN"):
        t0,t1=v,v+pd.offsets.MonthEnd(3); z=zr.asof(v-pd.DateOffset(months=1)-pd.Timedelta(days=15)); r=np.log(s[:t0]).diff().tail(120).std()*252**.5; ex=s.asof(t1)/s.asof(t0)-1-3*tb.asof(t0); q.append((np.clip(z*.1/r,-1.5,1.5)*ex,ex,z))
    q=pd.DataFrame(q).dropna(); rep(f"{nm} SR revised",sr(q[0],4),boot(lambda y:sr(y[:,0],4),q[0].values[:,None],4))
av=s.resample("MS").mean(); r=av.pct_change(); v=r.rolling(12,min_periods=6).std().shift(1)
for lag in (2,3,4):
    h=((zr*.1/12**.5).rolling(3,min_periods=1).mean().shift(lag).reindex(r.index)/v).clip(-1.5,1.5); x=(h*r-h.diff().abs()*.0005)["1962":"2020-03"].dropna(); rep(f"team's monthly recipe, revised, lag {lag}",sr(x,12),boot(lambda y:sr(y[:,0],12),x.values[:,None],12))
