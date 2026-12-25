# P9 step 2: the rule and its attacks, offline from the table of collect.py
import sys,os,json,numpy as np,pandas as pd
from scipy.stats import t as T
D="/home/user/w/data/r3/rev_principle/"
CONF="2020-09 2020-12 2021-07 2022-06 2023-01 2023-10 2024-08 2025-02".split(); NEW="2023-07 2024-01 2024-06 2024-12 2025-05".split()
def load(ms):
    X=pd.concat([pd.read_parquet(f"{D}{m}.parquet") for m in ms if os.path.exists(f"{D}{m}.parquet")],ignore_index=True); X["pair"]=X.b+X.q; X["day"]=X.t//86400
    s=X["u1_o"].copy(); s2=s.fillna(X["u2_o"]).fillna(X["u3_o"]).fillna(X["u4_o"]); X["exit"]=s2/X.qc; return X[X.tick/X.med<=.005]
def fills(X,d=.05,old=False,cool=300,steps=1):
    F=X.F2 if old else X.F1; own=X.xc2 if old else X.xc1; bid=np.floor(np.fmin(F*(1-d),own)/X.tick+1e-6)*X.tick
    ok=(X.x_l<bid-(steps-.01)*X.tick)&(X.x_l<bid*.9998)&(bid>0)&own.notna(); Y=X[ok].assign(bid=bid[ok]).sort_values(["pair","t"]); keep=np.zeros(len(Y),bool); lp=None; lt=0
    for i,(p,t) in enumerate(zip(Y.pair.to_numpy(),Y.t.to_numpy())):
        if p!=lp or t-lt>=cool: keep[i]=True; lp=p; lt=t
    Y=Y[keep]; Y=Y.assign(usd=Y.x_qv*Y.qc); return Y.assign(net=100*(Y.exit/Y.bid-1.003))
def cl(Y,c="net",by="day"):
    Y=Y[np.isfinite(Y[c])]
    if len(Y)<2: return [len(Y)]
    g=Y.groupby(by)[c].agg(["sum","count"]); m=g["sum"].sum()/g["count"].sum(); se=(((g["sum"]-m*g["count"])**2).sum())**.5/g["count"].sum(); return [len(Y),round(float(m),2),round(float(se),2)]
def money(X,m,N=50,u=200,d=.05,share=.5,col="net",extra=0.,old=False,daily=False):
    x=X[X.m==m]; r=fills(x,.03)[["pair","day"]]; f=fills(x,d,old=old); d0=int(pd.Timestamp(m+"-01").timestamp()//86400); nd=pd.Timestamp(m+"-01").days_in_month; S=[]
    for k in range(d0+7,d0+nd):
        top=r[(r.day>=k-7)&(r.day<k)].pair.value_counts().head(N).index; g=f[(f.day==k)&f.pair.isin(top)]; S.append(float((np.minimum(u,share*g.usd)*(g[col]-extra)/100).sum()))
    return S if daily else round(100*sum(S)*30.4/(nd-7)/(N*u),2)
def main():
    C=load(CONF); W=load(NEW); O={}; new=[m for m in NEW if m in set(W.m)]
    for nme,X in (("CONFIRM",C),("FIVE NEW MONTHS",W),("SINCE 2023, NOT DESIGN",pd.concat([C[C.m>="2023"],W]))):
        R={}; Y=fills(X); R["rule as written"]=cl(Y); a=cl(Y); R["p by day; by month (t, months-1)"]=[round(float(T.sf(a[1]/a[2],Y.day.nunique()-1)),4)]; mo=cl(Y,by="m"); nm=Y.m.nunique(); se=mo[2]*(nm/(nm-1))**.5; R["p by day; by month (t, months-1)"]+=[round(float(T.sf(mo[1]/se,nm-1)),3),"se by month",round(se,2)]
        R["by month"]={m:cl(g) for m,g in Y.groupby("m")}; R["exit price missing (left out)"]=int((~np.isfinite(Y.exit)).sum())
        for k,c in (("exit at close of that minute","u1_c"),("exit one minute later","u2_o"),("exit five minutes later","u6_o"),("exit at the low of the exit minute","u1_l")): R[k]=cl(Y.assign(z=100*(Y[c]/Y.qc/Y.bid-1.003)),"z")
        R["order one minute older"]=cl(fills(X,old=True)); R["two steps under"]=cl(fills(X,steps=2)); q3=Y.q.isin(["BTC","ETH","BNB"])
        R["fees .3 + half spread .1"]=cl(Y.assign(net=Y.net-.1)); R["fees .3 + .3"]=cl(Y.assign(net=Y.net-.3))
        sold=(Y.x_qv-Y.x_tb)*Y.qc; R["sellers traded over $400 in the minute"]=cl(Y[sold>400]); R["share with under $400 / under $50 sold"]=[round(float((sold<400).mean()),2),round(float((sold<50).mean()),2)]
        R["pair silent 5 min or more before"]=cl(Y[Y.xage>=5]); R["pair traded the minute before"]=cl(Y[Y.xage==0]); R["liquid pair silent the minute before"]=cl(Y[Y.uage>0])
        R["pair already 2% or more under fair before"]=cl(Y[Y.xc1/Y.F1<.98]); mv=100*(Y.F0/Y.F1-1); R["fair itself fell: under 1 / 1 to 4 / over 4%"]=[cl(Y[mv>-1]),cl(Y[(mv<=-1)&(mv>-4)]),cl(Y[mv<=-4])]
        Y=Y[np.isfinite(Y.net)]; Y=Y.assign(D=np.minimum(200,.5*Y.usd)*Y.net/100); dd=Y.groupby("day").D.sum().sort_values(ascending=False); dn=Y.groupby("day").net.agg(["sum","count"]).sort_values("sum",ascending=False); R["dollars all pairs; share of best 1, 3, 5 days"]=[round(float(dd.sum()))]+[round(float(dd.head(k).sum()/dd.sum()),2) for k in (1,3,5)]
        R["% a fill without best 1, 3, 5 days"]=[round(float(dn["sum"].iloc[k:].sum()/dn["count"].iloc[k:].sum()),2) for k in (1,3,5)]; R["% a fill without worst 1, 3, 5 days"]=[round(float(dn["sum"].iloc[:-k].sum()/dn["count"].iloc[:-k].sum()),2) for k in (1,3,5)]; R["worst days"]=[[str(pd.Timestamp(int(k)*86400,unit="s").date()),round(float(v["sum"]/v["count"]),2),int(v["count"])] for k,v in dn.tail(3).iterrows()]
        R["quotes gone now (BUSD, TUSD) / quotes that still exist"]=[cl(Y[Y.q.isin(["BUSD","TUSD"])]),cl(Y[~Y.q.isin(["BUSD","TUSD"])])]; R["from 2024"]=cl(Y[Y.m>="2024"])
        R["one fill a coin-minute"]=cl(Y.drop_duplicates(["b","t"])); R["day means, equal weight"]=[round(float((dn["sum"]/dn["count"]).mean()),2),round(float((dn["sum"]/dn["count"]).std()/len(dn)**.5),2)]
        O[nme]=R
    A=pd.concat([C,W]); ms=[m for m in CONF+NEW if m in set(A.m)]; post=[m for m in ms if m>="2023"]; M={}
    s=lambda f,L=post:(lambda z:[round(float(np.mean(z)),2),round(float(np.std(z,ddof=1)/len(z)**.5),2),z])([f(m) for m in L])
    M["50 pairs $200, all months in order"]=dict(zip(ms,[money(A,m) for m in ms]))
    M["since 2023, not design: % a month of waiting money, error"]=s(lambda m:money(A,m)); M["  with .1 spread more"]=s(lambda m:money(A,m,extra=.1)); M["  order a minute older"]=s(lambda m:money(A,m,old=True)); M["  25 pairs"]=s(lambda m:money(A,m,N=25)); M["  100 pairs"]=s(lambda m:money(A,m,N=100))
    M["  $20 each (account $10,000, 10% waiting)"]=s(lambda m:money(A,m,u=20)); M["  $1,000 each, a tenth of the minute"]=s(lambda m:money(A,m,u=1000,share=.1)); M["  $2,000 each (account $1m)"]=s(lambda m:money(A,m,u=2000)); M["  $200, a tenth of the minute"]=s(lambda m:money(A,m,share=.1))
    M["  from 2024 (BUSD gone)"]=s(lambda m:money(A,m),[m for m in post if m>="2024"]); M["  the five new months"]=s(lambda m:money(A,m),new); M["  the four confirm months"]=s(lambda m:money(A,m),[m for m in post if m not in new])
    dl=sum([money(A,m,daily=True) for m in post],[]); dl=np.sort(np.array(dl)); M["  dollars since 2023; best 1, 3, 5 days; worst day; days"]=[round(float(x),1) for x in (dl.sum(),dl[-1],dl[-3:].sum(),dl[-5:].sum(),dl[0],len(dl))]
    O["MONEY"]=M; json.dump(O,open("../out/p9_review.json","w"),indent=1,default=str)
    for k,v in O.items():
        print("==",k)
        for a,b in v.items(): print("  ",a,":",b)
if __name__=="__main__": main()
