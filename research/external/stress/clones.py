"""Ten-year histories made of real 91-day blocks, with random failures arriving, same luck for every account. Seeded."""
from remedies import *
B,Y,BL=2000,10,91; T=Y*365; GRID=[.0025,.005,.01,.02,.04]
def arch(M,RM):
    X={}
    for k,s in M["S"].items():
        if k.endswith("$50k"): continue          # identical to $10k: no contract fits
        X[k]=(M["r"][k],s,scen(s,RM),1)
    v={(q["base"][0],q["name"][:2]):q for q in variants(M,RM)}
    for (b,n),lab in {("1","1 "):"1 with two exchanges",("1","2R"):"1 with coins outside, swept after 10%",("1","4 "):"1 without the hedged pair",("2","7R"):"2 with coins backing the contracts",("2","4R"):"7 60% funds, no pair, no reserve"}.items():
        q=v[(b,n)]; L=evaluate(M,RM,{**q}); X[lab]=(account_series(M,q)[1].reindex(DAYS),q["s"],L,2 if q.get("freq") else 1)
    return X
def prepare(M,X,RM):
    rng=np.random.default_rng(20251224); st=rng.integers(0,N,(B,T//BL+1)); J=((st[:,:,None]+np.arange(BL))%N).reshape(B,-1)[:,:T]
    p=M["D"]["coinbase"].close.copy(); p.index+=pd.Timedelta(hours=1); p=p.reindex(pd.date_range("2020-01-01","2025-07-01"),method="ffill").values; big=(p[1:]/p[:-1]-1)<=-.10
    near=pd.Series(big.astype(float)).shift(1).rolling(14,min_periods=1).max().fillna(0).values; w=1+4*near; w/=w.mean()
    ev=[]
    for i in list(RATE)+["A1b","A2b","A3b","A4b"]:
        top=max(2*RATE[i[:2]],.01 if i[0]=="A" else 0)/365*w.max(); n=rng.binomial(B*T,top); at=rng.choice(B*T,n,replace=False) if n else np.zeros(0,int); u=rng.random(n)*top; c,d=np.divmod(at,T); ev.append((i,c,d,J[c,d],u/w[J[c,d]]*365))      # happens when the last number is below the yearly chance
    return J,ev,big.sum(),near.mean()
def run(M,X,RM,J,ev,mult=1.,h=.01,only=None,shift=0.,keep=False):
    O={}; bill=M["bill"].values
    for a,(r,s,L,two) in X.items():
        r=r.values; r=r-shift*(r-bill).mean(); z=np.log1p(r)[J]; perm=np.zeros(B)
        for i,c,d,j,u in ev:
            k=i[:2]
            if i.endswith("b") and two==1: continue
            rate=(h/4 if k[0]=="A" else RATE[k]*mult)
            if only and k[0] not in only: rate=0.
            hit=u<rate
            if not hit.any(): continue
            l=L[k][j[hit]]
            if k in ("I1","I2","I3","B1"):         # extra loss against what the account did anyway in those days
                n={"I1":1,"I2":3,"I3":7,"B1":14}[k]; lr=np.append(0,np.cumsum(np.log1p(r))); jj=j[hit]; l=l-(1-np.exp(lr[np.minimum(jj+n,N)]-lr[jj])) if k!="B1" else np.maximum(l,0)
            l=np.log(1-np.minimum(l,.99)); np.add.at(z,(c[hit],d[hit]),l)
            if k in KEEP: np.add.at(perm,c[hit],l)
        e_=np.cumsum(z,1); pk=np.maximum(np.maximum.accumulate(e_,1),0); f=100*(1-np.exp((e_-pk).min(1))); g=100*np.expm1(e_[:,-1]/Y); pl=100*(1-np.exp(perm))
        q=lambda x,p:round(float(np.quantile(x,p)),2); O[a]=dict(growth_median=q(g,.5),growth_low5=q(g,.05),growth_average=round(100*float(np.expm1(e_[:,-1].mean()/Y)),2),fall_median=q(f,.5),fall_95=q(f,.95),fall_99=q(f,.99),fall_over_10=round(100*float((f>10).mean()),1),fall_over_15=round(100*float((f>15).mean()),1),fall_over_25=round(100*float((f>25).mean()),1),keeper_loss_over_5=round(100*float((pl>5).mean()),1),keeper_loss_over_10=round(100*float((pl>10).mean()),1),keeper_loss_over_25=round(100*float((pl>25).mean()),1))
    return O
KEEP={"A1","A2","A3","A4","B2","B3","C1","C2","L1","L2"}
if __name__=="__main__":
    M=build(); RM=real_moves(M); X=arch(M,RM); J,ev,nb,nn=prepare(M,X,RM); print("days of -10% or worse",nb,"share of days with raised risk",round(nn,3))
    hist={a:dict(growth=round(growth(x[0]),2),fall=round(fall(x[0]),2)) for a,x in X.items()}; R_=dict(history=hist)
    # checks
    z=run(M,X,RM,J,ev,0.,0.); plain=np.cumsum(np.log1p(X["1 Best MINT"][0].values)[J],1); pk=np.maximum(np.maximum.accumulate(plain,1),0); assert abs(np.median(100*(1-np.exp((plain-pk).min(1))))-z["1 Best MINT"]["fall_median"])<.01
    a1=[x for x in ev if x[0][0]=="A" and len(x[0])==2]; c=np.unique(np.concatenate([x[1][x[4]<.01] for x in a1])); print("share of clones with an exchange failure at 4% a year",len(c)/B,"by formula",1-np.exp(-.4))
    R_["check_failure_share_4pct"]=[len(c)/B,1-float(np.exp(-.4))]
    R_["no failures"]=z; R_["all failures, base chances"]=run(M,X,RM,J,ev); R_["all chances halved"]=run(M,X,RM,J,ev,.5,.005); R_["all chances doubled"]=run(M,X,RM,J,ev,2.,.02)
    ex=(M["r"]["1 Best MINT"]-M["bill"]); g=M["r"]["1 Best MINT"]; lo,hi=0.,1.
    for _ in range(40): m=(lo+hi)/2; lo,hi=(m,hi) if growth(g-m*ex.mean())>14 else (lo,m)
    R_["plan_on_shift"]=m; R_["no failures, Best MINT at 14%"]=run(M,X,RM,J,ev,0.,0.,shift=m); R_["all failures, Best MINT at 14%"]=run(M,X,RM,J,ev,shift=m)
    R_["exchange failure only"]={f"{100*h:g}%":run(M,X,RM,J,ev,0.,h,only="A") for h in GRID}
    R_["expected cost of exchange failure, points a year"]={f"{100*h:g}%":{a:round(100*h/4*sum(x[2][i].mean() for i in("A1","A2","A3","A4"))*x[3],2) for a,x in X.items()} for h in GRID}
    p=lambda h,x,thr:1-np.exp(-h*Y*x[3]*np.mean([(x[2][i]>thr).mean() for i in("A1","A2","A3","A4")]))
    R_["formula: ten-year chance of one exchange failure costing over"]={f"{t}%":{f"{100*h:g}%":{a:round(100*float(p(h,x,t/100)),1) for a,x in X.items()} for h in GRID} for t in (5,10,25)}
    json.dump(R_,open(OUT+"clones.json","w"),indent=1,default=float)
    for k in ("no failures","all failures, base chances","all chances doubled","no failures, Best MINT at 14%","all failures, Best MINT at 14%"): print(k); print(pd.DataFrame(R_[k]).T.assign(hist=[hist[a]["fall"] for a in X]).to_string())
    for t in ("10%","25%"): print(t); print(pd.DataFrame(R_["formula: ten-year chance of one exchange failure costing over"][t]).to_string())
    print(pd.DataFrame(R_["expected cost of exchange failure, points a year"]).to_string())
