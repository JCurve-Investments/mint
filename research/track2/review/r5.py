"""Review item 2: A5 from the written rule tbook."""
import sys, os; import numpy as np, pandas as pd
RAW="/tmp/e8/raw"; END=pd.Timestamp("2025-07-01"); rng=np.random.default_rng(5)
FUT="SIF HGF CLF HOF NGF ZCF ZSF ZWF KCF SBF CTF LEF ZNF ZBF 6EF 6JF 6BF 6AF ESF NQF".split()
def rd(m,col="close"): a=pd.read_csv(f"{RAW}/b1/{m}.csv",index_col=0,parse_dates=True); a=a[~a.index.duplicated(keep="last")]; a=a[a.index<END][col]; return a[a>0].dropna()
class Mk:
    def __init__(s,c,clip=None):
        l=np.log(c); r=l.diff()
        if clip: v0=r.ewm(halflife=20,min_periods=20).std().shift(1); r=r.where(~(r.abs()>clip*v0),0.); l=r.fillna(0).cumsum()
        s.l=l.values; s.ix=c.index; s.v=np.sqrt((r**2).ewm(halflife=20,min_periods=60).mean()).values; s.q=pd.Series(s.v).rolling(250,min_periods=120).median().values; v1=np.sqrt((r**2).ewm(halflife=20,min_periods=20).mean()).values
        y=np.full(len(l),np.nan); y[:-6]=s.l[6:]-s.l[1:-5]; s.y=np.clip(y/(v1*5**.5),-8,8); s.t=((c.index-pd.Timestamp("1970-01-01")).days//91).values
    def lag(s,k): z=np.full(len(s.l),np.nan); z[k:]=s.l[:-k] if k else s.l; return z
    def d(s,k): f=lambda h:np.tanh((s.l-s.lag(k-h))/(s.v*k**.5)); return (f(5)-f(0))/s.v*s.q
    def sig(s,K): return sum(s.d(k) for k in K)/len(K)
def terms(mk,x,y=None):
    y=mk.y if y is None else y; o=np.isfinite(x)&np.isfinite(y); f=lambda z:(lambda q:(q-q.mean())/q.std())(pd.Series(z[o]).rank().values); return f(x)*f(y),mk.t[o]
def link(MK,K,B=1500,ret=False,single=False):
    A=[terms(m,m.sig(K)) for m in MK if len(m.l)>400]; s=np.concatenate([a for a,_ in A]); t=np.concatenate([t for _,t in A]); u,i=np.unique(t,return_inverse=True); g=np.bincount(i,s); n=np.bincount(i)
    if ret: return u,g,n,sum(a.mean()>0 for a,_ in A)
    w=rng.integers(0,len(u),(B,len(u))); return s.mean(),(g[w].sum(1)/n[w].sum(1)).std(),sum(a.mean()>0 for a,_ in A),len(A)
O=(21,63,126,252); NB=[(30,42,90,180),(15,45,100,200),(25,70,140,280),(18,55,110,220)]
p=lambda q:"%.4f (%.4f) right %d/%d"%q
def study(MK,name,prof=True):
    print("==",name); print("own",p(link(MK,O)))
    for K in NB: print(K,p(link(MK,K)))
    print("near by a day or two:",{str(K):round(link(MK,K,2)[0],4) for K in [(20,62,125,251),(22,64,127,253),(20,60,120,250),(23,65,130,255),(19,61,124,250),(24,66,129,255)]})
    for k in O: print("only",k,p(link(MK,(k,))))
    a=link(MK,O,ret=True); bs=[link(MK,K,ret=True) for K in NB]; w=rng.integers(0,len(a[0]),(2000,len(a[0]))); f=lambda x:x[1][w].sum(1)/x[2][w].sum(1); d0=a[1].sum()/a[2].sum()-np.mean([x[1].sum()/x[2].sum() for x in bs])
    if all(len(x[0])==len(a[0]) for x in bs): d=f(a)-np.mean([f(x) for x in bs],0); print("own minus average neighbour %.4f (%.4f)"%(d0,d.std()))
    R=np.array([link(MK,(rng.integers(15,31),rng.integers(42,71),rng.integers(90,141),rng.integers(180,281)),2)[0] for _ in range(120)]); own=link(MK,O,2)[0]; print("120 random sets: mean %.4f sd %.4f share>=own %.3f share>0 %.2f"%(R.mean(),R.std(),(R>=own).mean(),(R>0).mean()))
    if prof: q={k:round(link(MK,(k,),2)[0],3) for k in (10,13,15,17,18,19,20,21,22,23,24,25,27,30,35,42,45,50,55,58,60,61,62,63,64,65,66,68,70,75,80,90,100,110,120,123,125,126,127,129,132,140,160,180,200,220,235,245,249,251,252,253,255,259,265,280)}; print("single look-backs",q)
if __name__=="__main__":
    w=sys.argv[1]
    if w=="fut":
        C={m:rd(m) for m in FUT}; MK=[Mk(c) for c in C.values()]; study(MK,"20 futures")
        for cl in (6,4): Q=[Mk(c,cl) for c in C.values()]; print("jumps beyond",cl,"usual days removed: own",p(link(Q,O)),"nb",[round(link(Q,K,2)[0],4) for K in NB])
        G=dict(metals="SIF HGF",energy="CLF HOF NGF",farm="ZCF ZSF ZWF KCF SBF CTF LEF",bonds="ZNF ZBF",fx="6EF 6JF 6BF 6AF",shares="ESF NQF")
        for g,s in G.items(): Q=[Mk(C[m]) for m in s.split()]; print(g,p(link(Q,O)),[round(link(Q,K,2)[0],4) for K in NB])
        for a,e in (("SIF","SLV"),("HGF","CPER"),("CLF","USO"),("ESF","SPY"),("GCF","GLD")):
            f,x=rd(a),rd(e,"adj"); i=f.index.intersection(x.index); print("no-roll fund",e,[round(link([Mk(z[i])],O,2)[0],4) for z in (f,x)],"(future, fund) same days")
        # calendar: take out each market's own month-of-year average result (other years only); same-calendar-week placebo; roll months
        A=[];T=[]
        for m in MK: 
            mo=m.ix.month.values; yr=m.ix.year.values; y=m.y.copy(); ok=np.isfinite(y); d=pd.DataFrame(dict(y=y,m=mo,r=yr)); s=d.groupby("m").y.transform("sum")-d.groupby(["m","r"]).y.transform("sum"); c=d.groupby("m").y.transform("count")-d.groupby(["m","r"]).y.transform("count"); a,t=terms(m,m.sig(O),y-(s/c).values); A.append(a)
        print("month-of-year average removed",round(np.concatenate(A).mean(),4))
        # other markets not in either set: indexes and other futures of tech1
    if w=="coin":
        A=pd.read_parquet(f"{RAW}/income/coins.parquet"); A=A[A.date<END]; bad="USDC BUSD TUSD FDUSD USDP DAI EUR GBP PAX USDS SUSD AUD USTC PAXG WBTC AEUR USD1 XUSD EURI USDSB BFUSD".split(); A=A[~A.s.isin([x+"USDT" for x in bad])].drop_duplicates(["s","date"]).sort_values(["s","date"]); br=A.groupby("s").date.diff().dt.days.ge(3); k=br.groupby(A.s).cumsum(); A=A[k==0]; ff=pd.date_range(A.date.min(),END-pd.Timedelta(days=1)); C,Q=(A.pivot(index="date",columns="s",values=v).reindex(ff) for v in ("c","qv")); med=Q.rolling(90,min_periods=60).median(); top=med.where((C.notna().cumsum()>=90)&C.notna()).rank(axis=1,ascending=False).shift(1)<=30; L=[c for c in C if top[c].sum()>=365 and c!="BTCUSDT"]; print(len(L)); study([Mk(C[c].dropna()) for c in L],"coins"); print("only while in the top 30 and coins grouped; first/second half")
        B=pd.read_parquet(f"{RAW}/t3/px.parquet").btc.fillna(0); study([Mk((1+B).cumprod())],"bitcoin",False)
    if w=="new":
        A=pd.read_parquet(f"{RAW}/tech1/yahoo.parquet",columns=["date","c","m","kind"]); A["date"]=pd.to_datetime(A.date); A=A[A.date<END]; print(A.groupby("kind").m.unique().apply(lambda z:list(z)[:60]).to_dict()); used="SI=F HG=F CL=F HO=F NG=F ZC=F ZS=F ZW=F KC=F SB=F CT=F LE=F ZN=F ZB=F 6E=F 6J=F 6B=F 6A=F ES=F NQ=F GC=F BTC-USD".split()
        for kd,g in A.groupby("kind"):
            MK=[Mk(x.set_index("date").c.dropna().sort_index().loc[lambda s:(s>0)&~s.index.duplicated()]) for m,x in g.groupby("m") if m not in used and x.c.notna().sum()>800]
            if MK: print(kd,len(MK),"own",p(link(MK,O)),"nb",[round(link(MK,K,2)[0],4) for K in NB])
