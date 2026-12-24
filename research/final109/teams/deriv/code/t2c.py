"""FG-XFUND as money: all new pairs that can be traded (Deribit at least $500k a day with price gap; BUSD, USDC contracts), as one book beside MINT."""
src=open("t2b.py").read().split("print(\"premium day")[0];exec(src);med=V.rolling(30,min_periods=20).median().shift(1)
bas=0
def one(u,d,g,m,ok0,cs):
    z=pd.concat([u,d,g,m],axis=1,keys=["u","d","g","m"]).loc["2021-01":];z=z[z.u.notna()&z.d.notna()]
    if len(z)<100:return None
    spr=z.u-z.d;q=spr.rolling(7).mean().values*365;S_=np.zeros(len(q));s=0.;mm=z.m.values
    for i,x in enumerate(q):
        if np.isnan(x):continue
        if s==0 and abs(x)>.1 and mm[i]>=ok0:s=float(np.sign(x))
        elif s!=0 and(abs(x)<.02 or np.sign(x)!=s):s=0.
        S_[i]=s
    p=pd.Series(S_,z.index).shift(1).fillna(0);t=p.diff().abs().fillna(0);return {k:p*(spr-z.g.fillna(0))-(p!=0)*T.reindex(p.index)*.4-k*cs*t for k in(0,1,2)}|{"in":(p!=0).astype(float)}
B={}
for c_ in DD:B["deribit "+c_]=one(U[c_+"USDT"],DD[c_],(bp[c_].pct_change(fill_method=None)-px[c_].pct_change(fill_method=None)).clip(-.2,.2),med[c_],5e5,.001)
for k in("busd","usdc"):
    for c_ in PL[k]:
        u=usdt(c_)
        if u is not None:B[k+" "+c_]=one(u,PL[k][c_],u*0,u*0+1,0,.001)
B={k:v for k,v in B.items() if v}
f=lambda k:pd.DataFrame({n:v[k] for n,v in B.items()})
nin=f("in").sum(axis=1);cap=np.minimum(.1,1/nin.clip(lower=1));pf=lambda k:(f(k).sum(axis=1)*cap)["2021-03":];print("pairs",len(B),"open a day",nin.mean(),"used",float((nin*cap).mean()))
for k in(0,1,2):print("a tenth of the money a pair, cost x",k,"(.05% a side a leg)",r4(boot(pf(k))),"since 2022",r4(boot(pf(k)["2022":])))
print({int(a):round(100*b_.sum(),2) for a,b_ in pf(1).groupby(pf(1).index.year)})
M0=M.best;w=.2
for w in(.2,.5):
    for k in(1,2):
        x=pf(k);m=M0.reindex(x.index);z=b.gain(m,m+w*x);print("MINT plus",w,"of the account (each leg), x",k,r4(z))
pd.DataFrame(dict(r=(M0.reindex(pf(1).index)+.5*pf(1)))).to_parquet(f"{F109}/FG-XFUND.parquet")
print("---- by place, .05% a side a leg, bills on 40%")
def bk(ks,k,cs=None):x=pd.DataFrame({n:B[n][k] for n in ks});i=pd.DataFrame({n:B[n]["in"] for n in ks}).sum(axis=1);return (x.sum(axis=1)*np.minimum(.2,1/i.clip(lower=1)))
for p in("deribit","busd","usdc"):
    ks=[n for n in B if n.startswith(p)]
    for k in(1,2):
        x=bk(ks,k).dropna();x=x[x.index>=x[x!=0].index[0]];m=M0.reindex(x.index);print(p,"x",k,r4(boot(x)),"since 2023",round(boot(x["2023":])["value"],2),"MINT +.2",r4({q:v for q,v in b.gain(m,m+.2*x).items() if q in("gain","se","p")}),{int(a):round(100*b_.sum(),1) for a,b_ in x.groupby(x.index.year)})
ks=[n for n in B if n.startswith("deribit")]
for n in ks:x=B[n][1];print(n,"total %",round(100*float(x.sum()),1),"days in",int(B[n]["in"].sum()))
