"""Eight remedies, each on Best MINT and on account 2. Cost on 2015 to June 2025 where the rule existed, loss avoided per scenario, expected loss a year at the chances of PLAN 4."""
from stress import *
def exp_loss(o,mult=1.,share=1.,freq=1.): return 100*sum(RATE[i]*(mult*freq/1 if i in("A1","A2","A3","A4") else 1.)*o[i].mean() for i in RATE)
def room(s,r0,bl,free=0.):
    eq=pk=1.; f=1.; out=np.zeros(len(r0)); fs=np.zeros(len(r0))
    for i,(a,y) in enumerate(zip(r0.values,bl.values)):
        fn=min(1.,max(0.,(.15-(1-eq/pk))/(.15-free))); out[i]=y+fn*(a-y)-abs(fn-f)*FEE*.5; f=fn; fs[i]=fn; eq*=1+out[i]; pk=max(pk,eq)
    fs=pd.Series(fs,r0.index).reindex(DAYS); t=s.mul(fs,axis=0); t["bills"]+=1-fs; return t,pd.Series(out,r0.index)-r0
def variants(M,RM):
    """name -> (base, state, scenario options, cost note, daily change of return on LONG)"""
    b=M["b"]; bill=b.tbill.reindex(LONG); S=M["S"]; B1,B2="1 Best MINT","2 60% + crypto reserve"; c=e.BASE; V_=[]
    def engine_cost(which,**o): f=lambda **k:e.mint(M["D"],"coinbase","real",True,ma200=which=="L",**k).reindex(LONG); return f(**o)-f()
    legs={k:engine_cost(k,reset_cost="legs") for k in "AL"}
    def nopair(which):
        x=M[which][3]; F=e.btc_daily(x,M["D"]["funding"],{**c,"pair":0.}); T=e.btc_daily(x,M["D"]["funding"],c); w=x.w.groupby(x.index.normalize()).mean(); f0=x.assign(w=0.,cost=0.); fund=-e.btc_daily(f0,M["D"]["funding"],{**c,"pair":-1.})     # -(0+1)F-fee: gives F+fee
        fund=fund-.01/365; spot=T+(w-.75)*fund+.01/365+(1-w)*b.tbill.reindex(T.index); return (.5*(spot-T)).reindex(LONG)
    np_={k:nopair(k) for k in "AL"}
    for base,m,which in ((B1,1.,"A"),(B2,.6,"L")):
        s=S[base]; two=base==B2; zero=pd.Series(0.,LONG); add=lambda n,t,d=zero,o={},**k:V_.append(dict(name=n,base=base,s=t,d=d,opt=o,**k))
        add("0 as tested",s)
        add("1 two exchanges",s,zero-.0005/365*(100/100),share=.5,freq=2.,note="cost of double accounts .05 assumed")
        t=s.copy(); t["coin_out"]=t.coin_m+t.coin_rb+t.coin_re; t[["coin_m","coin_rb","coin_re"]]=0.; add("2 margin only at the exchange, daily sweep",t,m*legs[which],o=dict(out=(s.coin_m,s.coin_rb,s.coin_re)))
        # 3 funds only
        if two: t=S["5 funds only"]; d=(M["r"]["5 funds only"]-M["r"][B2])
        else:
            d0=pd.read_csv(DAILY,index_col=0,parse_dates=True); x=fund_book(M["D"],False).reindex(DAYS); g=M["wg"].reindex(DAYS); h=M["hold4"]; t=pd.DataFrame(0.,DAYS,COLS); q=.5*(1-x); t.fund_b=.5*x+q*.5*h; t.fund_short=q*.5*h; t.gold=.5*g; t.bills=.5*(1-g)+q*(1-h); d=d0.mint_regulated.reindex(DAYS)-M["r"][B1]
        add("3 funds only",t,d)
        t=pd.DataFrame(0.,DAYS,COLS); x=M["w"][which].reindex(DAYS); g=M["wg"].reindex(DAYS); t.coin_m=m*.5*x; t.gold=m*.5*g; t.bills=1-t.coin_m-t.gold; d=m*np_[which]
        if two: rr=(M["r"][B2]-.6*b.rule200.reindex(DAYS)); d=d.reindex(DAYS)+.4*M["bill"]-rr
        add("4 no hedged pair, idle money in T-bills",t,d)
        for x in (.10,.15,.20,.25): add(f"5 resting stop at {100*x:.0f}%",s,m*stops(M,which,x)[0].reindex(LONG).fillna(0),dict(stop=x))
        add("6 halve when data are 24 hours old",s,zero,dict(halve=True),stale=m)
        t=s.copy(); ex=sum(s[c_] for c_ in ("cash_m","cash_rb","cash_re")); take=np.minimum(ex,s.bills); 
        for c_ in ("cash_m","cash_rb","cash_re"): t[c_]=s[c_]*(1+take/ex)
        t.bills=s.bills-take; add("7 double margin",t,-(take.mean()*bill))
        # 8 room before a 15% loss limit, on the account's own path
        r0=(b.best_mint.reindex(LONG) if not two else M["r"][B2]); bl=b.tbill.reindex(r0.index); t,d=room(s,r0,bl); add("8 size by room before a 15% limit",t,d)
        # repairs, one each for failed remedies
        add("7R coins back the contracts, no extra money",s,zero,dict(pooled=True))
        # 4R: coin only as a fund at a broker, traded at 16:00 New York on share-market days, idle money in T-bills: returns from the stored fund series less its reserve income
        d0=pd.read_csv(DAILY,index_col=0,parse_dates=True); xf=(M["w5"] if two else fund_book(M["D"],False)).reindex(DAYS); rx=(d0.reserve_funds_50k-d0.tbill).reindex(DAYS); full=d0["mint_regulated_200" if two else "mint_regulated"].reindex(DAYS)-.5*(1-xf)*rx
        t=pd.DataFrame(0.,DAYS,COLS); t.fund_b=m*.5*xf; t.gold=m*.5*g; t.bills=1-t.fund_b-t.gold; d=(full if not two else .6*full+.4*M["bill"])-M["r"][base]
        add("4R no pair, coin in a fund at a broker",t,d)
        # 2R: coins outside, but moved only after a 10% price drift
        P=(1+M[which][3].step).groupby(M[which][3].index.normalize()).prod().reindex(LONG).values; vol=M[which][3].vol.groupby(M[which][3].index.normalize()).last().reindex(LONG).values; dr=np.zeros(len(LONG)); co=np.zeros(len(LONG)); z_=0.
        for i in range(len(LONG)):
            dr[i]=z_; z_=(1+z_)*P[i]-1
            if abs(z_)>.10: co[i]=2*m*.375*abs(z_)*(.0008+.02*vol[i]); z_=0.
        dr=pd.Series(dr,LONG).reindex(DAYS); t=s.copy(); xm=M["w"][which].reindex(DAYS); cn=m*.375*(1+dr); t["coin_out"]=cn+t.coin_rb+t.coin_re; t.cash_m=m*.125-m*.375*dr; t.perp_m=m*.5*xm-cn; o3=(cn,s.coin_rb,s.coin_re); t[["coin_m","coin_rb","coin_re"]]=0.
        add("2R sweep only after a 10% move",t,pd.Series(-co,LONG),dict(out=o3))
        add("5R 10% stop placed by a watcher only after 24 hours of silence",s,zero,dict(stop=.10),stale5=m*(growth(b.best_mint.reindex(LONG) if which=="A" else b.rule200.reindex(LONG))-growth((b.best_mint if which=="A" else b.rule200).reindex(LONG)+stops(M,which,.10)[0].reindex(LONG).fillna(0)))*4/365)
        t,d=room(s,r0,bl,.075); add("8R room rule only below half the limit",t,d)
        f=M["D"]["funding"]; q7=(f.groupby(f.index.floor("D")).sum().rolling(7).sum()*365/7).shift(1).reindex(LONG); on=(q7>b.tbill.reindex(LONG)*365).where(q7.notna(),False).astype(float)   # pair only while the last week's funding beats T-bills
        nd=m*np_[which]*(1-on)-m*.5*FEE*on.diff().abs().fillna(0)*.75
        oo=on.reindex(DAYS).values[:,None]; z=pd.DataFrame(0.,DAYS,COLS); xw=M["w"][which].reindex(DAYS); z.coin_m=m*.5*xw; z.gold=m*.5*g; z.bills=1-z.coin_m-z.gold; mint_only=pd.DataFrame(0.,DAYS,COLS)
        for c_ in ("cash_m","coin_m","perp_m"): mint_only[c_]=s[c_]
        mint_only.gold=m*.5*g; mint_only.bills=1-mint_only[["cash_m","coin_m","gold"]].sum(axis=1); t=mint_only*oo+z*(1-oo)
        if two:
            for c_ in ("cash_rb","coin_rb","perp_rb","cash_re","coin_re","perp_re"): t[c_]=s[c_]
            t.bills-=s[["cash_rb","coin_rb","cash_re","coin_re"]].sum(axis=1)
        add("4S second try: pair only while funding beats T-bills",t,nd)
    return V_
def account_series(M,v):
    base=M["b"].best_mint.reindex(LONG) if v["base"][0]=="1" else M["r"][v["base"]]; i=v["d"].dropna().index.intersection(base.index); return base.reindex(i),(base+v["d"]).reindex(i)
def evaluate(M,RM,v):
    o=dict(v["opt"]); out=o.pop("out",None); s=v["s"]; L=scen(s,RM,v.get("share",1.),**o)
    if out is not None:      # coins kept outside still pair with the contracts: put them back for price moves, late transfer means no pooling
        sw=s.copy(); sw["coin_m"],sw["coin_rb"],sw["coin_re"]=out; sw["coin_out"]=0.; full=scen(sw,RM,**o)
        for i in full:
            if i[0] not in "AN": L[i]=full[i]
        ex,oth=shock(sw,.7*.8-1,gg=-.05,adl=-.2); left=np.maximum(eqx(sw)+ex-sum(c.values*(.56) for c in out),0); L["N1"]=-(ex+oth)+.83*left
    if v.get("share",1.)<1: 
        s=v["s"]; ex,oth=shock(s,.7*.8-1,gg=-.05,adl=-.2); L["N1"]=-(ex+oth)+.5*.83*np.maximum(eqx(s)+ex,0)
    return L
if __name__=="__main__":
    M=build(); RM=real_moves(M); rows=[]; base={}; G={}
    for v in variants(M,RM):
        L=evaluate(M,RM,v); a,n=account_series(M,v); a5,n5=a["2020":],n["2020":]; fr=v.get("freq",1.)
        cost=growth(a)-growth(n); note=v.get("note","")
        if "stale" in v:       # four false alarms a year of one day: half of the average day's open return is given up and two half trades paid
            x=M["w"]["A" if v["base"][0]=="1" else "L"].mean(); cost=100*v["stale"]*(4*.5*x*.0008*2+4*.5*(a.mean())); note="4 false alarms a year, assumed"
        if "stale5" in v: cost=v["stale5"]; note="4 false alarms of a day a year, assumed"
        E=exp_loss(L,freq=fr); worst={i:100*x.max() for i,x in L.items() if i!="N1"}; w=max(worst,key=worst.get)
        if v["name"][0]=="0": base[v["base"]]=(L,E)
        L0,E0=base[v["base"]]; G[(v["base"],v["name"])]=(100*L["A1"].max(),worst[w])
        r=dict(base=v["base"],remedy=v["name"],cost_points_year=cost,cost_since_2020=growth(a5)-growth(n5) if not ("stale" in v or "stale5" in v) else cost,cost_since_2022=growth(a["2022":])-growth(n["2022":]) if not ("stale" in v or "stale5" in v) else cost,first_year=a.index[0].year,fall_before=fall(a),fall_after=fall(n),fall_after_2020=fall(n5),expected_loss_year=E,expected_loss_avoided=E0-E,net_points_year=E0-E-cost,worst_single_event=worst[w],worst_event=w,chain=100*L["N1"].max(),note=note)
        r.update({"avoid_"+i:100*(L0[i].max()-L[i].max()) for i in L}); rows.append(r)
    Q=pd.DataFrame(rows)
    for q in ("cost_since_2020","cost_since_2022"):          # undominated = no other row is at least as good on cost, expected loss and worst single event and better on one
        A=Q[["base",q,"expected_loss_year","worst_single_event"]].round(2).values; Q["undominated_"+q[-4:]]=[not any(y[0]==x[0] and all(y[1:]<=x[1:]) and any(y[1:]<x[1:]) for y in A) for x in A]
    Q["passes_plan_rule"]=(Q.net_points_year>0)&(Q.worst_single_event<=Q.base.map({k:max(100*x.max() for i,x in v[0].items() if i!="N1") for k,v in base.items()})+1e-6)
    Q=Q.round(2); Q.to_csv(OUT+"remedies.csv",index=False); print(Q[[c for c in Q if not c.startswith("avoid_") and c not in("note",)]].to_string()); print(Q[["remedy"]+["avoid_"+i for i in ("A1","F2","G3","I2","I3","J1","K1","L1","L2","M1","C2","B2","D2")]].to_string())
    # stop hits and small accounts
    for x in (.1,.15,.2,.25): print("stop",x,"hits",stops(M,"A",x)[1],end="; ")
    b=M["A"][3]["2015-10-01":]; k=sum(int((np.diff(b[f"w{i}"].values[i::4])!=0).sum()) for i in range(4)); gt=int((M["A"][2].trade[LONG[0]:]!=0).sum()); y=len(LONG)/365; print("\norders a year: bitcoin",k/y,"gold",gt/y)
    print("exit rehearsal, whole hedged pair closed and reopened once, % of account:",100*2*(.75*.5)*FEE)
