"""Rebuild TM-BTCOTH, TM-BANDIT, RISK-SPLIT, GOLD-CALM from raw daily prices with own code. Trade the day after the signal is known + 1."""
from common_b import *
P=btc(); g=cs(f"{RAW}/y_GLD.csv","adj")
def up(c,n): return (c>c.shift(n)).astype(float)
def on50(c): return (c.rolling(50).mean()>c.rolling(200).mean()).astype(float)
def book(c,sig,fee,lag=1,ppy=365):
    r=c.pct_change().fillna(0); v=r.ewm(halflife=20,min_periods=30).std(); u=v.expanding(60).median(); h=(sig*(.8*u/v).clip(upper=1)).shift(lag).fillna(0)
    h=h.where((h-h.shift(1)).abs()>.05).ffill().fillna(0); x=h*r-h.diff().abs().fillna(0)*fee; return x/u.shift(lag)
def four(c,N=(30,91,365)): return (up(c,N[0])+up(c,N[1])+up(c,N[2])+on50(c))/4
O={}
print("TM-BTCOTH: vote of 4 speeds less 30-day rule, yearly reward for risk")
for nm,a,e in (("Bitcoin 2011-06..2015-07","2011-06-01","2015-07-19"),("Bitcoin 2015-07..2025-06","2015-07-20","2025-06-30"),("Bitcoin all","2011-06-01","2025-06-30")):
    for fee in (.0015,):
        x=pd.DataFrame(dict(n=book(P,four(P),fee),o=book(P,up(P,30),fee)))[a:e].dropna()
        for L in (91,182): O["oth",nm,L]=rep(f"{nm} L{L}",dsr(365)(x.values),boot(dsr(365),x.values,L))
C=pd.read_parquet(f"{RAW}/income/coins.parquet"); C=C[C.date<END]; bad=("USDCUSDT BUSDUSDT TUSDUSDT FDUSDUSDT USDPUSDT DAIUSDT EURUSDT GBPUSDT PAXUSDT USDSUSDT SUSDUSDT AUDUSDT USTCUSDT PAXGUSDT WBTCUSDT AEURUSDT XUSDUSDT EURIUSDT USDSBUSDT USTUSDT WBETHUSDT BNSOLUSDT XAUTUSDT USDEUSDT BTCUSDT USD1USDT BFUSDUSDT").split()
W=C[~C.s.isin(bad)].pivot(index="date",columns="s",values="c"); W.index=W.index.astype("datetime64[ns]"); W=W.loc[:,W.notna().sum()>800]
if "quick" not in sys.argv:
    N={};Od={}
    for s in list(W)[:0 if "quick" in sys.argv else None]:
        c=W[s].dropna(); c=c.asfreq("D").ffill(limit=2).dropna()
        if len(c)<800: continue
        N[s]=book(c,four(c),.0015)[365:]; Od[s]=book(c,up(c,30),.0015)[365:]
    N,Od=pd.DataFrame(N),pd.DataFrame(Od); K=N.notna().sum(axis=1)>=5; N,Od=N[K],Od[K]; m=N.shape[1]; J=np.c_[N.values,Od.values]
    def avg(Z):
        a,o=Z[:,:m],Z[:,m:]; f=lambda q:np.nanmean(q,0)/np.nanstd(q,0)*365**.5; d=f(a)-f(o); w=np.isfinite(a).sum(0); k=np.isfinite(d)&(w>200); return np.average(d[k],weights=w[k])
    f=lambda q:np.nanmean(q,0)/np.nanstd(q,0)*365**.5; d=f(N.values)-f(Od.values); yrs=N.notna().sum().values/365; print("  coins",m,"weighted mean",round(avg(J),3),"share better",round((d>0).mean(),2),"raw sd",round(np.nanstd(d),3)); bs=boot(avg,J,91,400); rep("coins mean, common dates",avg(J),bs); O["oth","coins"]=(avg(J),bs.std())
    # per-coin sampling error of the paired difference, for the true spread
    se=np.array([boot(dsr(365),np.c_[N[s].dropna(),Od[s].dropna()],91,200).std() for s in N]); tau=np.sqrt(max(0,np.nanvar(d)-np.nanmean(se**2))); print("  true spread between coins",round(tau,3),"mean own error",round(np.nanmean(se),3))
    def comb(items,tau_mean):
        """Bitcoin's own value: class mean with spread as prior, then own independent measures"""
        m0,s0=tau_mean; v=[s0**2]+[e*e for _,e in items]; x=[m0]+[a for a,_ in items]; w=1/np.array(v); return float((w*x).sum()/w.sum()),float(w.sum()**-.5)
    r=comb([O["oth","Bitcoin 2011-06..2015-07",91],O["oth","Bitcoin 2015-07..2025-06",91]],(avg(J),np.hypot(bs.std(),tau))); print("  POOLED for Bitcoin",[round(q,3) for q in r],"points",round(13.48*r[0],2),round(13.48*r[1],2),"upper",round(13.48*(r[0]+1.645*r[1]),2))
print("Bitcoin/gold allocation: books of trend; annual SR difference")
gb=book(g,on50(g),.0004); 
for nm,a,e in (("2011-06..2015-07","2011-06-01","2015-07-19"),("2015-07..2025-06","2015-07-20","2025-06-30"),("all","2011-06-01","2025-06-30")):
    ix=g.index; bp=book(P,up(P,30),.0015); bw=bp.cumsum().reindex(ix,method="ffill").diff(); X=pd.DataFrame(dict(a=bw,b=gb)).dropna()
    # risk of the traded books, raw returns for allocation (Bitcoin 85% cap style): undo unit risk for the vol split
    ra=P.pct_change(); va=(book(P,up(P,30),.0015)*ra.ewm(halflife=20,min_periods=30).std().expanding(60).median().shift(1)); A=va.cumsum().reindex(ix,method="ffill").diff(); B=gb*g.pct_change().ewm(halflife=20,min_periods=30).std().expanding(60).median().shift(1); Q=pd.DataFrame(dict(A=A,B=B)).dropna()
    s1,s2=Q.A.rolling(60).std(),Q.B.rolling(60).std(); w=(s2/(s1+s2)).clip(.2,.8).shift(2); p=pd.Series(Q.index.to_period("M"),Q.index); w=w.where(p!=p.shift(1)).ffill()
    rs_=w*Q.A+(1-w)*Q.B-2*w.diff().abs().fillna(0)*.0005; z=(1/(1+np.exp(-10*(Q.A.rolling(63).sum()-Q.B.rolling(63).sum())))).shift(2); 
    x=pd.DataFrame(dict(n=rs_,o=.5*Q.A+.5*Q.B))[a:e].dropna(); 
    for L in (63,126,252): O["split",nm,L]=rep(f"RISK-SPLIT {nm} L{L} mean weight Bitcoin {w[a:e].mean():.2f}",dsr(252)(x.values),boot(dsr(252),x.values,L))
    k=z[a:e].mean(); y=pd.DataFrame(dict(n=z*Q.A+(1-z)*Q.B-2*z.diff().abs().fillna(0)*.0005,o=k*Q.A+(1-k)*Q.B))[a:e].dropna(); rep(f"TM-BANDIT {nm}",dsr(252)(y.values),boot(dsr(252),y.values,63))
    y=x.groupby(x.index.year).apply(lambda q:round(dsr(252)(q.values),2)).to_dict(); print("   split by year",y)
print("START DATE")
def pairs():
    ix=g.index; med=lambda c:c.pct_change().ewm(halflife=20,min_periods=30).std().expanding(60).median().shift(1)
    A=(book(P,up(P,30),.0015)*med(P)).cumsum().reindex(ix,method="ffill").diff(); B=gb*med(g); return pd.DataFrame(dict(A=A,B=B)).dropna()
Q=pairs(); s1,s2=Q.A.rolling(60,min_periods=40).std(),Q.B.rolling(60,min_periods=40).std(); w=(s2/(s1+s2)).clip(.2,.8).shift(2); p=pd.Series(Q.index.to_period("M"),Q.index); w=w.where(p!=p.shift(1)).ffill(); x0=pd.DataFrame(dict(n=w*Q.A+(1-w)*Q.B-2*w.diff().abs().fillna(0)*.0005,o=.5*Q.A+.5*Q.B)).dropna(); f4=pd.DataFrame(dict(n=book(P,four(P),.0015),o=book(P,up(P,30),.0015))); f4=f4[P.expanding().count()>=200].dropna()
print("first days",x0.index[0],f4.index[0])
for a in ("2010-10-01","2011-02-15","2011-06-01","2012-01-01"):
    for n,x,q in (("split",x0,252),("4 speeds",f4,365)):
        y=x[a:"2015-07-19"]; rep(f"{n} from {a}",dsr(q)(y.values),boot(dsr(q),y.values,91 if q==365 else 63))
