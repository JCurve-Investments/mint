from d6_engine import *
d,P=run(Zf,S,m); print("risk by year",{yr:round(d[Y==yr].std()/m[Y==yr].std(),2) for y_ in [0] for yr in range(2019,2026)},"gain by year",{yr:round(eq((m+d)[Y==yr],m[Y==yr]),1) for yr in range(2019,2026)})
j=C.index("SWITCH"); z=Zf[:,j]; print("SWITCH: share of days active by year",{int(y):round(float((np.abs(z[Y==y])>1e-9).mean()),2) for y in np.unique(Y)},"risk",{int(y):round(z[Y==y].std()/m[Y==y].std(),2) for y in np.unique(Y)})
S2=S.copy()
for q in range(len(C)):      # an idea counts only once it has been active on 250 days
    a=np.cumsum(np.abs(Zf[:,q])>1e-9); S2[:,q]&=a>=250
def capd(d,cap):       # running limit: added risk of the last 60 days (known two days before) at most cap
    s=pd.Series(d); v=s.rolling(60,min_periods=20).std().shift(2); u=pd.Series(m).rolling(365,min_periods=60).std().shift(2); return (s*(cap*u/v).clip(upper=1).fillna(1)).values
for nm,k in {"as registered":{},"cap .1":dict(cap=.1),"cap .1, t 2, prior .5":dict(cap=.1,tmin=2.,prior=.5)}.items():
    for a,SS in (("all",S),("without SWITCH",None),("active 250 days",S2)):
        if SS is None: SS=S.copy(); SS[:,j]=False
        e,_=run(Zf,SS,m,**k); print(f"{nm:24s}{a:18s} {score(e):+.2f} ({boot((m+e)[t],m[t],B=800):.2f}) risk {e[t].std()/m[t].std():.2f} raw {36500*e[t].mean():+.2f}",end=" | "); h=capd(e,k.get('cap',.3)); print(f"with running limit {score(h):+.2f} ({boot((m+h)[t],m[t],B=800):.2f}) risk {h[t].std()/m[t].std():.2f} raw {36500*h[t].mean():+.2f}",flush=True)
Z0=Zf.copy()
for q in range(len(C)): i=S[:,q]; be=np.cov(Zf[i,q],m[i])[0,1]/m[i].var(); Z0[i,q]-=Zf[i,q].mean()-be*m[i].mean()
g=np.random.default_rng(5); SS=S.copy(); SS[:,j]=False; o=[]; base,_=run(Zf,SS,m); 
for _ in range(120):
    k=(g.integers(0,n-91,n//91+1)[:,None]+np.arange(91)).ravel()[:n]; y=m[k]; q=SS&SS[k]; e,_=run(np.where(q,Z0[k],0.),q,y); o.append(score(e,y))
print("without SWITCH: no skill mean %.2f spread %.2f, share at or below ours %.2f"%(np.mean(o),np.std(o),np.mean(np.array(o)<=score(base))))
print(np.corrcoef(Zf[np.asarray(ix>='2020-07-01')][:,[C.index('FUND-MOMENTUM'),C.index('CARRY-K1K4')]].T)[0,1])
