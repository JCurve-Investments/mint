"""Rebuild GOLD-REV, GOLD-DIPS, DIP-HEDGE, GOLD-CALM, MONTH-TURN from raw daily prices, own code."""
from common_b import *; import re
n=pd.read_parquet(f"{RAW}/r153_quant/new.parquet"); n=n[n.date<END]
F1=pd.read_parquet(f"{RAW}/tech1/yahoo.parquet") ; F1=F1[F1.date<END]; print(F1.groupby("kind").m.nunique().to_dict(), list(F1[F1.kind!="share"].m.unique())[:80])
def wide(d): 
    d=d.drop_duplicates(["m","date"]); W=d.pivot(index="date",columns="m",values="adj"); W.index=W.index.astype("datetime64[ns]"); W=W[W.index.dayofweek<5]; return W
rawm="GC=F SI=F PL=F PA=F HG=F CL=F BZ=F NG=F HO=F RB=F ZC=F ZW=F ZS=F KC=F CC=F CT=F SB=F LE=F HE=F GF=F ZR=F KE=F ALI=F HRC=F DC=F ZL=F ZM=F ZO=F OJ=F LBS=F".split()
D=pd.concat([F1[["date","m","adj"]],n[["date","m","adj"]]]); W=wide(D[D.m.isin(rawm)]); IX=wide(n[n.kind=="index"]); 
print("raw materials",list(W.columns),W.index[0],"indexes",IX.shape[1])
def ret(c): r=c.pct_change(fill_method=None); r=r.where((r.abs()<.3)); return r.fillna(0).where(c.ffill().notna())
def vs(r): return r.ewm(halflife=20,min_periods=60).std()*252**.5
def show(nm,x,L=63):
    x=x.dropna(); s=sr(x,252); e=boot(lambda q:sr(q[:,0],252),x.values[:,None],L,1500).std(); print(f"  {nm}: SR {s:+.2f} ({e:.2f}) {x.index[0].year}-{x.index[-1].year}",flush=True); return s,e
def rev(W,h,cost):
    o={}
    for m in W:
        c=W[m].dropna(); r=c.pct_change().clip(-.3,.3).fillna(0); 
        if len(c)<750: continue
        w=(-np.sign(c/c.shift(h)-1)*(.1/vs(r)).clip(upper=1.5)); w=w.rolling(5).mean().shift(2); o[m]=w*r-w.diff().abs()*cost
    return pd.DataFrame(o)
print("GOLD-REV: against the last month")
for h in (10,21,42):
    for ct in (0,.0004): B=rev(W,h,ct); show(f"h{h} cost {ct} all raw",B.mean(axis=1)); 
    G=rev(W[[c for c in ("GC=F","SI=F","PL=F","PA=F","HG=F") if c in W]],h,.0003); show(f"   five metals h{h}",G.mean(axis=1)); 
    if "GC=F" in G: show("   gold alone",G["GC=F"])
def dips(W,cost,ma=200,z=1.,k=5,cond=True):
    o={};base={}
    for m in W:
        c=W[m].dropna(); 
        if len(c)<750: continue
        l=np.log(c); r=c.pct_change().clip(-.3,.3).fillna(0); s=l.diff().rolling(60,min_periods=40).std(); f=(l-l.shift(k))/(s*k**.5); up=(c>c.rolling(ma).mean()) if ma else pd.Series(True,c.index); g=(up&(f<-z)); h=g.astype(float).rolling(5,min_periods=1).max().shift(2).fillna(0); q=(.1/252**.5/r.ewm(halflife=20,min_periods=60).std()).shift(2).clip(upper=3); o[m]=h*r*q-h.diff().abs()*q*cost; base[m]=(up.astype(float).shift(2).fillna(0))*r*q
    return pd.DataFrame(o),pd.DataFrame(base)
print("GOLD-DIPS: buy a 5-day fall inside an up-trend")
for nm,ww in (("raw materials",W),("metals",W[[c for c in ("GC=F","SI=F","PL=F","PA=F","HG=F") if c in W]]),("indexes",IX)):
    o,ba=dips(ww,.0004); a=show(nm+" dips",o.mean(axis=1)); show(nm+" always long in up-trend",ba.mean(axis=1)); x=o.mean(axis=1); y=ba.mean(axis=1); k=x.notna()&y.notna()&(y.abs()>0); be=np.cov(x[k],y[k])[0,1]/y[k].var(); show(nm+f" dips less their trend part (beta {be:.2f})",x[k]-be*y[k])
print("DIP-HEDGE: monthly link of dips (no trend filter) with trend books")
o,_=dips(IX,.0003,ma=0); 
def tr(W,h=21,cost=.0003):
    q={}
    for m in W:
        c=W[m].dropna()
        if len(c)<750: continue
        r=c.pct_change().clip(-.3,.3).fillna(0); w=((c>c.shift(h))*(.1/vs(r)).clip(upper=2)).shift(2); q[m]=w*r-w.diff().abs()*cost
    return pd.DataFrame(q)
x=o.mean(axis=1); t=tr(IX).mean(axis=1); M=pd.read_parquet(f"{RAW}/t3/best.parquet").best.dropna(); mm=M.groupby(M.index.to_period("M")).sum(); a=x.groupby(x.index.to_period("M")).sum(); b_=t.groupby(t.index.to_period("M")).sum()
def cr(u,v,nm):
    z=pd.concat([u,v],axis=1).dropna(); f=lambda q:np.corrcoef(q[:,0],q[:,1])[0,1]; d=boot(f,z.values,12,2000); print(f"  {nm}: link {f(z.values):+.2f} ({d.std():.2f}) months {len(z)}; when trend<0: {100*z[z.iloc[:,1]<0].iloc[:,0].mean():+.2f}, worst fifth {100*z[z.iloc[:,1]<=z.iloc[:,1].quantile(.2)].iloc[:,0].mean():+.2f}, else {100*z[z.iloc[:,1]>=0].iloc[:,0].mean():+.2f}; dips mean {100*z.iloc[:,0].mean():+.3f}")
cr(a,b_,"index dips v index trend"); cr(a,mm,"index dips v MINT itself"); 
P=btc(); og,_=dips(pd.DataFrame({"GC":W["GC=F"]}) if "GC=F" in W else pd.DataFrame({"GC":cs(f'{RAW}/y_GLD.csv','adj')}),.0003,ma=0); ob,_=dips(pd.DataFrame({"BTC":P}),.0015,ma=0); dd=lambda s:s.groupby(s.index.to_period("M")).sum(); cr(dd(ob.BTC.dropna()),mm,"Bitcoin dips v MINT"); cr(dd(og.GC.dropna()),mm,"gold dips v MINT")
print("MONTH-TURN")
for a0,e0 in (("1990","2012"),("2013","2025")):
    u={}
    for m in IX:
        c=IX[m].dropna()[a0:e0]
        if len(c)<750: continue
        g=pd.Series(1,c.index).groupby(c.index.to_period("M")); k=g.cumcount(); nn=g.transform("size"); w=((nn-k<=1)|(k<3)).astype(float); u[m]=w*c.pct_change().clip(-.25,.25).fillna(0)-w.diff().abs().fillna(0)*.0003
    show(f"{a0}-{e0} {len(u)} indexes, not above T-bills",pd.DataFrame(u).mean(axis=1))
