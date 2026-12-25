"""Devil A: FUND-MOMENTUM rebuilt from the raw Yahoo answers with own code."""
import json,glob,hashlib,os,sys,urllib.parse; import numpy as np, pandas as pd
R="/tmp/e8/raw"; END=pd.Timestamp("2025-07-01")
def boot(x,ppy,L,B=3000,seed=3):
    x=np.asarray(x.dropna(),float); n=len(x); k=n//L; a=np.random.default_rng(seed).integers(0,n-L+1,(B,k)); c=np.r_[0,x.cumsum()]; c2=np.r_[0,(x*x).cumsum()]; m=(c[a+L]-c[a]).sum(1)/(k*L); s=(c2[a+L]-c2[a]).sum(1)/(k*L); q=m/np.sqrt(s-m*m)*ppy**.5; return float(round(x.mean()/x.std()*ppy**.5,2)),float(round(q.std(),2))
def load():
    N=pd.read_parquet(f"{R}/r153_quant/new.parquet",columns=["m","kind"]).drop_duplicates(); O={}; G={}
    for m,k in N.values:
        if not (k.startswith("share") and k!="share_TR" or k=="index"): continue
        j=json.load(open(f"{R}/r153_quant/y/{urllib.parse.quote(m,safe='')}.json"))["chart"]["result"][0]; q=j["indicators"]["quote"][0]; a=j["indicators"].get("adjclose",[{}])[0].get("adjclose") or q["close"]
        t=pd.to_datetime(np.array(j["timestamp"]),unit="s",utc=True).tz_convert(j["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize(); s=pd.Series(np.array(a,float),t); s=s[(s>0)&(s.index<END)]; s=s[~s.index.duplicated()]; O[m]=s; G[m]=k
    return O,G
def fix(s):
    """drop one-day spikes that come straight back (bad prints), using only the ratio to the median of the 5 days around"""
    med=s.rolling(5,center=True,min_periods=3).median(); return s.where((np.log(s/med)).abs()<.35)
def live(s):
    """60-day volatility at month end; missing while the price is stale (a quarter of the days unchanged) or the volatility is below .4% a day"""
    r=np.log(fix(s).ffill()).diff().clip(-.3,.3); v=r.rolling(60,min_periods=40).std(); z=(r.abs()<1e-9).rolling(250,min_periods=60).mean(); return v.where((v>.004)&(z<.25)).resample("ME").last()
def monthly(O):
    P=pd.DataFrame({m:fix(s).resample("ME").last() for m,s in O.items()}); V=pd.DataFrame({m:live(s) for m,s in O.items()}); return P,V
def book(P,V,G,skip=1,look=12,riskadj=True,lag=0,cost=.0005,borrow=.005,cap=.5,minn=5,shift_from=None,ivol=True):
    """end-of-month signal, held next month. returns long, short (each against the country mean), net book scaled to nothing."""
    P=P.ffill(limit=1); r=P.pct_change(fill_method=None).clip(-.6,cap*2); s=np.log(P.shift(skip))-np.log(P.shift(look)); s=s/V if riskadj else s.where(V.notna()); W=pd.DataFrame(0.,P.index,P.columns)
    for g in sorted(set(G.values())):
        c=[m for m in P if G[m]==g]
        if len(c)<minn: continue
        k=s[c].rank(axis=1,pct=True); n=s[c].notna().sum(axis=1); iv=(1/V[c]).where(k.notna()) if ivol else k.notna().astype(float).where(k.notna()); up=iv.where(k>2/3,0).fillna(0); dn=iv.where(k<=1/3,0).fillna(0); W[c]=(up-0*dn).where(n>=minn,0)-dn.where(n>=minn,0)
    U=W.clip(lower=0); D=-W.clip(upper=0); U=.5*U.div(U.sum(axis=1).replace(0,np.nan),axis=0).fillna(0); D=.5*D.div(D.sum(axis=1).replace(0,np.nan),axis=0).fillna(0); Wt=U-D
    H=Wt.shift(1+lag).fillna(0); to=Wt.diff().abs().sum(axis=1).shift(1+lag).fillna(0); g_=(H*r.fillna(0)).sum(axis=1); mk=r.mean(axis=1); 
    L=(U.shift(1+lag)*r.fillna(0)).sum(axis=1)-.5*mk; S=-(D.shift(1+lag)*r.fillna(0)).sum(axis=1)+.5*mk
    return pd.DataFrame(dict(gross=g_,net=g_-to*cost-(D.shift(1+lag).sum(axis=1)*borrow/12),L=L,S=S,to=to,n=(H!=0).sum(axis=1)))
res_=lambda m:int(hashlib.md5(m.encode()).hexdigest(),16)%4==0
if __name__=="__main__":
    O,G=load(); sh={m:s for m,s in O.items() if G[m]!="index"}; P,V=monthly(sh); P.to_pickle("P.pkl");V.to_pickle("V.pkl");pd.Series(G).to_pickle("G.pkl")
    def sc(x): x=x[x.n>0]; x=x.loc["1985":] ; v=x.net.expanding(24).std().shift(1); return x.div(v,axis=0).assign(n=x.n)[24:]
    def show(nm,x): z=sc(x); f=lambda a:boot(a,12,6); print(f"{nm:42s} n {len(z)} net {f(z.net)} gross {f(z.gross)} long {f(z.L)} short {f(z.S)} | to2014 {f(z.net[:'2014'])} 2015+ {f(z.net['2015':])}",flush=True)
    op=[m for m in P if not res_(m)]; rs=[m for m in P if res_(m)]
    for nm,c in (("open shares (theirs .43)",op),("reserve (theirs .40)",rs),("all",list(P))): show(nm,book(P[c],V[c],{m:G[m] for m in c}))
    c=[m for m in P if G[m]!="share_US"]; g={m:G[m] for m in c}; a=(P[c],V[c],g)
    show("no US list",book(*a)); show("no US, plain 12-1 return",book(*a,riskadj=False)); show("no US, equal weights",book(*a,ivol=False)); show("no US, cost .20 borrow 2%",book(*a,cost=.002,borrow=.02)); show("no US, cost .30 borrow 4%",book(*a,cost=.003,borrow=.04)); show("no US, no skipped month",book(*a,skip=0)); show("no US, one month late",book(*a,lag=1)); show("placebo 24-12",book(*a,skip=12,look=24)); show("placebo 36-24",book(*a,skip=24,look=36)); show("placebo 60-12",book(*a,skip=12,look=60))
    show("one world ranking, not in countries",book(P[c],V[c],{m:"x" for m in c}))
    C={}
    for k in sorted(set(g.values())): q=[m for m in c if G[m]==k]; C[k]=boot(sc(book(P[q],V[q],{m:k for m in q})).net,12,6) if len(q)>=6 else None
    print(C)
    # old US shares: 261 large, and indexes
    y=pd.read_parquet(f"{R}/tech1/yahoo.parquet",columns=["date","adj","m","kind"]); y=y[(y.kind=="share")&(y.date<END)]; Q={m:pd.Series(d.adj.values.astype(float),pd.DatetimeIndex(d.date)) for m,d in y.groupby("m")}; Q={m:s[~s.index.duplicated()] for m,s in Q.items()}; p,v=monthly(Q); g={m:"US" for m in p}; show("261 old US shares (theirs -.10)",book(p,v,g)); p.to_pickle("Pus.pkl");v.to_pickle("Vus.pkl")
    ix={m:s for m,s in O.items() if G[m]=="index"}; p,v=monthly(ix); show("indexes, one ranking (theirs .40)",book(p,v,{m:"i" for m in p},minn=10))
