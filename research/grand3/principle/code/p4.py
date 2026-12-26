import pandas as pd,numpy as np,sys,json
D="/home/user/w/data/r3/principle/y/"; part=sys.argv[1]
a,b=dict(design=("2008-11-05","2016-12-31"),confirm=("2017","2025-06-30"))[part]
ETF="SPY QQQ IWM DIA SMH SOXX XLF XLE GDX GDXJ XBI FXI EEM TLT UNG USO SLV".split(); ST={"TSLA":"2022-08-09","COIN":"2022-08-09","NVDA":"2022-12-13","MSTR":"2024-08-15"}
CTL="XLP XLU XLV XLI XLY XLB EWA EWC EWG EWU EWH EWS".split()
def load(s,end):
    d=pd.read_csv(D+s+".csv",parse_dates=["date"]).drop_duplicates("date").set_index("date")[:end]
    d=d[d.volume>0]; r=d["adj"].pct_change(); div=(d["div"]/d.close.shift()).fillna(0)
    on=(d.open.shift(-1)+d["div"].shift(-1).fillna(0))/d.close-1; sd=r.rolling(60).std().shift()
    return pd.DataFrame(dict(s=s,r=r,z=r/sd,on=on,nx=r.shift(-1),i2=d.close.shift(-1)/d.open.shift(-1)-1,sd=sd))
def pool(L,a,b,end,z=2):
    X=[]
    for s in L:
        x=load(s,end)[max(a,ST.get(s,a)):b]; X.append(x)
    X=pd.concat(X).dropna(subset=["z","on"]); X=X[(X.on.abs()<.3)]; return X[X.z.abs()>=z]
def cl(X,col,cost=.0006,add=0):
    x=(-np.sign(X.r)*X[col]-cost+add); g=x.groupby(X.index).mean().dropna()*100
    return dict(n=len(X),days=len(g),pct=round(float(g.mean()),3),se=round(float(g.std()/len(g)**.5),3),t=round(float(g.mean()/g.std()*len(g)**.5),2))
if __name__=="__main__":
    O={}; X=pool(ETF+list(ST),a,b,b)
    O["main net"]=cl(X,"on"); O["planted .15"]=cl(X,"on",add=.0015); O["to next close net"]=cl(X,"nx"); O["next day open to close gross"]=cl(X,"i2",0)
    O["up days"]=cl(X[X.r>0],"on"); O["down days"]=cl(X[X.r<0],"on")
    for z in (1,1.5,3): O[f"z>={z}"]=cl(pool(ETF+list(ST),a,b,b,z),"on")
    O["shares"]=cl(X[X.s.isin(ST)],"on") if X.s.isin(ST).any() else None
    O["control funds, same years"]=cl(pool(CTL,a,b,b),"on")
    O["same funds before 2006-11"]=cl(pool(ETF,"1998","2006-10-31","2006-10-31"),"on")
    O["years"]={int(y):cl(g,"on") for y,g in X.groupby(X.index.year)}
    O["funds"]={s:cl(g,"on") for s,g in X.groupby("s")}
    json.dump(O,open(f"../out/p4_{part}.json","w"),indent=1)
    for k,v in O.items():
        if isinstance(v,dict) and "n" not in v:
            for q,w in v.items(): print("  ",q,w)
        else: print(k,v)
