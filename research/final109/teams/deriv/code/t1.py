"""CME one-month futures against funding."""
from cm import *;from yt import y
import zipfile
def hourly(c):
    L=[]
    for f in sorted(glob.glob(f"{RAW}/{'spot' if c=='BTC' else 'coins/ETH'}/*.zip")):
        z=zipfile.ZipFile(f);a=pd.read_csv(z.open(z.namelist()[0]),header=None,dtype=str,usecols=[0,4]);L.append(a[a[0].str.isdigit()].astype(float))
    a=pd.concat(L);a.index=pd.to_datetime(np.where(a[0]>1e14,a[0]/1e6,a[0]/1e3),unit="s");a=a[~a.index.duplicated()].sort_index();return a[4]
fu=pd.read_parquet(f"{RAW}/income/funding.parquet");fu=fu[fu.s.isin(["BTCUSDT","ETHUSDT"])];fu["d"]=(pd.to_datetime(fu.t,unit="s")-pd.Timedelta(seconds=60)).dt.normalize();F=fu.groupby(["d","s"]).f.sum().unstack()
if __name__!="__main__":raise SystemExit
R=[];BS={}
for c,sy in(("BTC","BTC%3DF"),("ETH","ETH%3DF")):
    h=hourly(c);print(c,h.index[0],h.index[-1],(h.index[1]-h.index[0]))
    q=y(sy).dropna(subset=["c"]);q.index=q.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None).normalize()
    # settle is about 15:00-16:00 Chicago; spot at 16:00 New York (bar opening 15:00 NY)
    t=(q.index+pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    step=h.index[1]-h.index[0];sp=h.reindex(t-step).values;b_=pd.Series(q.c.values/sp-1,q.index);b_=b_[b_.abs()<.15];BS[c]=b_
    # last Friday of month = expiry
    for m in pd.period_range("2019-09" if c=="BTC" else "2021-03","2025-05",freq="M"):
        lf=lambda p:max(d for d in pd.date_range(p.start_time,p.end_time.normalize()) if d.weekday()==4)
        a,z=lf(m),lf(m+1);w=b_[(b_.index>a)&(b_.index<=a+5*D)]
        if len(w)<2:continue
        # median of first three sessions, scaled to whole life for days lost
        pr=float(w.iloc[:3].median());st_=w.index[1] if len(w)>1 else w.index[0];f=F[c+"USDT"][st_+D:z]
        if len(f)<20:continue
        R.append(dict(c=c,m=m,prem=100*pr,fund=100*f.sum(),days=len(f)))
T=pd.DataFrame(R);T["g"]=T.prem-T.fund;T["net"]=T.g-.06;T["net2"]=T.g-.12
f=lambda k,c="net":r4(tstat(T[c][k],T.m[k].astype(str)))
a=T.net<9e9;y0=T.m.dt.year if hasattr(T.m,'dt') else None
print("ALL",f(a),"x2",f(a,"net2")["value"]);print("BTC",f(T.c=="BTC"));print("ETH",f(T.c=="ETH"));L=T.m>=pd.Period("2022-01")
print("since22",f(L));print("BTC s22",f(L&(T.c=="BTC")));print("ETH s22",f(L&(T.c=="ETH")));print(T.groupby([T.m.dt.year,"c"])[["prem","fund","net"]].mean().round(2));T.astype({"m":str}).to_parquet("out/t1.parquet")
