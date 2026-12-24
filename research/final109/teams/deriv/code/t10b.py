"""K8 netting and VV-FLOW ceiling."""
from cm import *
h=M.h_btc[pd.Timestamp("2020-07-01"):];to=float(h.diff().abs().sum()/len(h)*365);print("trend turnover a year of the half",to,"saving if spot .10 -> perp .05, points",.5*to*.05,"range by half-years",[(round(.5*.05*365*float(x.diff().abs().mean()),3)) for _,x in h.groupby(pd.PeriodIndex(h.index,freq='Y'))])
# most a better forecast of swings is worth: 30-day trend, size = target/forecast
A_=pd.read_parquet(f"{RAW}/income/coins.parquet");A_=A_[~A_.s.str.contains(BAD)].drop_duplicates(["s","date"]);C=A_.pivot(index="date",columns="s",values="c").asfreq("D");Q=A_.pivot(index="date",columns="s",values="qv").asfreq("D");n=C["2018":].notna().sum();S_=list(Q[n[n>1600].index].median().sort_values(ascending=False).index[:60]);r=C[S_].pct_change(fill_method=None).clip(-.9,3)
v0=((r**2).ewm(alpha=.06,min_periods=30).mean()**.5).shift(1);vt=((r**2).rolling(5).mean()**.5).shift(-4)  # true swing of today and next 4 days
up=(C[S_]>C[S_].shift(30)).shift(1)
def acc(v):w=(up*(.4/365**.5/v).clip(upper=.85)).where(v.notna()).fillna(0);return w*r.fillna(0)-w.diff().abs().fillna(0)*.001

from numpy import log,exp
e0=(log(v0)-log(vt)).replace([np.inf,-np.inf],np.nan);e0=e0-e0.stack().mean()
def acc2(v,c):w=(up*(.4/365**.5/v).clip(upper=.85)).where(v.notna()).fillna(0);return (w*r.fillna(0)-w.diff().abs().fillna(0)*c)["BTCUSDT"]["2018-06-01":"2025-06-20"]
for g in(.01,.02,.035):
    for c in(.001,.002):z=b.gain(acc2(v0,c),acc2(exp(log(v0)-g*e0),c));print(g,c,round(.5*z["gain"],4),round(.5*z["se"],4),round(.5*z["hi"],4))
