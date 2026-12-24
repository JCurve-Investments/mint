"""Can the Deribit trade be done? Execution one, four hours after the close; the bounce of Deribit's hourly prices against Binance as a spread measure in 2022 to 2025."""
import sys;sys.path.insert(0,"/home/user/mint/research/final109/devil/a/code");from xf import *
sys.path.insert(1,"/home/user/mint/research/resolve153/teams/micro/code");import mc;T=mc.TB.reindex(IX).ffill();F,P,V=deribit()
h=pd.read_parquet(R+"f109_news/h1.parquet");h=h[h.s.str.endswith("USDT")];h["t"]=pd.to_datetime(h.t,unit="s");H=h.drop_duplicates(["s","t"]).pivot(index="t",columns="s",values="c");H.columns=[c[:-4] for c in H];p=pd.read_parquet(R+"f109_deriv/deribit_px.parquet").drop_duplicates(["s","t"]);p["t"]=pd.to_datetime(p.t,unit="s");Q=p.pivot(index="t",columns="s",values="c");W=p.pivot(index="t",columns="s",values="v")
C=[c for c in Q if c in H];print(C);S,E="2022-04-10","2025-02-26"
def at(X,k):x=X.reindex(IX+pd.Timedelta(hours=23+k),method="ffill",tolerance=pd.Timedelta(hours=6));x.index=IX;return x
for k in(0,1,4,12):
    X,I,L=pairs(F,at(Q,k),V,T,C,GP=at(H,k));X2,_,_=pairs(F,at(Q,k),V,T,C,.0024,GP=at(H,k));print(f"filled {k} h after the close",mint(book(X,I)[S:E]),"doubled",mint(book(X2,I)[S:E])["gain"],"price gap a trade %",round(100*L.gap.mean(),3))
B=np.log(Q[C])-np.log(H[C].reindex(Q.index));B=B.where(W[C]>0);d=B.diff().clip(-.02,.02);r={}
for y,g in d.groupby(d.index.year):cv=(g*g.shift(1)).mean()-g.mean()**2;r[y]=(1e4*np.sqrt(np.maximum(-cv,0))).round(1)
print("bounce of the gap, half spread in hundredths of a percent (upper bound, holds noise too)");print(pd.DataFrame(r).to_string())
med=V.rolling(30,min_periods=20).median().shift(1);X,I,L=pairs(F,P,V,T,list(F));late=(L.t>="2024-07-01");print("last 12 months a trade before costs",tq(L.y[late],L.t[late]))
