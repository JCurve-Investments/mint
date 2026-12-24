from runs import *
KEYS=("30% bracket","no other income")
def make(kind, gold="etf", state=None):
    """kind S1: every winning Bitcoin sale taxed at 31.2%, losses ignored, fees not deductible. S1net: same but netted inside the year (not what the law's wording says). S2: Bitcoin futures as business income, net of fees and funding, losses carried 4 years.
    Gold: Indian fund, 31.2% within 12 months, 13% after, losses carried. Interest 31.2%. Tax on 31 March. Position still open at the end is taxed as if sold."""
    st=dict(loss=[],gl=0.,int0=0.,fin0=0.,out=[],sales=0.)
    def f(ev,L,p,when,T):
        ev=list(ev)
        if L is not None:
            for s in L:
                for l in s["lots"]: ev.append(dict(a=s["a"],spot=s.get("spot",False),gain=l[0]*(p[s["a"]]-l[1]),proceeds=abs(l[0])*p[s["a"]],days=(when-l[2]).days,fee=l[3]*abs(l[0]/l[4])))
        b=[e for e in ev if e["a"]=="btc"]; g=[e for e in ev if e["a"]=="gold"]; it=sum(T[a]["interest"] for a in T); i=it-st["int0"]; st["int0"]=it; fn=T["btc"]["fund"]; fd=fn-st["fin0"]; st["fin0"]=fn
        if kind=="S1": tb=.312*sum(max(e["gain"],0) for e in b)+.312*max(fd,0)
        elif kind=="S1net": tb=.312*max(sum(e["gain"] for e in b),0)
        else:
            n=sum(e["gain"]-e["fee"] for e in b)+fd; st["loss"]=[(y,v) for y,v in st["loss"] if when.year-y<=4]
            if n<0: st["loss"].append((when.year,-n)); tb=0.
            else:
                nl=[]
                for y,v in st["loss"]: u=min(v,n); n-=u; nl+=[(y,v-u)] if v>u else []
                st["loss"]=nl; tb=.312*n
        s=sum(e["gain"]-e["fee"] for e in g if e["days"]<=365); l=sum(e["gain"]-e["fee"] for e in g if e["days"]>365)
        if s<0 and l>0: k=min(-s,l); s+=k; l-=k                      # a short-term loss may be used against a long-term gain, not the reverse
        if s>0 and st["gl"]>0: k=min(s,st["gl"]); s-=k; st["gl"]-=k
        if s<0: st["gl"]-=s; s=0
        tg=.312*max(s,0)+.13*max(l,0); ti=.312*max(i,0); wins=sum(max(e["gain"],0) for e in b); sales=sum(e["proceeds"] for e in b); st["out"].append(dict(year_end=str(when)[:10],btc=round(tb),gold=round(tg),interest=round(ti),btc_net=round(sum(e["gain"] for e in b)),btc_wins=round(wins),btc_sales=round(sales),tds1pct=round(.01*sales))); return tb+tg+ti
    return f,st
if __name__=="__main__":
    TX={}
    for cn,cc,name in (("published charges","AUDx",AUD),("India costs","B",SET["B"])):
        for s in STRAT:
            r0=ledger(STRAT[s],c=name,orders=False)
            for k in ("S1","S1net","S2"):
                f,st=make(k); r=ledger(STRAT[s],c=name,tax=f,orders=False); TX[cn,s,k]=(r0["stats"]["cagr"],r["stats"]["cagr"],r["end"],r["tax"],st["out"])
                print(cn,"|",s,"|",k,"pre %.1f post %.1f end %.0f tax %.0f dd %.1f"%(r0["stats"]["cagr"],r["stats"]["cagr"],r["end"],r["tax"],r["stats"]["maxdd"]))
                if s==BEST: print("   ",st["out"][-3:])
    # the hedged holding, with its two real legs: spot +.375 of the account and futures -.375, reset monthly
    leg=lambda x: dict(a="btc",h=0,share=.375*x,w=pd.Series(1.,PX.index[PX.index.hour==0]))
    for k in ("S1","S2"):
        z=[]
        for carry in (False,):
            f,st=make(k)
            def g(ev,L,p,when,T,f=f): return f(ev,L,p,when,T)
            # spot leg always taxed sale by sale; futures leg follows the scenario: done by running the spot leg alone for its taxable wins
            r=ledger([leg(1)],mult=0.,c=dict(f_long=0,f_short=0,tb=0)); o=r["orders"]; wins=sum(o.realised.clip(lower=0))+max(r["unrealised"]["btc"],0); print("spot leg alone: taxable wins if held inside a growing account of its own $%.0f, avg account %.0f"%(wins,r["daily"].mean()))
    # size the spot leg to the real account
    r=ledger(STRAT[BEST],carry=True,c=AUD); q=r["daily"]; m=q.resample("MS").first(); p=PX.reindex(m.index,method="ffill"); u=.375*m/p; u=u[u.index>="2020-01-01"]; lots=[]; Y={}
    ends=list(u.items())+[(pd.Timestamp("2025-06-27"),0.)]
    prev=0.
    for t,x in ends:
        px=PX.asof(t); d=x-prev; prev=x
        if d>0: lots.append([d,px]); continue
        d=-d; g=0.
        while d>1e-12 and lots: k=min(d,lots[0][0]); g+=k*max(px-lots[0][1],0); lots[0][0]-=k; d-=k; lots=lots if lots[0][0]>1e-12 else lots[1:]
        y=t.year+(t.month>3); Y[y]=Y.get(y,0)+g
    print("hedged holding inside best MINT: taxable spot wins by tax year",{k:round(v) for k,v in Y.items()},"tax at 31.2%%: %.0f"%(.312*sum(Y.values())),"its income: %.0f"%(r["items"]["btc"]["fund"]+r["items"]["btc"]["other"]))
    pickle.dump(TX,open("tax.pkl","wb"))
