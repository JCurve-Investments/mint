"""A1: cash behind a short leg at equal cover. Usage: a1.py"""
from feat import *
d,S,F,Y,cd=build(); O={}; jn=[S.index(s) for s in NEW]; jo=[S.index(s) for s in OLD]
P={k:np.exp(.5*forecast(F,Y,d,v)) for k,v in SETS.items()}; P["S0"]=np.ones_like(P["S2"]); P["S1"]=np.exp(F["ew"]); np.savez(D+"scores.npz",**{k:v for k,v in P.items()},**{f"y{k}":v for k,v in Y.items()},d=d.values.astype("datetime64[ns]").astype("int64"),S=np.array(S))
te=d>="2021-01-01"
def cash(y,s,u):  # multiplier so that a share u is not covered, then average cash (percent of the short)
    z=y/s; m=np.quantile(z,1-u,method="higher"); return m*s.mean()
def cmp(y,A,B,cols,u,rows,B_=400):
    y,a,b=y[rows][:,cols],A[rows][:,cols],B[rows][:,cols]; ok=np.isfinite(y)&np.isfinite(a)&np.isfinite(b); ca,cb=cash(y[ok],a[ok],u),cash(y[ok],b[ok],u); ix=bidx(len(y),91,B_); r=[]
    for i in ix: k=ok[i]; r.append(np.log(cash(y[i][k],a[i][k],u)/cash(y[i][k],b[i][k],u)))
    r=np.array(r); return dict(cash_a=100*ca,cash_b=100*cb,saving=1-ca/cb,se=r.std(),lo=1-np.exp(np.quantile(r,.975)),hi=1-np.exp(np.quantile(r,.025)),p=float((r>=0).mean()),n=int(ok.sum()))
for nm,cols in (("new",jn),("old",jo),("btc",[0])):
    for h in (24,1,4,48):
        for u in (.001,.01):
            for a,b in (("S1","S0"),("S2","S0"),("S2","S1")):
                r=cmp(Y[h],P[a],P[b],cols,u,te); O[f"{nm} h{h} u{u} {a}v{b}"]=r
                if h==24 or (h==4 and u==.001): print(nm,h,u,a,b,{k:round(v,3) for k,v in r.items()},flush=True)
for a in ("S3","S4","S5"):
    for nm,cols in (("new",jn),("btc",[0])):
        rows=te&np.isfinite(P[a][:,0]); q=[cmp(Y[24],P[a],P["S2"],cols,u,rows) for u in (.001,.01)]; O[f"{nm} h24 {a}vS2"]=q; print(nm,a,[{k:round(v,3) for k,v in x.items()} for x in q],flush=True)
# honest multipliers: quantile of rise/score over all earlier days, pooled over the coin's group
def honest(y,s,u,cols,rows):
    z=(y/s)[:,cols]; m=np.full(len(z),np.nan); L=[]
    for i in range(len(z)):
        if rows[i] and i>=2: v=np.concatenate(L[:-1]) if i%7==0 or np.isnan(m[i-1]) else None; m[i]=np.quantile(v,1-u) if v is not None and len(v)>2000 else (m[i-1] if i else np.nan)
        w=z[i]; L.append(w[np.isfinite(w)])
    return m
for nm,cols in (("new",jn),):
    for u in (.01,.001):
        for k in ("S0","S1","S2","S3"):
            s=P[k].copy(); s0=s.copy()
            if k in("S2","S3"): s0=np.where(np.isfinite(s),s,np.nan)
            rows=(d>=("2022-04-01" if k=="S3" else "2021-07-01")); m=honest(Y[24],s0,u,cols,d>="2021-06-01"); c=m[:,None]*s[:,cols]; y=Y[24][:,cols]; ok=np.isfinite(c)&np.isfinite(y)&rows[:,None]; miss=(y>c)&ok; dm=np.where(ok.any(1),miss.sum(1)/np.maximum(ok.sum(1),1),np.nan); x=dm[rows]; ix=bidx(len(x),91,500); se=np.nanmean(x[ix],1).std(); md=np.nan_to_num(dm)>0; aft=np.r_[False,md[:-1]]&rows; pin=np.where(y>c,(1-u)*(y-c),u*(c-y)); O[f"honest {nm} u{u} {k}"]=r=dict(not_covered=float(miss.sum()/ok.sum()),se=float(se),target=u,after_a_miss_day=float(np.nanmean(dm[aft])),cash=100*float(c[ok].mean()),quantile_loss=100*float(pin[ok].mean()),n=int(ok.sum()),misses=int(miss.sum()),by_year={int(q):float(miss[d.year==q].sum()/max(ok[d.year==q].sum(),1)) for q in range(2021,2026)}); print(k,u,clean(r),flush=True)
# forecast gain in ordinary terms
for a,b in (("S2","S1"),("S3","S2"),("S4","S2"),("S5","S2")):
    y=Y["pk"][:,jn]; f=lambda k:(2*np.log(P[k][:,jn]) if k!="S1" else None)
    if b=="S1":  # calibrate S1 with the same walk-forward regression on ew alone
        Q=forecast(F,Y,d,["ew"])[:,jn]
    else: Q=f(b)
    e1,e2=(y-f(a))**2,(y-Q)**2; ok=np.isfinite(e1)&np.isfinite(e2)&te[:,None]; q=np.where(ok.any(1),np.where(ok,e2-e1,0).sum(1)/np.maximum(ok.sum(1),1),np.nan)[te]; ix=bidx(len(q),91,500); O[f"forecast {a} v {b}"]=r=dict(error_a=float(e1[ok].mean()),error_b=float(e2[ok].mean()),gain=float(e2[ok].mean()-e1[ok].mean()),se=float(np.nanmean(q[ix],1).std())); print(a,b,clean(r))
save("a1",O)
