"""K8 netting and VV-FLOW ceiling."""
from cm import *
h=M.h_btc[pd.Timestamp("2020-07-01"):];to=float(h.diff().abs().sum()/len(h)*365);print("trend turnover a year of the half",to,"saving if spot .10 -> perp .05, points",.5*to*.05,"range by half-years",[(round(.5*.05*365*float(x.diff().abs().mean()),3)) for _,x in h.groupby(pd.PeriodIndex(h.index,freq='Y'))])
# most a better forecast of swings is worth: 30-day trend, size = target/forecast
A_=pd.read_parquet(f"{RAW}/income/coins.parquet");A_=A_[~A_.s.str.contains(BAD)].drop_duplicates(["s","date"]);C=A_.pivot(index="date",columns="s",values="c").asfreq("D");Q=A_.pivot(index="date",columns="s",values="qv").asfreq("D");n=C["2018":].notna().sum();S_=list(Q[n[n>1600].index].median().sort_values(ascending=False).index[:60]);r=C[S_].pct_change(fill_method=None).clip(-.9,3)
v0=((r**2).ewm(alpha=.06,min_periods=30).mean()**.5).shift(1);vt=((r**2).rolling(5).mean()**.5).shift(-4)  # true swing of today and next 4 days
up=(C[S_]>C[S_].shift(30)).shift(1)
def acc(v):w=(up*(.4/365**.5/v).clip(upper=.85)).where(v.notna()).fillna(0);return w*r.fillna(0)-w.diff().abs().fillna(0)*.001
lam=np.exp(np.log(v0)-0);O={}
def gains(v):
    out={}
    for s in S_:
        k=(v0[s].notna()&vt[s].notna());k&=k.index>="2018-06-01";a,c=acc(v0)[s][k],acc(v)[s][k];out[s]=b.gain(a,c,B=50)["gain"]
    return pd.Series(out)
def pooled(v):
    a,c=acc(v0),acc(v);k=v0.notna()&vt.notna();x=a.where(k);z=c.where(k)*(a.where(k).std()/c.where(k).std());m=(z-x).mean(axis=1)["2018-06-01":];return boot(m)
print("perfect 5-day swing, coins",r4(pooled(vt)),"BTC",r4(b.gain(acc(v0)["BTCUSDT"]["2018-06-01":"2025-06-20"],acc(vt)["BTCUSDT"]["2018-06-01":"2025-06-20"])))
# a forecast that removes a share g of the log error (flow inputs removed about 2 to 6 % of it)
from numpy import log,exp
e0=(log(v0)-log(vt)).replace([np.inf,-np.inf],np.nan);e0=e0-e0.stack().mean()
for g in(.02,.05,.1,.25):
    v=exp(log(v0)-g*e0);print("error cut by",g,r4(pooled(v)),"BTC",round(b.gain(acc(v0)["BTCUSDT"]["2018-06-01":"2025-06-20"],acc(v)["BTCUSDT"]["2018-06-01":"2025-06-20"])["gain"],3))
print("mean squared log error",float((e0**2).stack().mean()))
print("---- BTC with errors, points of MINT (half account)")
B0,k=acc(v0)["BTCUSDT"]["2018-06-01":"2025-06-20"],None
for g in(.02,.05,.1):
    z=b.gain(B0,acc(exp(log(v0)-g*e0))["BTCUSDT"]["2018-06-01":"2025-06-20"]);print(g,round(.5*z["gain"],3),round(.5*z["se"],3),"upper",round(.5*z["hi"],3))
