"""Remedy g: spot fund + short-futures fund. No contracts, no margin calls."""
from real import *; from d_util import get,bill; import json
def futret(p):
    F,S,dte=p.F.values,p.S.values,p.dte.values; d=np.r_[0,np.diff(p.index.values).astype("timedelta64[D]").astype(int)]; r=np.zeros(len(p))
    for t in range(1,len(p)):
        a=t-1; r[t]=S[t]/S[a]-1-(F[t]/S[t]-1)*d[t]/max(dte[t],1) if dte[a]==0 else (S[t] if dte[t]==0 else F[t])/F[a]-1
    return pd.Series(r,p.index)
def go(p,want,money,short,lev=1.,k=1.,band=.05,fund=True,coin="BTC",now=False,least=1.):
    """short: daily return of the short fund on p's dates"""
    ix=p.index; S=p.S.values; fr=fund_ret(coin,ix) if fund else np.full(len(ix),np.nan); B=bill(ix).values; d=np.r_[0,np.diff(ix.values).astype("timedelta64[D]").astype(int)]; E=float(money); c=b=0.; ex=np.zeros(len(ix)); reset=0; w=lev/(1+lev); sh=short.values; cost_=0.; jan=T("2024-01-11"); yr=ix[0].year
    def cc(x,t): return 0. if x<1e-9 else k*(max(least,x*5e-4) if ix[t]>=jan or now else x*12e-4+5.)
    def cb(x): return 0. if x<1e-9 else k*max(least,x*5e-4)
    for t in range(1,len(ix)):
        E0=E; rc=fr[t]/fr[t-1]-1 if fr[t]==fr[t] and fr[t-1]==fr[t-1] and ix[t-1]>=jan else S[t]/S[t-1]-1-(.0025*d[t]/365 if ix[t-1]>=jan or now else 0.)
        g=c*rc+b*sh[t]+(E-c-b)*B[t]; c*=1+rc; b*=1+sh[t]; E+=g; on=want[t] if t<len(ix)-1 else 0; f=0.
        if on and c==0: f=cc(w*E,t)+cb((1-w)*E); c,b=w*E,(1-w)*E
        elif not on and c>0: f=cc(c,t)+cb(b); c=b=0.
        elif on and abs(c-lev*b)/E>band: f=cc(abs(c-w*E),t)+cb(abs(b-(1-w)*E)); c,b=w*E,(1-w)*E; reset+=1
        if ix[t]==jan and c>0 and not now: f+=k*c*14e-4
        E-=f; cost_+=f/E0; ex[t]=E/E0-1-B[t]
        if ix[t].year!=yr: q=money/E; c*=q; b*=q; E=float(money); yr=ix[t].year
    r=pd.Series(ex,ix); r.attrs=dict(resets=reset,cost_points_a_year=round(100*cost_/((ix[-1]-ix[0]).days/365.25),2),share_on=round(float(np.mean(want)),2)); return r
if __name__=="__main__":
    O={}; X={}; p=panel("BTC"); h=lag(signal(p)); fut=futret(p); B=bill(p.index); mod=-fut+B-.0095*np.r_[0,np.diff(p.index.values).astype("timedelta64[D]").astype(int)]/365
    bt=get("BITI").r.reindex(p.index); j=bt.index[bt.notna()][1:]; df=(bt-mod)[j]; y=(j[-1]-j[0]).days/365.25; O["fund against model"]=dict(points_a_year=round(100*float(df.sum())/y,2),se=round(100*float(df.std()*len(df)**.5)/y,2),daily_sd=round(100*float(df.std()),3),link=round(float(bt[j].corr(mod[j])),4),by_year={int(a):round(100*float(g.sum()),2) for a,g in df.groupby(df.index.year)}); print(O["fund against model"])
    ok=(p.index>=j[0])&bt.notna().values; pr=p[ok]; hr=h[ok].copy()
    for A in (10000,50000,250000):
        for n,k in (("",1.),(" cost x2",2.)):
            r=go(pr,hr,.4*A,bt[pr.index].fillna(0),k=k); X[f"{A}{n}"]=r; O[f"{A} real fund, from June 2022{n}"]=dict(all=stat(r),y2023=stat(r,"2023"),years={int(a):round(100*float(g.sum()),2) for a,g in r.groupby(r.index.year)})|r.attrs; print(A,n,O[f"{A} real fund, from June 2022{n}"])
            r=go(p,h,.4*A,mod,k=k); X[f"{A} model{n}"]=r; O[f"{A} model fund, from Dec 2017{n}"]=dict(all=stat(r),since2020=stat(r,"2020"),since2022=stat(r,"2022"),years={int(a):round(100*float(g.sum()),2) for a,g in r.groupby(r.index.year)})|r.attrs; print(A,"model",n,O[f"{A} model fund, from Dec 2017{n}"])
    ok2=(p.index<j[0])|bt.notna().values; pf,hf=p,h; mix=mod.where(p.index<j[0],bt)[ok2]; p,h=p[ok2],h[ok2]; mod=mod[ok2]; 
    for A in (10000,50000): r=go(p,h,.4*A,mix); X[f"{A} spliced"]=r; O[f"{A} model to June 2022, real after"]=dict(all=stat(r),since2020=stat(r,"2020"),since2022=stat(r,"2022"),since2023=stat(r,"2023"))|r.attrs; print(A,"spliced",O[f"{A} model to June 2022, real after"])
    bt=bt.reindex(p.index); s=get("SBIT").r.reindex(p.index); k_=(p.index>=s.dropna().index[1])&s.notna().values; r=go(p[k_],h[k_],4000,s[k_].fillna(0),lev=2.); r1=go(p[k_],h[k_],4000,bt[k_].fillna(0)); O["SBIT -2x since Apr 2024, $10,000"]=stat(r)|r.attrs; O["BITI same days"]=stat(r1); print(O["SBIT -2x since Apr 2024, $10,000"],stat(r1))
    e=panel("ETH"); q=get("SETH").r.reindex(e.index); k_=(e.index>=q.dropna().index[1])&q.notna().values; r=go(e[k_],lag(signal(e))[k_],4000,q[k_].fillna(0),coin="ETH"); O["ether SETH since Nov 2023, $10,000"]=stat(r)|r.attrs; print("ETH",O["ether SETH since Nov 2023, $10,000"])
    # entry marks shown whole, bands shown whole (exploratory)
    O["marks, $50k spliced (all, since 2022)"]={str(m):[*(stat(go(p,lag(signal(p,enter=m)),20000,mix),a)["extra"] for a in (None,"2022"))] for m in (.05,.075,.1,.125,.15)}; O["bands, $10k spliced"]={str(b):[*(stat(go(p,h,4000,mix,band=b),a)["extra"] for a in (None,"2022"))] for b in (.02,.05,.1,.15)}; print(O["marks, $50k spliced (all, since 2022)"],O["bands, $10k spliced"])
    O["today's costs, spliced"]={}
    for A in (5000,10000,20000,50000,250000):
        for nm,kw in {"band 5%":{}, "band 10%":dict(band=.1),"band 10%, no minimum":dict(band=.1,least=0.),"band 10%, cost x2":dict(band=.1,k=2.)}.items(): r=go(p,h,.4*A,mix,now=True,**kw); X[f"now {A} {nm}"]=r; O["today's costs, spliced"][f"{A} {nm}"]=dict(all=stat(r),since2022=stat(r,"2022"),since2023=stat(r,"2023"))|r.attrs; print("now",A,nm,O["today's costs, spliced"][f"{A} {nm}"])
    # skill-free copies
    rng=np.random.default_rng(3); O["skill-free"]={}
    fs={"A $250,000 micro":lambda w:sim(pf,w,100000,"BTC",("std","mic"),scale=True,settle=True),"A $50,000 nano":lambda w:sim(pf,w,20000,"BTC",("std","mic","nano"),scale=True,settle=True),"g $50,000, today's costs, band 10%":lambda w:go(p,w,20000,mix,now=True,band=.1)}
    for nm,f in fs.items():
        H=hf if nm[0]=='A' else h; n=len(H)
        z=[(lambda r:(stat(r)["extra"],stat(r,"2022")["extra"]))(f(np.roll(H,int(s)))) for s in rng.integers(40,n-40,200)]; z=np.array(z); me=f(H); O["skill-free"][nm]=dict(rule=stat(me)["extra"],rule2022=stat(me,"2022")["extra"],random_mean=round(z[:,0].mean(),2),random_95=round(np.quantile(z[:,0],.95),2),share_above=round(float((z[:,0]>=stat(me)["extra"]).mean()),3),random2022=round(z[:,1].mean(),2),always=[stat(f(np.ones(n,int)))["extra"],stat(f(np.ones(n,int)),"2022")["extra"]]); print(nm,O["skill-free"][nm])
    json.dump(O,open(OUT+"g.json","w"),indent=1,default=float); pd.to_pickle(X,RUN+"g.pkl")
