"""The missing evidence for FG-XFUND: Kraken against Binance, funding rebuilt from Kraken's own mark and index candles. Rule frozen (PLAN.md)."""
import sys;sys.path.insert(0,"/home/user/mint/research/final109/devil/a/code");from xf import *
sys.path.insert(1,"/home/user/mint/research/resolve153/teams/micro/code");import mc;T=mc.TB.reindex(IX).ffill()
k=pd.read_parquet(R+"f109_devil_a/kraken.parquet");k["s"]=k.s.replace("XBT","BTC");k=k.drop_duplicates(["k","s","t"]);assert k.t.max()<pd.Timestamp("2025-07-01").timestamp()
m=k[k.k=="mark"].set_index(["s","t"]);x=k[k.k=="spot"].set_index(["s","t"]);j=m[["o","c"]].join(x[["o","c"]],rsuffix="i",how="inner").reset_index();j["pr"]=((j.o+j.c)/(j.oi+j.ci)-1);j["h"]=j.t//3600
f=j.groupby(["s","h"]).pr.agg(["mean","size"]).reset_index();f=f[f["size"]>=6];f["f"]=(f["mean"]/8).clip(-.005,.005);f["t"]=(f.h+2)*3600   # the hour's premium is paid over the next hour, stamped at its end
F=dayfund(f[["s","t","f"]],20);q=k[k.k=="trade"].sort_values("t");d=pd.to_datetime(q.t,unit="s").dt.floor("D");P=q.groupby([d,q.s]).c.last().unstack().reindex(IX);V=(q.v*q.c).groupby([d,q.s]).sum().unstack().reindex(IX).fillna(0)
C=list(F);print("mean funding a year % Kraken / Binance",(36500*pd.concat([F.mean(),BF[C].mean()],axis=1)).round(1).T.to_string());print("daily link with Binance's and Deribit's rate",{c:(round(F[c].corr(BF[c]),2),) for c in C});DF,DP,DV=deribit();print("with Deribit",{c:round(F[c].corr(DF[c]),2) for c in C if c in DF})
print("median volume a day $m",(V[V>0].median()/1e6).round(2).to_dict());S="2022-05-15"
def show(n,coins=C,cost=.0012,G=None,GP=None,F_=F,P_=P,V_=V,**kw):
    X,I,L=pairs(F_,P_,V_,T,coins,cost,G=G,GP=GP,**kw);X2,_,_=pairs(F_,P_,V_,T,coins,2*cost,G=G,GP=GP,**kw);g=tq(L.y,L.t);net=tq(L.y-2*cost,L.t);print(f"{n:34s} trades {g['n']} coins {L.c.nunique()} before costs {g['mean']:.3f} ({g['se']:.3f}) hi {g['hi']:.3f} | net p {net['p']:.4f} | funding {100*L.fund.mean():.3f} gap {100*L.gap.mean():.3f} | beside MINT",mint(book(X,I)[S:]),"doubled",mint(book(X2,I)[S:])["gain"],flush=True);return X,I,L
X,I,L=show("PRIMARY Kraken - Binance");y=book(X,I)[S:];print("by year %",(100*y).groupby(y.index.year).sum().round(2).to_dict(),"open",round(I.sum(axis=1)[S:].mean(),2));print(L.groupby("c").agg(n=("y","size"),y=("y","sum"),f=("fund","sum"),g=("gap","sum")).mul([1,100,100,100]).round(2).T.to_string())
show("one day late",late=1);show("two days late",late=2);show("no SOL DOGE AVAX",[c for c in C if c not in("SOL","DOGE","AVAX")]);show("no BTC ETH",[c for c in C if c not in("BTC","ETH")]);show("only SOL DOGE AVAX",["SOL","DOGE","AVAX"]);show("volume > $2m",lim=2e6);show("bills on both legs in full",bill=2.);show("from 2024-07",coins=C)if False else None
best=L.groupby("c").y.sum().nlargest(3).index.tolist();show(f"no own best three {best}",[c for c in C if c not in best])
for c_ in(.5,.75):show(f"funding scaled x{c_} (stand-in error)",F_=F*c_)
show("Kraken - Deribit",coins=[c for c in C if c in DF],G=DF,GP=DP)
print("=== AFTER LOOKING: divisor 24 and cap .25%, as Kraken documents for its inverse contracts")
G=f.copy();G["f"]=(G["mean"]/24).clip(-.0025,.0025);F3=dayfund(G[["s","t","f"]],20);print("mean % a year",(36500*F3.mean()).round(1).to_dict())
X,I,L=show("divisor 24",F_=F3);y=book(X,I)[S:];print("by year %",(100*y).groupby(y.index.year).sum().round(2).to_dict());print(L.groupby("c").agg(n=("y","size"),y=("y","sum")).mul([1,100]).round(1).T.to_string())
l=L.t>="2024-07-01";print("last 12 months a trade before costs",tq(L.y[l],L.t[l]))
show("24, one day late",F_=F3,late=1);show("24, no SOL DOGE AVAX",[c for c in C if c not in("SOL","DOGE","AVAX")],F_=F3);show("24, bills on both legs",F_=F3,bill=2.);show("24, volume > $2m",F_=F3,lim=2e6);show("24, Kraken - Deribit",[c for c in C if c in DF],F_=F3,G=DF,GP=DP)
