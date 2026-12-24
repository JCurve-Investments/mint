"""JUMPS on Bitcoin and FALL15 on three coins, Coinbase, before November 2017."""
from cm import *
d=pd.read_parquet(f"{NEW}/coinbase15.parquet").drop_duplicates(["s","t"]);d=d[d.t<pd.Timestamp("2017-11-01").value//10**9]
def ev(s,side,lag,hold,only=None):
    a=d[d.s==s].set_index("t").c.sort_index();i=np.arange(a.index[0],a.index[-1]+900,900);c0=a.reindex(i);c=c0.ffill(limit=8).values;n=len(c);r=np.full(n,np.nan);r[1:]=np.log(c[1:]/c[:-1]);r2=pd.Series(r*r);sd=np.sqrt(r2.rolling(672,min_periods=538).mean().shift(1)).values;z=np.nan_to_num(r/sd);J=np.flatnonzero(np.abs(z)>5);free=0;L=[]
    for j in J:
        if only and np.sign(z[j])!=only:continue
        if j<free or j+lag+hold>=n or not np.isfinite(c0.values[j]):continue
        free=j+hold;e=side*np.sign(z[j]);g=e*(c[j+lag+hold]/c[j+lag]-1);L.append((s,i[j],e,100*g))
    return pd.DataFrame(L,columns="s t d g".split()).dropna()
w=lambda E:(E.t//604800).values;y=lambda E:pd.to_datetime(E.t,unit="s").dt.year
E=ev("BTC",1,1,96);f=lambda q,c:r4(tstat(q.g-c,w(q)));print("bars",d.groupby("s").size().to_dict());print("PRIMARY JUMPS BTC net",f(E,.2),"x2",f(E,.4)["value"],"gross",f(E,0));print("up",f(E[E.d>0],0),"down",f(E[E.d<0],0));print(E.groupby(y(E)).g.agg(["mean","size"]))
b_=d[d.s=="BTC"].set_index("t").c.sort_index();dr=100*(b_.values[96:]/b_.values[:-96]-1).mean();print("ordinary 24h rise",dr,"beyond drift",r4(tstat(E.g-E.d*dr,w(E))))
for s in("ETH","LTC"):print("jumps",s,f(ev(s,1,1,96),.3))
F=pd.concat([ev(s,-1,1,96,only=-1) for s in("BTC","ETH","LTC")]);print("PRIMARY FALL15 net",f(F,.3),"x2",f(F,.6)["value"]);
for s in("BTC","ETH","LTC"):print(s,f(F[F.s==s],.3))
F["dr"]=0.
for s in("BTC","ETH","LTC"):q=d[d.s==s].set_index("t").c.sort_index().values;F.loc[F.s==s,"dr"]=100*(q[96:]/q[:-96]-1).mean()
print("beyond ordinary rise",r4(tstat(F.g-F.dr,w(F))));E.to_parquet("out/t3j.parquet");F.to_parquet("out/t3f.parquet")
