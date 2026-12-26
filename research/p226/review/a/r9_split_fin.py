import warnings; warnings.filterwarnings("ignore")
from own import *
import zipfile,io
M=mint(); B=M.best; T=tb()
# ---- hourly Bitcoin price, own reader: value at the hour t = close of the candle that ends at t
d=[]
for g in sorted(glob.glob(f"{RAW}/spot/BTCUSDT-1h-*.zip")):
    z=zipfile.ZipFile(g); a=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,4],dtype=str); d.append(a[a[0].str.isdigit()].astype(float))
a=pd.concat(d); t=np.where(a[0]>1e14,a[0]/1000,a[0]); h=pd.Series(a[4].values,pd.to_datetime(t,unit="ms")+pd.Timedelta(hours=1)); c=json.load(open(f"{RAW}/cb.json")); c=pd.Series([x[4] for x in c],pd.to_datetime([x[0] for x in c],unit="s")+pd.Timedelta(hours=1)).sort_index()
x=pd.concat([c[c.index<h.index[0]],h]).sort_index(); x=x[~x.index.duplicated()]; print("hourly from",x.index[0],"to",x.index[-1]); x=x[x.index<=END].reindex(pd.date_range(x.index[0].ceil("D"),END,freq="h"),method="ffill")
def book(hr):
    """one daily decision at hour hr: 30-day trend, 40% risk target, cap .85, half size 15% under the peak, .2 band; cost .08% + .02 x daily volatility; 3% a year"""
    q=x[x.index.hour==hr]; p=q.values; n=len(p); r=np.r_[np.nan,p[1:]/p[:-1]-1]; v=np.sqrt(pd.Series(r**2).ewm(alpha=1-.5**(1/20),adjust=False).mean()).values; H=np.zeros(n); C=np.zeros(n); held=0.; e=pk=1.; was=0
    for i in range(n):
        if i: e*=1+held*r[i]; pk=max(pk,e)
        on=1. if i>=30 and p[i]>p[i-30] else 0.; s=min(.4/(v[i]*365**.5),1.) if v[i]>0 else 0.; w=min(on*s*(.5 if e<.85*pk else 1.),.85)
        if abs(w-held)>.2 or (w==0 and held>0): C[i]=abs(w-held)*(.0008+.02*v[i]); held=w
        H[i]=held
    hh=pd.Series(H,q.index).reindex(x.index).ffill().shift(1).fillna(0); ref=q.reindex(x.index).ffill().shift(1); z=(hh*x.diff()/ref).fillna(0)-pd.Series(C,q.index).reindex(x.index).fillna(0)-hh*.03/8760; day=(z.index-pd.Timedelta(minutes=1)).normalize(); return z.groupby(day).sum(), hh.groupby(day).mean()
K={hr:book(hr) for hr in range(24)}; four=sum(K[k][0] for k in (0,6,12,18))/4; print("my four-hour mean against MINT's Bitcoin part: corr",round(float(four.reindex(B.index).corr(M.btc)),4),"max diff",float((four.reindex(B.index)-M.btc).abs().max()))
acc=lambda z:(B+.5*(z.reindex(B.index).fillna(0)-M.btc))
g4=[eq(acc(K[k][0]),acc(four)) for k in (0,6,12,18)]; g24=[eq(acc(K[k][0]),acc(four)) for k in range(24)]; print("four parts over each single hour",np.round(g4,2),"average %.2f; over the average of 24 hours %.2f"%(np.mean(g4),np.mean(g24)))
rng=np.random.default_rng(3); n=len(B); L=91; Bk=[]; A4=[acc(K[k][0]).values for k in (0,6,12,18)]; F=acc(four).values
for _ in range(2000): s=rng.integers(0,n,n//L+1); i=((s[:,None]+np.arange(L))%n).ravel()[:n]; Bk.append(np.mean([eq(a[i],F[i]) for a in A4]))
print("   error %.2f, 90%% range %.2f to %.2f"%(np.std(Bk),*np.quantile(Bk,[.05,.95])))
# any mean of 4 books beats the mean single book: averages of other foursomes
o=[]
for s in range(1,6): f=sum(K[k][0] for k in (s,s+6,s+12,s+18))/4; o.append([np.mean([eq(acc(K[k][0]),acc(f)) for k in (s,s+6,s+12,s+18)]), eq(B,acc(f))])
print("other foursomes: gain over own single hours",np.round([a for a,_ in o],2),"against MINT's foursome",np.round([a for _,a in o],2))
