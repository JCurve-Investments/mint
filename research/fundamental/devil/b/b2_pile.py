"""Devil B: resizing against own book at the SAME added risk; the pile of ideas with own regression, own redraws, honest cost handling and a volatility-weighted version."""
import json, os, glob, numpy as np, pandas as pd
from scipy import stats as st
import importlib.util; HERE=os.path.dirname(os.path.abspath(__file__)); R="/tmp/e8/raw"; END=pd.Timestamp("2025-07-01"); O={}
x=pd.read_parquet(f"{R}/t3/best.parquet").fillna(0); e=pd.read_parquet(f"{R}/t3/exposure.parquet"); px=pd.read_parquet(f"{R}/t3/px.parquet"); x=x["2015-07-20":"2025-06-30"]; ix=x.index; m=x.best.values; T=len(m); hb=e.btc.reindex(ix).fillna(0).values; rb=px.btc.reindex(ix).fillna(0).values; rg=px.gold.reindex(ix).fillna(0).shift(1).fillna(0).values
# --- 1 same added risk
v=pd.Series(rb).ewm(halflife=20,min_periods=5).std().shift(1).bfill().values; y=np.clip(rb/v,-6,6); N=300; q=np.random.default_rng(8); c=np.r_[0,np.cumsum(y)]; F=np.zeros(T); F[:T-5]=c[6:]-c[1:T-4]; F=(F-F.mean())/F.std(); phi=.5**.2; X=np.empty((N,T)); X[:,0]=q.standard_normal(N); u=q.standard_normal((N,T))
for t in range(1,T): X[:,t]=phi*X[:,t-1]+(1-phi**2)**.5*u[:,t]
sm=lambda z: pd.DataFrame(z.T).ewm(halflife=2).mean().values.T
g_=lambda n: 36500*(n.mean(1)/n.std(1)*m.std()-m.mean()); lag=lambda z: np.c_[np.zeros(N),z[:,:-1]]; tr=lambda w: np.abs(np.diff(w,axis=1,prepend=0))
for rho in (0,.07,.15):
    z=np.clip(rho*F+(1-rho**2)**.5*X,-2.5,2.5); r={}
    for nm,zz in (("raw clue",lag(z)),("smoothed as the book is",lag(sm(z)))):
        w=np.minimum(hb*np.clip(1+.5*zz,0,2),.85); d=.5*(w-hb)*rb-.5*tr(w-hb)*.001; te=d.std(1)/m.std(); r["size "+nm]=dict(added_risk=float(te.mean()),full=float(g_(m+d).mean()),at_20=float(g_(m+d*(.2/te)[:,None]).mean()))
    for nm,zz in (("raw clue",lag(z)),("smoothed as the book is",lag(sm(z)))):
        w=np.clip(zz*.10/365**.5/v,-1.5,1.5); s=w*rb-tr(w)*.001; k=m.std()/s.std(1,keepdims=True); r["book "+nm]=dict(at_20=float(g_(m+.2*k*s).mean()),at_size_risk=float(g_(m+k*s*r["size "+nm]["added_risk"]).mean()))
    O[f"same_risk_link_{rho}"]=r; print(rho,{a:{i:round(j,2) for i,j in b.items()} for a,b in r.items()})
# --- 2 the pile
E={}
for f in glob.glob("/home/user/mint/research/p226/teams/*/entries/*.json"): j=json.load(open(f)); E[j["code"]]=j
INSIDE={"SPLIT1","GOLD-MA","TM-BTC1M","REV1-STATE","S2-V1","TM-CARRY","CARRY-K8"}; D={}; info=[]
for f in sorted(glob.glob(f"{R}/p226/*.parquet")):
    c_=os.path.basename(f)[:-8]; r=E[c_].get("real") or {}
    if c_ in INSIDE or not r.get("window"): continue
    s=pd.read_parquet(f).r; assert s.index.max()<END; s=s[r["window"][0]:r["window"][1]]; d=(s-x.best.reindex(s.index)).dropna()
    if d.std()<1e-7 or len(d)<365: continue
    kk=x.best.reindex(d.index).std()/s.reindex(d.index).std(); D[c_]=d.reindex(ix); x2=r.get("x2cost_pp"); info.append(dict(code=c_,cost=np.nan if x2 is None else r["eq_pp"]-x2,scale=kk,to=r.get("turnover_per_year"),cap=r.get("capital_share")))
D=pd.DataFrame(D); I=pd.DataFrame(info).set_index("code"); codes=list(D); M=len(codes); C=np.c_[np.ones(T),m,hb*rb,x.gold.values,rb,rg]; L=91
def fit(X,Z,S):
    a=np.full(Z.shape[1],np.nan); se=a.copy(); gid=np.minimum(np.arange(len(X))//L,len(X)//L-1); pat={}
    for j in range(Z.shape[1]): pat.setdefault(S[:,j].tobytes(),[]).append(j)
    for J in pat.values():
        i=np.flatnonzero(S[:,J[0]]); 
        if len(i)<300: continue
        A=X[i]; Q=np.linalg.pinv(A.T@A); B=Q@(A.T@Z[np.ix_(i,J)]); u=(A@Q[0])[:,None]*(Z[np.ix_(i,J)]-A@B); s=np.zeros((gid.max()+1,len(J))); np.add.at(s,gid[i],u); k=len(np.unique(gid[i])); a[J]=36500*B[0]; se[J]=36500*np.sqrt((s**2).sum(0)*k/(k-1))
    return a,se
S=D.notna().values; Z=D.fillna(0).values; a,se=fit(C,Z,S); cost=I.cost.values
def redraw(X,Z,S,a,B,seed):
    g=np.random.default_rng(seed); Z0=Z-(a/36500)*S; o=[]; G=T//L
    for _ in range(B):
        i=(g.integers(0,T-L+1,G)[:,None]+np.arange(L)).ravel(); aa,ss=fit(X[i],Z0[i],S[i]); t=aa/ss; t[np.abs(t)>12]=np.nan; o.append(t)
    return np.array(o)
N0=redraw(C,Z,S,a,2000,77); cn=np.nansum(N0>1.645,1); O["null_count"]=dict(mean=float(cn.mean()),q=[float(k) for k in np.quantile(cn,[.05,.5,.95])])
def cnt(t,nm):
    k=int(np.nansum(t>1.645)); O[nm]=dict(count=k,p=float((1+(cn>=k).sum())/(1+len(cn)))); print(nm,O[nm])
print(M,"ideas; no cost figure",int(np.isnan(cost).sum()),"wrong sign",int((cost<-.01).sum()),"null",O["null_count"]); print("cost v turnover x fee",(I.cost/(I.to.astype(float)*.1)).replace([np.inf,-np.inf],np.nan).describe().round(2).to_dict())
cnt(a/se,"net"); cnt((a+np.nan_to_num(cost).clip(min=0))/se,"gross, their handling"); cnt((a+np.nan_to_num(cost))/se,"gross, negative costs kept"); cnt((a+np.nan_to_num(cost)/I.scale.values)/se,"gross, cost put on the account's own scale"); cnt(np.where(np.isnan(cost),np.nan,(a+np.nan_to_num(cost))/se),"gross, ideas without a cost figure not counted")
o_=np.array([k.startswith(("CARRY","ORDERS","FUND","TRENDFUND")) for k in codes]); tg=(a+np.nan_to_num(cost).clip(min=0))/se; c2=np.nansum(N0[:,~o_]>1.645,1); k=int((tg[~o_]>1.645).sum()); O["without carry and orders"]=dict(count=k,p=float((1+(c2>=k).sum())/2001)); print(O["without carry and orders"])
near=np.abs(tg-1.645)<.15; print("gross t within .15 of the line",int(near.sum())); O["within_.15_of_line"]=int(near.sum()); O["thresholds"]={}
for h in (1.28,1.5,1.645,1.8,2.,2.33): kk=int((tg>h).sum()); cc=np.nansum(N0>h,1); O["thresholds"][str(h)]=dict(count=kk,null=float(cc.mean()),p=float((1+(cc>=kk).sum())/2001))
print(O["thresholds"])
# volatility-weighted: each day divided by the idea's own past volatility of the difference (20-day half-life, one day old), same for the controls
sd=(D**2).ewm(halflife=20,min_periods=20).mean().shift(2)**.5; flo=(D.std()*.1); W=(1/sd.clip(lower=flo,axis=1)).where(D.notna()).values
def wfit(Z,W,B=None):
    t=np.full(M,np.nan); al=t.copy()
    for j in range(M):
        i=np.flatnonzero(np.isfinite(W[:,j])); w=W[i,j]/np.mean(W[i,j]); A=C[i]*w[:,None]; b=Z[i,j]*w; Q=np.linalg.pinv(A.T@A); B_=Q@(A.T@b); u=(A@Q[0])*(b-A@B_); gg=i//L; s=np.bincount(gg,u,minlength=T//L+1); k=len(np.unique(gg)); al[j]=36500*B_[0]; t[j]=al[j]/(36500*np.sqrt((s**2).sum()*k/(k-1)))
    return al,t
aw,tw=wfit(Z,W); sew=aw/tw; rat=pd.Series(se/sew,codes); O["real_streams_error_ratio_plain_over_weighted"]={k:float(v) for k,v in rat.describe(percentiles=[.1,.25,.5,.75,.9]).items()}; print("error ratio",O["real_streams_error_ratio_plain_over_weighted"])
twg=(aw+np.nan_to_num(cost).clip(min=0))/sew; p=st.norm.sf(tw); od=np.argsort(p); O["weighted"]=dict(net_count=int((tw>1.645).sum()),gross_count=int((twg>1.645).sum()),best=[(codes[i],round(float(aw[i]),2),round(float(tw[i]),2),round(float(a[i]/se[i]),2),round(float(min(1,p[i]*M)),4)) for i in od[:12]]); print(O["weighted"])
json.dump(O,open(f"/tmp/work/devil_b/part_pile.json","w"),indent=1)
