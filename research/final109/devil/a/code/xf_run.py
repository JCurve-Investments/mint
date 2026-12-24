import sys;sys.path.insert(0,"/home/user/mint/research/final109/devil/a/code");from xf import *
sys.path.insert(1,"/home/user/mint/research/resolve153/teams/micro/code")
import mc;T=mc.TB.reindex(IX).ffill();print("bill mean % a year",36500*T.mean())
F,P,V=deribit();C=list(F);S="2022-04-10"
def show(n,coins=C,cost=.0012,**k):
    X,I,L=pairs(F,P,V,T,coins,cost,**k);y=book(X,I)[S:];X2,_,_=pairs(F,P,V,T,coins,2*cost,**k);print(f"{n:38s}",mint(y),"| doubled",mint(book(X2,I)[S:])["gain"],"trades",len(L));return X,I,L,y
X,I,L,y=show("main");L.to_parquet("deribit_trades.parquet")
print("a trade: gross of cost",tq(L.y,L.t),"funding",100*L.fund.mean(),"price gap",100*L.gap.mean());print("by year",(100*y).groupby(y.index.year).sum().round(2).to_dict(),"open",I.sum(axis=1)[S:].mean())
print(L.groupby("c").agg(n=("y","size"),y=("y","sum"),f=("fund","sum"),g=("gap","sum")).mul([1,100,100,100]).round(2).T.to_string());print("side: Binance pays more",tq(L.y[L.p>0],L.t[L.p>0]),"Deribit pays more",tq(L.y[L.p<0],L.t[L.p<0]))
show("one day late",late=1);show("two days late",late=2);show("no SOL DOGE AVAX",[c for c in C if c not in("SOL","DOGE","AVAX")]);show("no BTC ETH",[c for c in C if c not in("BTC","ETH")]);show("bills on both legs in full",bill=2.);show(">$2m",lim=2e6);show(">$5m",lim=5e6);show("price moves not clipped",clip=9)
# whose price: Deribit's last hourly trade against 12:00 as well
p=pd.read_parquet(R+"f109_deriv/deribit_px.parquet").drop_duplicates(["s","t"]);h=pd.to_datetime(p.t,unit="s")
print("hours without a trade, coins above $500k",{c:round(float((p[(p.s==c)].v==0).mean()),3) for c in C})
z=V.rolling(30,min_periods=20).median().shift(1);inn=I>0;print("median 30-day volume while in, $m",(z[I.columns].where(inn).median()/1e6).round(2).to_dict())
# start of trade: is the gap in price already there at entry and does it close (convergence income)?
