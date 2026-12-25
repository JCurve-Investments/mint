from cm import *
def strm(E,c,cap,per=1):
    d=pd.to_datetime(E.t+86400+900,unit="s").dt.normalize();n=E.groupby(E.t//86400).g.transform("size") if cap<1 else 1
    f=lambda k:pd.Series(((E.g/100-k*c)*np.minimum(cap,1/n)).values,d).groupby(level=0).sum().reindex(pd.date_range(d.min(),"2017-11-01")).fillna(0)
    return f(0),f(1),f(2)
E=pd.read_parquet("out/t3j.parquet").reset_index(drop=True);F=pd.read_parquet("out/t3f.parquet").reset_index(drop=True)
for n,x in dict(JUMPS=strm(E,.002,1),FALLS=strm(F,.003,.34)).items():
    o=J(*x,"new_"+n);print(n,{k:o[k] for k in("eq_pp","se","hi","x2cost_pp","gross_pp","window","own")})
print("falls pooled out of sample, net % a trade",S.pool([(.30,.26),(.58,.31),(.72,.41)]),"x2",S.pool([(.0,.26),(.28,.31),(.42,.41)]))
print("JUMPS MINT pooled with", )
L=pd.read_parquet("out/t2b.parquet");X=pd.read_parquet("out/t2x.parquet");m=L.m>=5e5;yrs=(pd.Timestamp("2025-07-01")-pd.Timestamp("2022-04-01")).days/365
A=pd.concat([pd.DataFrame(dict(g=100*L.y[m],t=L.t[m],c=L.c[m],pl="deribit")),X[X.pl!="deribit"][["g","t","c","pl"]]]);q=lambda k,c:r4(tstat(A.g[k]-c,A.t[k].dt.to_period("Q")));al=A.g<9e9
for c in(0,.2,.4,.6):print("XFUND tradable new pairs, round trip",c,q(al,c),"majors deribit",q((A.pl=="deribit")&A.c.isin(["BTC","ETH"]),c)["value"])
for p in A.pl.unique():print(p,q(A.pl==p,.2),"trades a year",(A.pl==p).sum()/yrs)
