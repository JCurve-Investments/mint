"""Deribit alternatives done honestly: price gap of the contract counted, only contracts that really trade."""
exec(open("t2.py").read().split("# rules (r153")[0].replace("print(","(lambda *a,**k:None)("))
c=pd.read_parquet(f"{NEW}/deribit_px.parquet");c["d"]=pd.to_datetime(c.t,unit="s").dt.normalize();px=c.sort_values("t").groupby(["d","s"]).c.last().unstack().reindex(ix);V=c.groupby(["d","s"]).v.sum().unstack().reindex(ix).fillna(0)
A_=pd.read_parquet(f"{RAW}/income/coins.parquet").drop_duplicates(["s","date"]).pivot(index="date",columns="s",values="c").reindex(ix);sp=pd.DataFrame({s:A_[s+"USDT"] for s in px});Pp=pd.read_parquet(f"{RAW}/income/perp.parquet").drop_duplicates(["s","date"]).pivot(index="date",columns="s",values="c").reindex(ix);bp=pd.DataFrame({s:Pp[s+"USDT"] for s in px})
prem=px/sp-1;print("premium day to day swing %",(100*prem.diff().std()).round(2).to_dict())
bas=(sp.pct_change(fill_method=None)-px.pct_change(fill_method=None)).clip(-.2,.2);med=V.rolling(30,min_periods=20).median().shift(1)
def tm(lim,bs,cost=.003):
    ok=DD.notna()&(med[DD.columns]>=lim)&sp[DD.columns].notna();W=K.rules(DD,bas[DD.columns]*0,ok,cost)["original"];n=ok.sum(axis=1);r={}
    for cm in(1.,2.):r[cm]=(K.book(W,DD,(bas[DD.columns] if bs else DD*0).where(ok),ok,cost,cm)-T)["2022-04":].dropna()
    return r,n["2022-05":].mean()
for lim in(0,1e5,5e5,2e6):
    for bs in(0,1):
        if lim==0 or bs:r,n=tm(lim,bs);print(f"Deribit above ${lim:,.0f} a day, price gap {'in' if bs else 'left out'}: contracts {n:.1f}",r4(boot(r[1.])),"x2",round(boot(r[2.])["value"],2),{int(a):round(100*b_.sum(),1) for a,b_ in r[1.].groupby(r[1.].index.year)})
# corrected pool: Deribit with price gap and at least $500k a day
r,_=tm(5e5,1);X={}
for k in("busd","usdc"):
    v=PL[k].loc[:,PL[k].notna().sum()>200];ok=v.notna();W=K.rules(v,v*0,ok,.003);X[k]={cm:K.book(W["original"],v,v*0,ok,.003,cm)-T for cm in(1.,2.)}
X["deribit"]=r
for cm in(1.,2.):
    y=pd.concat([X[k][cm] for k in X],axis=1).mean(axis=1).dropna();print("CORRECTED TM-CARRY pool x",cm,r4(boot(y)),"since 2022",r4(boot(y["2022":])),"since 2023",r4(boot(y["2023":])))
    if cm==1:y1=y
    else:y2=y
o=J(y1,y1,y2,"TM-CARRY");print("beside MINT",{q:o[q] for q in("eq_pp","se","hi","x2cost_pp","window","capital_share","own")})
# pairs Deribit against Binance with price gap and volume
L=[]
for c_ in DD:
    z=pd.concat([U[c_+"USDT"],DD[c_],(bp[c_].pct_change(fill_method=None)-px[c_].pct_change(fill_method=None)).clip(-.2,.2),med[c_]],axis=1,keys=["u","d","g","m"]).loc["2022-04":];z=z[z.u.notna()&z.d.notna()];spr=z.u-z.d;q=spr.rolling(7).mean().values*365;S_=np.zeros(len(q));s=0.
    for i,x in enumerate(q):
        if np.isnan(x):continue
        if s==0 and abs(x)>.1:s=float(np.sign(x))
        elif s!=0 and(abs(x)<.02 or np.sign(x)!=s):s=0.
        S_[i]=s
    p=pd.Series(S_,z.index).shift(1).fillna(0);y=p*(spr-z.g.fillna(0))-(p!=0)*T.reindex(p.index);e=(p!=p.shift()).cumsum();g=pd.concat([y.rename("y"),(p*spr).rename("f"),e.rename("e"),z.m,p.rename("p"),pd.Series(p.index,p.index,name="t")],axis=1).groupby("e").agg(y=("y","sum"),f=("f","sum"),n=("y","size"),m=("m","first"),p=("p","first"),t=("t","first"));g=g[g.p!=0];L.append(g.assign(c=c_))
# sign: spr>0 means Binance pays more: short Binance, long Deribit -> price result = p*(-(binance)+deribit)= -p*g
L=pd.concat(L);f=lambda m,k="y":r4(tstat(100*L[k][m],L.t[m].dt.to_period("Q")))
for lim in(0,1e5,5e5,2e6):m=L.m>=lim;print(f"XFUND Deribit above ${lim:,.0f}: funding only",f(m,"f"),"\n    with price gap",f(m))
L.to_parquet("out/t2b.parquet")
