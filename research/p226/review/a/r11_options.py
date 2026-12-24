"""Monthly covered pair (MI1-D1, MI1-D2) and one-day covered pair (DEAR-OPTIONS), own build from saved trades."""
import warnings; warnings.filterwarnings("ignore")
from own import *
from scipy.stats import norm
V=f"{RAW}/volopt"
def bsm(F,K,T,s,cp):
    sd=max(s,1e-4)*np.sqrt(max(T,1e-9)); d=np.log(F/K)/sd+sd/2; w=1 if cp=="C" else -1; return w*(F*norm.cdf(w*d)-K*norm.cdf(w*(d-sd))), w*norm.cdf(w*d), F*norm.pdf(d)*np.sqrt(max(T,1e-9))/100
def iv(p,F,K,T,cp):
    a,b=.02,6.
    if not bsm(F,K,T,a,cp)[0]<p<bsm(F,K,T,b,cp)[0]: return np.nan
    for _ in range(45):
        m=(a+b)/2
        if bsm(F,K,T,m,cp)[0]<p: a=m
        else: b=m
    return (a+b)/2
def spot(A): return pd.read_pickle(f"{V}/h_{A}.pkl").c
VP={"BTC":(.12,.25),"ETH":(.28,.30)}; fee=lambda p:min(.0003,.125*p)
def months(A,cost="measured",cm=1.,mark=True):
    atm=pd.read_csv(f"{V}/skew_{A}.csv",index_col=0,parse_dates=True).atm.dropna(); h=spot(A); Z=pd.read_csv(f"{V}/mi1/{A}_delivery.csv",index_col=0,parse_dates=True).delivery_price; m=pd.read_parquet(f"{V}/mi1/{A}_monthly.parquet"); q=m.name.str.split("-",expand=True); m["K"]=q[2].astype(float); m["cp"]=q[3]; m["ex"]=pd.to_datetime(q[1],format="%d%b%y")+pd.Timedelta(hours=8); m["u"]=pd.to_datetime(m.t,unit="ms")+pd.Timedelta(hours=1); out=[]; day={}
    for e,g in m.groupby("key"):
        if e<"2018-03-30": continue
        t0=pd.Timestamp(e)+D; ex=g.ex.iloc[0]; T=(ex-t0)/(365*D); E=ex.normalize(); s0=h.get(t0); assert g.u.max()<=t0
        if s0 is None or E not in Z.index: continue
        g=g[g.ex>g.u]; g["iv"]=[iv(c*h[u],h[u],K,(ex-u)/(365*D),cp) for c,u,K,cp in zip(g.c,g.u,g.K,g.cp)]; g=g.dropna(subset=["iv"])
        def med(x): x=x.sort_values("iv"); c=x.v.cumsum().values; return x.iv.values[np.searchsorted(c,c[-1]/2)]
        t=g.groupby(["K","cp"]).apply(med).unstack().reindex(columns=["C","P"]); a=t.dropna(); a=a[np.abs(np.log(a.index.values/s0))<.05]
        if not len(a): continue
        K=a.index[np.abs(np.log(a.index.values/s0)).argmin()]; v=(a.C[K]+a.P[K])/2; st=bsm(s0,K,T,a.C[K],"C")[0]+bsm(s0,K,T,a.P[K],"P")[0]; F=s0+(bsm(s0,K,T,a.C[K],"C")[0]-bsm(s0,K,T,a.P[K],"P")[0]-(s0-K))   # put-call parity forward
        legs=[(K,"C",-1,v,0),(K,"P",-1,v,0)]; bad=False
        for cp,sg in (("C",1),("P",-1)):
            x=t[cp].dropna(); dist=(x.index.values-s0)*sg; k=dist>=.6*st
            if not k.any(): bad=True; break
            j=np.flatnonzero(k)[np.abs(dist[k]-2*st).argmin()]; legs.append((x.index[j],cp,1,x.iloc[j],1))
        if bad: continue
        sp=VP[A] if cost=="measured" else ((.5,1.) if e>="2022" else (1.,2.)); c0=0; prem=0
        for k,cp,n,s,w in legs: p,_,vg=bsm(F,k,T,s,cp); c0+=cm*(sp[w]*vg+s0*fee(p/s0)); prem+=n*p
        ts=pd.date_range(t0,ex,freq="D"); pos=hp=0.; last=0.; prev=s0
        for x in ts:
            s=h[x]; tau=(ex-x)/(365*D); f=s*(1+(F/s0-1)*tau/T); hp+=pos*(s-prev); mk=min(3,atm[x]/v) if mark and x in atm.index and tau>5/365 else 1.; val=sum(n*bsm(f,k,tau,y*mk,cp)[0] for k,cp,n,y,_ in legs)-prem-c0+hp
            new=-sum(n*bsm(f,k,tau,y,cp)[1] for k,cp,n,y,_ in legs); hc=cm*.0005*abs(new-pos)*s; hp-=hc; pos=new; prev=s
            if x>t0: day[x-D]=day.get(x-D,0)+(val-last)/s0; last=val          # result of the 24 hours that END at x, dated by the day they lie in
            else: last=0.
        S=Z[E]; hp+=pos*(S-prev)-cm*.0005*abs(pos)*S; pay=sum(n*max((S-k) if cp=="C" else (k-S),0) for k,cp,n,_,_ in legs); dl=sum(min(.00015*S,.125*max((S-k) if cp=="C" else (k-S),0)) for k,cp,n,_,_ in legs)*cm; tot=pay-prem-c0+hp-dl; day[E]=day.get(E,0)+(tot-last)/s0; out.append((e,E,v,tot/s0))
    s=pd.Series(day).sort_index().reindex(pd.date_range(min(day),END-D)).fillna(0); return pd.DataFrame(out,columns="entry end iv pnl".split()), s
def har(A):
    if A=="BTC": d=pd.read_csv("/home/user/wt/ll06yn/research/timemachine/data/store/y_btc.csv.gz"); d=d[d.t<"2025-07-01"]; d=d.set_index(pd.to_datetime(d.t.str[:10]))[["high","low","close"]].astype(float)
    else: r=json.load(open(f"{RAW}/k5/y_ETH-USD.json"))["chart"]["result"][0]; q=r["indicators"]["quote"][0]; d=pd.DataFrame({k:q[k] for k in("high","low","close")},pd.to_datetime(r["timestamp"],unit="s").normalize())
    d=d[(d.index<END)&~d.index.duplicated()].dropna(); r=np.log(d.close).diff().abs(); x=np.log(d.high/d.low)/(4*np.log(2))**.5; X=np.c_[np.ones(len(d)),x,x.rolling(5).mean(),x.rolling(22).mean()]; y=r.rolling(21).mean().shift(-21).values; f=np.full(len(d),np.nan); ok=np.isfinite(X).all(1)&np.isfinite(y)
    for t in range(300,len(d)):
        if (t-300)%5==0: tr=np.flatnonzero(ok[:t-20]); b=np.linalg.lstsq(X[tr],y[tr],rcond=None)[0]
        f[t]=X[t]@b
    return pd.Series(f,d.index)*(np.pi/2*365)**.5
for A in ("BTC","ETH"):
    for c,cm in (("measured",1.),("measured",2.),("old guess (.5-1 / 1-2 points)",1.)):
        R,s=months(A,c if c=="measured" else "old",cm); era={k:round(100*R.pnl[(R.entry>=a)&(R.entry<z)].mean(),2) for k,a,z in (("18-20","2018","2021"),("21-22","2021","2023"),("23-25","2023","2026"))}; m,n,w=stream(s); v=show(f"{'MI1-D1' if A=='BTC' else 'ETH always'} {c} x{cm:g}",m,n); print("    cycles %d mean %.2f%% (%.2f)"%(len(R),100*R.pnl.mean(),100*R.pnl.std()/len(R)**.5),era,"money",round(w.mean(),2))
        if c=="measured" and cm==1: 
            f=har(A); fe=f.reindex(pd.to_datetime(R.entry)-D).values; keep=fe<=R.iv.values; ok=np.isfinite(fe); q=s.copy()
            for e,z,k in zip(R.entry,R.end,keep&ok):
                if not k: q[pd.Timestamp(e)+D:z]=0
            q=q[pd.Timestamp(R.entry[ok].iloc[0])+D:]; print("    forecast rule: kept",int((keep&ok).sum()),"mean kept %.2f%%, left out %.2f%%"%(100*R.pnl[keep&ok].mean(),100*R.pnl[~keep&ok].mean()),"kept from 2023:",int((keep&ok&(R.entry>="2023")).sum())); m,n,w=stream(q); show(f"{'MI1-D2' if A=='ETH' else 'BTC with the rule'}",m,n); d=n-m; print("    added by year",(100*d.groupby(d.index.year).sum()).round(1).to_dict(),"days with a position share",round(float((q!=0).mean()),2)); w0=w[(q.reindex(w.index)!=0)]; print("    weight while in: avg %.2f max %.2f, at the cap %.0f%%"%(w0.mean(),w0.max(),100*(w0>1.99).mean()))
