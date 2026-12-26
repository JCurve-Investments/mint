"""C: chance that the account closes 5% or more below today's close within 1, 5, 20 days: does anything beat own size x own swing?"""
from feat import *
z=np.load(D+"scores.npz"); d=pd.DatetimeIndex(z["d"]); S=list(z["S"]); idx,_,A=panel_h(); dd_,SS,F,Y,cd=build(); O={}; n=len(d); RG=np.exp(.5*forecast(F,Y,d,BASE,first=2020)); T0=idx.hour==0
from dd import _book
vx=pd.read_csv(RAW+"/b1/VIX.csv"); print(vx.columns.tolist()[:7]); dc=[c for c in vx.columns if c.lower() in("date","t","unnamed: 0")][0]; cc=[c for c in vx.columns if c.lower() in ("close","c","adj","adj close")][0]; vix=pd.Series(vx[cc].astype(float).values,pd.to_datetime(vx[dc],utc=True).dt.tz_localize(None).dt.normalize()+pd.Timedelta("1D")); vix=vix[~vix.index.duplicated()].sort_index(); vix=vix.reindex(d,method="ffill")
def lossin(r,h):
    """r[t]: account return from mark t to t+1"""
    c=np.log1p(np.nan_to_num(r)); lo=np.full(len(r),np.inf); s=np.zeros(len(r))
    for k in range(h): q=np.r_[c[k:],np.zeros(k)]; s=s+q; lo=np.minimum(lo,s)
    lo[len(r)-h:]=np.nan; lo[~np.isfinite(r)]=np.nan; return lo
def rows(s):
    p=cd[s].values; ok=np.isfinite(p); j=S.index(s); a=np.flatnonzero(ok)[0]; q=pd.Series(p[a:]).ffill().values; ew=ewsd(np.r_[np.nan,q[1:]/q[:-1]-1]); sig=np.r_[np.zeros(30),q[30:]>q[:-30]]; w=_book(q,np.nan_to_num(sig*np.minimum(.4/(ew*365**.5),1)),.2,.85,.15,.5); r=np.r_[q[1:]/q[:-1]-1,np.nan]*w*.5
    e=np.arange(len(q)); en=np.zeros(len(q)); l=-1
    for i in e: l=(i if w[i]>0 and (i==0 or w[i-1]==0) else l); en[i]=i-l if w[i]>0 else 0
    ma=pd.Series(q).rolling(200,min_periods=100).mean().values; G=pd.DataFrame(dict(coin=s,i=np.arange(a,n),w=w*.5,ew=ew,ratio=2*np.log(RG[a:,j]) - 2*np.log(ew),fund=F["fund"][a:,j].clip(-1,3),dv=F["dvol"][a:,j]-np.log(np.maximum(z["S1"][a:,0],1e-4)),ma=(q/ma-1).clip(-1,3),age=np.log1p(en),vix=np.log(vix.values[a:]),news=np.nan_to_num(F["news"][a:,0]))); 
    for h in (1,5,20): G[f"L{h}"]=lossin(r,h)
    return G
Q=pd.concat([rows(s) for s in S]); Q=Q[(Q.w>0)]; Q["dv"]=Q.dv.fillna(0); Q["hasdv"]=(Q.i.map(lambda i:np.isfinite(F["dvol"][i,0]))).astype(float); Q["t"]=d[Q.i.values]
def logit(X,y,lam=3.):
    m,s=X.mean(0),X.std(0)+1e-9; Z=np.c_[np.ones(len(X)),(X-m)/s]; b=np.zeros(Z.shape[1]); R=np.diag(np.r_[0,np.full(X.shape[1],lam)])
    for _ in range(40): p=1/(1+np.exp(-Z@b)); g=Z.T@(y-p)-R@b; H=(Z*(p*(1-p))[:,None]).T@Z+R; st=np.linalg.solve(H,g); b+=st; 
    return lambda q:1/(1+np.exp(-np.c_[np.ones(len(q)),(q-m)/s]@b))
def auc(p,y): r=pd.Series(p).rank().values; a=y.sum(); return (r[y>0].sum()-a*(a+1)/2)/(a*(len(y)-a))
EX=["ratio","fund","dv","hasdv","ma","age","vix","news"]
def wf(Q,h,plant=None):
    q=Q[np.isfinite(Q[f"L{h}"])&np.isfinite(Q[["ew","ratio","fund","ma","vix"]]).all(axis=1)].copy(); y=(q[f"L{h}"].values<=np.log(.95)).astype(float); k=np.log(.05/(q.w*q.ew*h**.5)).values; B=np.c_[k,k**2]; X=np.c_[B,q[EX].values]; X1=np.c_[B,q[["ratio"]].values]; o={}
    for nm,Z in (("base",B),("base + range",X1),("all",X),("all, strong shrinkage",X)):
        f=np.full(len(q),np.nan)
        for yr in range(2021,2026):
            for a in (1,7): t=pd.Timestamp(yr,a,1); te=((q.t>=t)&(q.t<t+pd.DateOffset(months=6))).values; tr=(q.t<t-pd.Timedelta(h,"D")).values; f[te]=logit(Z[tr],y[tr],300. if "strong" in nm else 3.)(Z[te]) if te.any() and tr.any() and y[tr].sum()>=5 else np.nan
        o[nm]=f
    q["y"]=y
    for k_ in o: q[k_]=np.clip(o[k_],1e-6,1-1e-6)
    return q[np.isfinite(q["all"])]
ll=lambda y,p:-(y*np.log(p)+(1-y)*np.log(1-p))
def score(q,B=500):
    r=dict(rows=len(q),events=int(q.y.sum()),rate=float(q.y.mean())); days=q.i.values-q.i.min(); N_=days.max()+1; ix=bidx(N_,91,B)
    l0=ll(q.y,q["base"]); triv=ll(q.y,np.full(len(q),q.y.mean())); r["base_vs_constant_pct"]=float(100*(1-l0.mean()/triv.mean()))
    for k in ("base","base + range","all","all, strong shrinkage"):
        l=ll(q.y,q[k]); g=np.bincount(days,(l0-l).values,N_); w=np.bincount(days,None,N_); w0=np.bincount(days,l0.values,N_); b=100*g[ix].sum(1)/w0[ix].sum(1); f=pd.qcut(q[k],5,labels=False,duplicates="drop"); r[k]=dict(gain_pct=float(100*(1-l.mean()/l0.mean())),se=float(b.std()),p=float((b<=0).mean()),auc=float(auc(q[k].values,q.y.values)),said=[round(float(v),4) for v in q[k].groupby(f).mean()],got=[round(float(v),4) for v in q.y.groupby(f).mean()])
    return r
if __name__=="__main__":
    for h in (1,5,20):
        q=wf(Q,h)
        print(h,'rows',len(q),'events',int(q.y.sum()))
        for nm,g in (("16 new coins",q[q.coin.isin(NEW)]),("9 old coins",q[q.coin.isin(OLD)])): O[f"{nm} {h}d"]=score(g); print(nm,h,clean(O[f"{nm} {h}d"]),flush=True)
    # MINT itself, model fitted on the coins only (earlier years), account = whole MINT
    M=real("actual"); c=mint(M); r=account(M,c); r=pd.Series(r.values,r.index).shift(0); m=r.reindex(d).values; ws=pd.Series(c["wb"][::4],M.days).reindex(d).values*.5; g_=pd.Series(c["wg"],M.days).reindex(d).values*.5; gv=pd.Series(gold_vol(M),M.days).reindex(d).values*(252/365)**.5; bv=pd.Series(btc_vol(M)[::4],M.days).reindex(d).values; av=np.sqrt((ws*bv)**2+(g_*gv)**2)
    for h in (1,5,20):
        L=lossin(m,h); y=(L<=np.log(.95)).astype(float); t=np.isfinite(L)&(d>="2021-01-01")&(av>0); k=np.log(.05/(av*h**.5)); q=Q[np.isfinite(Q[f"L{h}"])&(Q.t<"2021-01-01")]; kq=np.log(.05/(q.w*q.ew*h**.5)).values; f=logit(np.c_[kq,kq**2],(q[f"L{h}"].values<=np.log(.95)).astype(float))(np.c_[k,k**2][t]); fv=pd.qcut(f,5,labels=False,duplicates="drop"); v=y[t]; sp=int((np.diff(np.r_[0,v])>0).sum()); O[f"MINT {h}d"]=dict(days=int(t.sum()),bad_days=int(v.sum()),spells=sp,rate=float(v.mean()),auc_size_x_swing=float(auc(f,v)) if v.sum()>0 else None,said=[float(f[fv==j].mean()) for j in range(5)],got=[float(v[fv==j].mean()) for j in range(5)]); print("MINT",h,clean(O[f"MINT {h}d"]))
    # planted / none
    rg=np.random.default_rng(6); q=Q[np.isfinite(Q.L5)].copy(); q["L5"]=np.where(rg.random(len(q))<1/(1+np.exp(4.-1.0*np.nan_to_num((q.ratio-q.ratio.mean()).values)/np.nanstd(q.ratio)-1.5*(-np.log(.05/(q.w*q.ew*5**.5))))),-.1,0.); g=wf(q,5); O["planted"]=score(g,200)["all"]; O["planted, range only"]=score(g,200)["base + range"]; print("planted range only",clean(O["planted, range only"])); print("planted",clean(O["planted"])); q["ratio"]=np.random.default_rng(1).permutation(q.ratio.values); g=wf(q,5); O["ratio shuffled"]=score(g,200)["base + range"]; print("none",clean(O["ratio shuffled"]))
    save("c",O)
