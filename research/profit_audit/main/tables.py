from runs import *
R=pickle.load(open("runs.pkl","rb")); TX=pickle.load(open("tax.pkl","rb")); rows=[]; dec=[]
for s in STRAT:
    r=R[("aud",),s]; car=s.startswith("Version") or s==BEST
    for a in ("btc","gold","all"):
        v=r["items"][a] if a!="all" else {k:r["items"]["btc"][k]+r["items"]["gold"][k] for k in r["items"]["btc"]}
        net=sum(v[k] for k in ("gross","buyfee","sellfee","slip","fund","interest","other")); o=dict(strategy=s,part=dict(btc="Bitcoin",gold="Gold",all="Combined")[a],gross_trading_profit=v["gross"],buying_fees=v["buyfee"],selling_fees=v["sellfee"],spread_slippage=v["slip"],net_funding=v["fund"],interest=v["interest"],other=v["other"],net_profit_before_tax=net,realised=r["realised"][a] if a!="all" else sum(r["realised"].values()),unrealised=r["unrealised"][a] if a!="all" else sum(r["unrealised"].values()),open_position_value=r["positions"][a] if a!="all" else sum(r["positions"].values()),rule_trades=v["rule"],reset_trades=v["reb"],turnover=r["turnover"][a] if a!="all" else sum(r["turnover"].values()))
        if a=="all": o|=dict(cash=r["cash"],ending_value=r["end"],growth=r["stats"]["cagr"],maxdd=r["stats"]["maxdd"],sharpe=r["stats"]["sharpe"])
        else:
            S=[dict(z,share=z["share"]*2) for z in STRAT[s] if z["a"]==a]; q=ledger(S,c=AUD|dict(setup=0.,tb=0. if a=="btc" else 1.,btc_cash=1. if a=="btc" else 0.,tbless=0.),half=1.,orders=False,carry=False); o|=dict(ending_value=q["end"],growth=q["stats"]["cagr"],maxdd=q["stats"]["maxdd"],sharpe=q["stats"]["sharpe"])
        rows.append(o)
T=pd.DataFrame(rows); T.to_csv("accounts.csv",index=False); pd.set_option("display.width",250); print(T.set_index(["strategy","part"]).T.round(2).to_string())
R[("aud",),BEST]["orders"].to_csv("best_mint_orders.csv",index=False); R[("aud",),BEST]["daily"].round(2).to_csv("best_mint_daily.csv")
X=pd.read_parquet(f"{A}/engine_series.parquet"); f=lambda x:{k:round(float(v),2) for k,v in STATS(x.values).items()}
print("since Jul 2015",f(X.best["2015-07-20":]),"since Jan 2015",f(X.best["2015-01-01":]),"2021-May25",f(X.best["2021-01-01":"2025-05-31"]),"today's rules 2016",f((.5*X.btc+.5*X.gold)["2016-01-01":]))
b=ledger(STRAT[BEST],c=AUD|dict(real=1.),carry=True,orders=False)["daily"].pct_change().dropna()
for s in STRAT: d=ledger(STRAT[s],c=AUD|dict(real=1.),carry=s==BEST or s.startswith("Version"),orders=False)["daily"].pct_change().dropna(); q=(d*b.std()/d.std()-b).values; C=np.r_[0,np.cumsum(q)]; n=len(q); i=np.random.default_rng(1).integers(0,n-90,(5000,n//91)); print("real funding",s,f(d),"vs best at same risk %.1f err %.1f"%(36500*q.mean(),36500*float(((C[i+91]-C[i]).sum(1)/(n//91*91)).std())))
# attribution of the published 25.68
for n,k in (("published charges, monthly",dict(c={})),("daily resets",dict(c={},rebalance="D")),("daily + all omitted",dict(c=AUD,rebalance="D")),("monthly + all omitted",dict(c=AUD)),("monthly, omitted, 1h late",dict(c=AUD,delay=1)),("daily, omitted, 1h late",dict(c=AUD,delay=1,rebalance="D")),("no costs of any kind, daily",dict(mult=0.,c=dict(f_long=0,f_short=0,upkeep=0,tb=0),rebalance="D"))): r=ledger(STRAT[BEST],carry=True,orders=False,**k); print(n,round(r["stats"]["cagr"],2),round(r["stats"]["sharpe"],2),round(r["stats"]["maxdd"],1),round(r["end"]))
for cn in ("published charges","India costs"):
    for s in (BEST,"Original MINT"):
        for k in ("S1","S1net","S2"): o=TX[cn,s,k]; print(cn,s,k,[round(x,1) for x in o[:4]],"TDS/yr %",round(100*np.mean([y["tds1pct"] for y in o[4]][:-1])/22000,1), "best-year net",max(y["btc_net"] for y in o[4]))
