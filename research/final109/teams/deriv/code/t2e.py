s=open("t2c.py").read();s=s.split("B={}")[0];exec(s);M0=M.best
def one2(u,d,g,m,lim,cs,hi,lo,late,look):
    z=pd.concat([u,d,g,m],axis=1,keys=["u","d","g","m"]).loc["2022-03":];z=z[z.u.notna()&z.d.notna()];spr=z.u-z.d;q=spr.rolling(look).mean().values*365;S_=np.zeros(len(q));s=0.;mm=z.m.values
    for i,x in enumerate(q):
        if np.isnan(x):continue
        if s==0 and abs(x)>hi and mm[i]>=lim:s=float(np.sign(x))
        elif s!=0 and(abs(x)<lo or np.sign(x)!=s):s=0.
        S_[i]=s
    p=pd.Series(S_,z.index).shift(1+late).fillna(0);return p*(spr-z.g.fillna(0))-(p!=0)*T.reindex(p.index)*.4-cs*p.diff().abs().fillna(0),(p!=0).astype(float)
def bk(lim=5e5,cs=.0012,hi=.1,lo=.02,late=0,look=7,skip=(),only=None):
    X={c:one2(U[c+"USDT"],DD[c],(bp[c].pct_change(fill_method=None)-px[c].pct_change(fill_method=None)).clip(-.2,.2),med[c],lim,cs,hi,lo,late,look) for c in DD if c not in skip and(only is None or c in only)};x=pd.DataFrame({c:v[0] for c,v in X.items()});i=pd.DataFrame({c:v[1] for c,v in X.items()}).sum(axis=1);return (x.sum(axis=1)*np.minimum(.2,1/i.clip(lower=1)))["2022-04-10":],i
def show(n,**k):
    x,i=bk(**k);m=M0.reindex(x.index);g=b.gain(m,m+.2*x);k2=dict(k);k2["cs"]=2*k.get("cs",.0012);x2,_=bk(**k2);g2=b.gain(m,m+.2*x2);print(f"{n:34s} {boot(x)['value']:6.2f} ({boot(x)['se']:.2f}) % a year | MINT {g['gain']:+.2f} ({g['se']:.2f}) p {g['p']:.4f} | doubled {g2['gain']:+.2f} ({g2['se']:.2f}) | open {i.mean():.1f}");return m+.2*x
a=show("main, .06% a side a leg");a.to_frame("r").to_parquet(f"{F109}/FG-XFUND.parquet")
show("one day late",late=1);show("two days late",late=2)
for l in(2.5e5,1e6,2e6):show(f"at least ${l:,.0f}",lim=l)
show("in at 5%",hi=.05);show("in at 20%",hi=.2);show("out at 5%",lo=.05);show("look 3 days",look=3);show("look 14 days",look=14);show("without BTC and ETH",skip=("BTC","ETH"));show("only BTC and ETH",only=("BTC","ETH"));show("without SOL",skip=("SOL",))
show("without DOGE,SOL,AVAX (best three)",skip=("SOL","DOGE","AVAX"));show("registered cost .15% a leg",cs=.003)
x,_=bk();print({int(q):round(100*v.sum(),2) for q,v in x.groupby(x.index.year)},"worst fall %",100*b.drawdown(x),res.sr(x));h=x.index<"2023-12";print("halves",round(boot(x[h])["value"],2),round(boot(x[~h])["value"],2),"last 12 months",r4(boot(x["2024-07":])))
