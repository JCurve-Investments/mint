"""Bitcoin's own jumps over the whole history (Coinbase to October 2017, Binance after), at spot cost and at perpetual cost."""
from cm import *
d=pd.read_parquet(f"{NEW}/coinbase15.parquet");d=d[(d.s=="BTC")&(d.t<pd.Timestamp("2017-11-01").value//10**9)].drop_duplicates("t").set_index("t").c.sort_index()
m=pd.read_parquet(f"{RAW}/trend/m_BTCUSDT.parquet",columns=["t","c"]);m=m[(m.t*60>=pd.Timestamp("2017-11-01").value//10**9)&(m.t*60<END.value//10**9)&(m.t%15==14)];b2=pd.Series(m.c.values.astype(float),(m.t.values//15)*900);c0=pd.concat([d,b2]);c0=c0[~c0.index.duplicated()].sort_index();i=np.arange(c0.index[0],c0.index[-1]+900,900);cc=c0.reindex(i);c=cc.ffill(limit=8).values
r=np.r_[np.nan,np.log(c[1:]/c[:-1])];sd=np.sqrt(pd.Series(r*r).rolling(672,min_periods=538).mean().shift(1)).values;z=np.nan_to_num(r/sd);L=[];fr=0
for j in np.flatnonzero(np.abs(z)>5):
    if j<fr or j+97>=len(c) or not np.isfinite(cc.values[j]):continue
    fr=j+96;e=np.sign(z[j]);L.append((i[j],e,100*e*(c[j+97]/c[j+1]-1)))
E=pd.DataFrame(L,columns=["t","d","g"]).dropna();w=(E.t//604800).values;y=pd.to_datetime(E.t,unit="s").dt.year
q=lambda k,x=0:r4(tstat(E.g[k]-x,w[k]));a=(E.g<999);print("all gross",q(a),"net .20",q(a,.2)["value"],"net .10",q(a,.1),"net .12 x2 .24",q(a,.24)["value"]);print("up",q(E.d>0),"down",q(E.d<0));print("before Nov 2017",q(y<2018 if False else E.t<1509494400),"after",q(E.t>=1509494400));print(E.g.groupby(y).agg(["mean","size"]).round(2).T)
dd=pd.to_datetime(E.t+87300,unit="s").dt.normalize();f=lambda k,x:pd.Series((E.g/100-k*x).values,dd).groupby(level=0).sum().reindex(pd.date_range("2015-08-01",END-D)).fillna(0)
for x in(.002,.001):o=J(f(0,x),f(1,x),f(2,x),"JUMPS");print("round trip",x,{k:o[k] for k in("eq_pp","se","hi","x2cost_pp","gross_pp","own","window")})
u=E.d>0;f=lambda k,x:pd.Series((E.g[u]/100-k*x).values,dd[u]).groupby(level=0).sum().reindex(pd.date_range("2015-08-01",END-D)).fillna(0);o=J(f(0,.001),f(1,.001),f(2,.001),"x_jumps_up");print("rises only .10",{k:o[k] for k in("eq_pp","se","hi","x2cost_pp")})
