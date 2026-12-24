from mine import *; s=rawbtc(); W,V=btcbooks(s); G=goldbook(rawgold()); p=s.values
E=json.load(open("/home/user/mint/research/dd/phase1/episodes.json"))["episodes"]
print("== 1 causes over the five worst / other falls")
K=["Bitcoin false starts","Bitcoin trends that failed later","Bitcoin winners giving back","Trading costs"]
for nm,e in(("five worst",E[:5]),("worst",E[:1]),("other 14",E[5:]),("all",E)): print(nm,{k:round(sum(x["split"][k] for x in e),1) for k in K},"total",round(sum(sum(x["split"].values()) for x in e),1))
# own split from my books, true labels by several cutoffs, windows from my own series
r6=np.diff(p)/p[:-1]; days=s.index[:-1].normalize(); win=np.zeros(len(r6),bool); w5=win.copy()
for i,e in enumerate(E):
    k=(days>=e["start"])&(days<=e["bottom"]); win|=k
    if i<5: w5|=k
for cut in(5,10,20,40):
    acc={}; giv=under=0.; 
    for h in range(4):
        w=W.iloc[:,h].values; on=w>0; st_=np.flatnonzero(on&~np.r_[False,on[:-1]]); en=np.r_[np.flatnonzero(~on&np.r_[False,on[:-1]]),len(w)][:len(st_)]
        for a,b in zip(st_,en):
            x=.125*100*w[a:b]*r6[a:b]; tot=x.sum(); c=np.cumsum(x); pk=np.maximum(np.maximum.accumulate(c),0); before=np.r_[0,c[:-1]]; k="winner" if tot>0 else "false" if (b-a)/4<=cut else "failed"
            for n,m in(("all",win[a:b]),("five",w5[a:b])): acc[(n,k)]=acc.get((n,k),0)+x[m].sum()
            if k=="winner" and cut==10:
                m=win[a:b]; giv+=x[m&(before>0)].sum(); under+=x[m&(before<=0)].sum()
    print("cutoff days",cut,{k:round(v,1) for k,v in sorted(acc.items())}, ("winner loss while trade was ahead %.1f, while not ahead %.1f"%(giv,under)) if cut==10 else "")
# hindsight labels seen from the bottom of each fall: was the trade ahead at that moment?
print("== 2 prevent rules, own dollar account")
b0=sim(s,W,V,G,goldlate=1); D=np.zeros(len(b0),bool)
for e in E: D|=(b0.index>=e["start"])&(b0.index<=e["bottom"])
def books2(fsig):
    O=[]
    for h in(0,6,12,18):
        q=s[s.index.hour==h]; q=q[q.index<END]; v=ew(q.pct_change().values); sg=(q>q.shift(30)).values&fsig(h,q,v,(q>q.shift(30)).values); O.append(pd.Series(onebook(q.values,sg,np.minimum(.4/(v*365**.5),1)),q.index))
    return pd.concat([w.reindex(s.index[:-1]).ffill().fillna(0) for w in O],axis=1)
def wait(h,q,v,sg):
    o=[];k=0
    for x in sg: k=k+1 if x else 0; o.append(k>10)
    return np.array(o)
hi=s.rolling(120,min_periods=1).max()
def trail(h,q,v,sg): return q.values>hi.reindex(q.index).values*(1-3*np.nan_to_num(v,nan=.04))
for n,f in(("wait 10 days",wait),("3 vol below 30-day high",trail)): x=sim(s,books2(f),V,G,goldlate=1); d=100*(x-b0); print(n,"saved",round(d[D].sum(),1),"lost",round(d[~D].sum(),1),"a year",round(d.sum()/len(d)*365,2),st(x),gain(x,b0))
print("days in falls",D.mean())
print("== 3 LONGSTATE")
for gl in(1,0):
    b=sim(s,W,V,G,goldlate=gl); WL,_=btcbooks(s,state()); L=sim(s,WL,V,G,goldlate=gl); L.to_frame("r").to_parquet(f"long_{gl}.parquet"); c=cash(b.index).values; print("goldlate",gl,"MINT",st(b),"LONG",st(L),"L91",gain(L,b),"L365",gain(L,b,L=365)); print("  from 2020",st(b["2020":]),st(L["2020":]))
    k=root(lambda k:cagr(resize(L.values,c,k)),cagr(b)); print("  fall at MINT's return",100*mdd(resize(L.values,c,k)),k)
b=b0; L=pd.read_parquet("long_1.parquet").r; c=cash(b.index).values; S=W.index>=S0; m=WL.mean(axis=1)[S].mean()/W.mean(axis=1)[S].mean(); T=sim(s,W*m,V,G,goldlate=1); print("share of holding kept",round(m,3),"twin same average",st(T),"LONG v twin",gain(L,T)); k=np.std(L)/np.std(b); print("MINT resized to LONG vol",k,100*mdd(resize(b.values,c,k)),"LONG",100*mdd(L))
for q in(2.,3.): x=sim(s,WL,V,G,goldlate=1,mult=q); y=sim(s,W,V,G,goldlate=1,mult=q); print("cost x",q,gain(x,y))
l1=lambda w: w.shift(1).fillna(0); print("6h late",gain(sim(s,l1(WL),V,G,goldlate=1),sim(s,l1(W),V,G,goldlate=1)))
tn=lambda w: w.mean(axis=1).diff().abs().sum()*.5/9.95; print("turnover",tn(W),tn(WL))
for n in(50,75,100,125,150,175,200,225,250,300,365): X,_=btcbooks(s,state(n)); x=sim(s,X,V,G,goldlate=1); g=gain(x,b,B=400); print("  days",n,st(x),g["gain"],g["p"],g["falls"][0])
for lo in(0.,.25,.75): X,_=btcbooks(s,state(200,lo)); x=sim(s,X,V,G,goldlate=1); g=gain(x,b,B=400); print("  low",lo,st(x),g["gain"],g["p"])
for y in range(2016,2026): i=(b.index.year!=y); print("  without",y,{k:v for k,v in gain(L[i],b[i],B=400,c=c[i]).items() if k in("gain","p","point")},"that year MINT %.1f LONG %.1f"%(100*np.expm1(np.log1p(b[~i]).sum()),100*np.expm1(np.log1p(L[~i]).sum())))
i=~b.index.year.isin([2018,2022]); print("  without both",gain(L[i],b[i],c=c[i]))
for n,a,z in(("Feb-Jun 2019","2019-02-01","2019-06-26"),("Apr-Jul 2020","2020-04-01","2020-07-31"),("Jan-Mar 2023","2023-01-01","2023-03-31"),("Jul-Dec 2021","2021-07-20","2021-11-09"),("Oct-Dec 2015","2015-10-01","2015-12-31"),("Sep-Nov 2024","2024-08-15","2024-11-30")): print("  rebound",n,"MINT %.1f LONG %.1f"%tuple(100*np.expm1(np.log1p(x[a:z]).sum()) for x in(b,L)))
def under(x): e=(1+x).cumprod(); u=(e<e.cummax()); g=(~u).cumsum(); z=u.groupby(g).sum(); k=z.idxmax(); d=u[g==k]; return int(z.max()),str(d.index[1])[:10],str(d.index[-1])[:10]
print("under water",under(b),under(L)); mo=lambda x: x.groupby(x.index.to_period("M")).sum(); t=mo(b).nlargest(10).index; print("best 10 months MINT %.1f LONG %.1f"%(100*mo(b)[t].sum(),100*mo(L)[t].sum()))
# biggest trades
R=[]
for h in range(4):
    w=W.iloc[:,h].values; wl=WL.iloc[:,h].values; on=w>0; a_=np.flatnonzero(on&~np.r_[False,on[:-1]]); en=np.r_[np.flatnonzero(~on&np.r_[False,on[:-1]]),len(w)][:len(a_)]
    R+=[(12.5*(w[a:z]*r6[a:z]).sum(),12.5*(wl[a:z]*r6[a:z]).sum(),str(s.index[a])[:10]) for a,z in zip(a_,en) if s.index[a]>=S0]
R.sort(reverse=True); print("top 20 trades MINT %.1f LONG %.1f"%tuple(sum(x[i] for x in R[:20]) for i in(0,1)),"top 40 %.1f %.1f"%tuple(sum(x[i] for x in R[:40]) for i in(0,1)),"rest %.1f %.1f"%tuple(sum(x[i] for x in R[40:]) for i in(0,1)))
# early Bitcoin and coins, own daily books
def daily(q,rule=None): v=ew(q.pct_change().values); w=onebook(q.values,(q>q.shift(30)).values,np.minimum(.4/(v*365**.5),1),None if rule is None else rule(q)); r=q.pct_change().fillna(0).values; w=pd.Series(w,q.index); return w.shift(1).fillna(0)*r-w.diff().abs().fillna(0)*.0015
cm=pd.read_parquet("/tmp/e8/raw/early/cm.parquet"); x=cm[cm.asset=="btc"]; x=pd.Series(x.PriceUSD.astype(float).values,pd.to_datetime(x.time.values)).dropna().sort_index()["2010-08":"2015-09-30"]; A,Q=daily(x,state())["2011-03":],daily(x)["2011-03":]; Z=np.zeros(len(Q)); print("early Bitcoin",st(Q),st(A),gain(A,Q,c=Z))
for n in(100,150,300): print("  early",n,gain(daily(x,state(n))["2011-03":],Q,c=Z)["gain"])
C=pd.read_parquet("/tmp/e8/raw/trend/coins_daily.parquet"); o={}
for k in C: q=C[k].dropna(); a,z=daily(q,state()),daily(q); o[k]=gain(a,z,B=300,c=np.zeros(len(z)))["gain"]
print("coins",o,np.mean(list(o.values())))
