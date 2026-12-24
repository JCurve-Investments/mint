s=open("t2b.py").read().split("print(\"premium day")[0];exec(s);med=V.rolling(30,min_periods=20).median().shift(1);bas=(sp.pct_change(fill_method=None)-px.pct_change(fill_method=None)).clip(-.2,.2)
ok=DD.notna()&(med[DD.columns]>=5e5)&sp[DD.columns].notna();X={}
for cm in(1.,2.):
    W=K.rules(DD,DD*0,ok,.003);a=[K.book(W[r],DD,bas[DD.columns].where(ok),ok,.003,cm) for r in("park","always")];X["deribit",cm]=(a[0]-a[1])["2022-05":]
    for k in("busd","usdc"):v=PL[k].loc[:,PL[k].notna().sum()>200];o_=v.notna();W=K.rules(v,v*0,o_,.003);X[k,cm]=K.book(W["park"],v,v*0,o_,.003,cm)-K.book(W["always"],v,v*0,o_,.003,cm)
for cm in(1.,2.):y=pd.concat([X[k,cm] for k in("deribit","busd","usdc")],axis=1).mean(axis=1).dropna();print("PARK corrected pool x",cm,r4(boot(y)),"deribit",r4(boot(X["deribit",cm].dropna())))
# share of Binance received by year, Bitcoin
z=pd.concat([U.BTCUSDT,B_.BTC,C_.BTC,DD.BTC],axis=1,keys=["usdt","busd","usdc","deribit"])
print((36500*z.groupby(z.index.year).mean()).round(2));d3=daily(d2,20).reindex(pd.date_range("2020-01-01",END-D));u2=daily(pd.read_parquet(f"{RAW}/income/funding.parquet"),1).BTCUSDT.reindex(d3.index);q=pd.concat([u2,d3.BTC],axis=1,keys=["u","d"]).dropna();print("Deribit coin-margined share by year",(q.groupby(q.index.year).d.mean()/q.groupby(q.index.year).u.mean()).round(2).to_dict(),"all",q.d.mean()/q.u.mean())
# best design of parking: leave only when the shortfall outlasts the trade; Bitcoin, three places, points of MINT
for nm,f in dict(binance=u2["2020-07":],usdc=C_.BTC.dropna(),busd=B_.BTC.dropna(),deribit_usdc=DD.BTC.dropna(),deribit_coin=d3.BTC.dropna()["2020-07":]).items():
    r7=f.rolling(7).mean()*365;t=TB.reindex(f.index).ffill();e=(.75*r7-.75*t*365).values;s_=np.ones(len(f));s=1.
    for i,x in enumerate(e):
        if np.isfinite(x):s=0. if s and x*30/365<-.00225 else (1. if (not s) and x*30/365>.00225 else s)
        s_[i]=s
    on=pd.Series(s_,f.index).shift(1).fillna(1.);dd=(1-on)*(.75*t-.75*f)-on.diff().abs().fillna(0)*.75*.0015;d2_=(1-on)*(.75*t-.75*f)-on.diff().abs().fillna(0)*.75*.003;print("patient parking",nm,r4(boot(.5*dd)),"x2",round(boot(.5*d2_)["value"],2),"parked",round(1-on.mean(),2))
