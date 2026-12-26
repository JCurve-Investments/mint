# Own book for P6 from the words, on the 116 new funds; attacks on dating, delay, dividends, stale prices, spread
import re,os,json,sys,numpy as np,pandas as pd
Y="/home/user/w/data/r3/principle/y/"; src=open("/home/user/w/r/research/grand3/principle/code/p6.py").read()
EQ=re.search(r'"EQ":"(.*?)"',src).group(1).split(); MU=re.search(r'"MU":"(.*?)"',src).group(1).split(); ALL=open("/home/user/w/r/research/grand3/principle/code/ylist2.txt").read().split()
G={**{f:"bo" for f in ALL},**{f:"mu" for f in MU},**{f:"eq" for f in EQ}}
rd=lambda f:pd.read_csv(Y+f+".csv",parse_dates=["date"]).drop_duplicates("date").set_index("date")
P,N={},{}
for f in G:
    for n in ("X"+f+"X","X"+f):
        if os.path.exists(Y+f+".csv") and os.path.exists(Y+n+".csv") and (n!="X"+f or len(f)==4):
            a,b=rd(f),rd(n)
            if len(a.index.intersection(b.index))>=700: P[f],N[f]=a,b
            break
F=sorted(P); fr=lambda d,c:pd.DataFrame({f:d[f][c] for f in F}); px,adj,vol,dv,hi,lo=(fr(P,c) for c in ("close","adj","volume","div","high","low")); nav=fr(N,"close").reindex(px.index); navdiv=fr(N,"div").reindex(px.index); ix=px.index; g=np.array([G[f] for f in F])
spy=rd("SPY").adj.pct_change().reindex(ix); mub=rd("MUB").adj.pct_change().reindex(ix); hyg=rd("HYG").adj.pct_change().reindex(ix)
tot_adj=adj.pct_change(fill_method=None); tot_own=(px+dv)/px.shift()-1; clean=lambda r:r.where(r.abs()<.5)
wk=pd.Series(np.arange(len(ix)),ix).groupby(ix.to_period("W-FRI")).last().to_numpy()
def score(gap,win=252,mi=150): gap=gap.where((gap>-.6)&(gap<1)); r=gap.rolling(win,min_periods=mi); return ((gap-r.mean())/r.std()).to_numpy()
def book(Z,R,delay=1,cost=.001,sel=None,weekly_skip=0,costmat=None):
    """weekly list at the last close of the week, traded at the close `delay` sessions later; return of the held funds less the mean of the funds of the same group with a score"""
    n=len(ix); R=np.nan_to_num(R.to_numpy()); W=np.zeros((n,len(F))); B=np.zeros_like(W); on=np.zeros(len(F),bool)
    for k,i in enumerate(wk):
        z=Z[i]; on=np.isfinite(z)&((z<=-1)|(on&(z<0))); live=[x for x in ("mu","bo","eq") if (np.isfinite(z)&(g==x)).sum()>=5]; s=i+delay
        if s+1>=n: break
        w=np.zeros(len(F)); b=np.zeros(len(F))
        for x in live:
            h=on&(g==x); a=np.isfinite(z)&(g==x)
            if h.any(): u=1/len(live)/max(5,h.sum()); w[h]=u; b[a]=u*h.sum()/a.sum()
        W[s+1:]=w; B[s+1:]=b
    t=np.abs(np.diff(W,axis=0,prepend=0)); c=(t*(cost if costmat is None else costmat)).sum(1); x=pd.Series(((W-B)*R).sum(1)-c,ix)["1999":]; return x,W
def st(x):
    x=x.dropna()*100; k=[b.mean()*252 for b in np.array_split(x.to_numpy(),max(2,len(x)//126))]; return [round(float(x.mean()*252),2),round(float(np.std(k,ddof=1)/len(k)**.5),2)]
O={}; Z=score(px/nav-1); RA=clean(tot_adj); RO=clean(tot_own); O["funds"]=len(F)
m,W=book(Z,RA); O["my book, net .1"]=st(m); O["since 2016"]=st(m["2016":]); O["net .2"]=st(book(Z,RA,cost=.002)[0]); O["own dividends instead of Yahoo's adjusted price"]=st(book(Z,RO)[0]); O["price only, no dividends"]=st(book(Z,clean(px.pct_change(fill_method=None)))[0])
for d in (0,2,3,6,11): O[f"trade {d} sessions after the list"]=[st(book(Z,RA,delay=d)[0]),st(book(Z,RA,delay=d)[0]["2016":])]
# is the asset value dated right? correlation of the fund's asset value return with the market, same day and neighbours
nr=clean(nav.pct_change(fill_method=None)); D={}
for f,x in zip(F,g):
    M=spy if x=="eq" else (hyg if x=="bo" else mub); D[f]=[x]+[round(float(nr[f]["2010":].corr(M.shift(k)["2010":])),2) for k in (-1,0,1)]
D=pd.DataFrame(D,index=["g","market a day later","same day","market a day earlier"]).T; O["asset value return against market: day later / same / earlier, mean by group"]={k:[round(float(v),2) for v in a.iloc[:,1:].astype(float).mean()] for k,a in D.groupby("g")}
O["funds whose value follows the market of the day before more than the same day"]=[f for f in F if D.loc[f].iloc[3]>D.loc[f].iloc[2]]; O["funds whose value knows tomorrow (day later the largest)"]=[f for f in F if D.loc[f].iloc[1]>max(D.loc[f].iloc[2],.0) and D.loc[f].iloc[1]>.15]
navlate=nav.shift(1); O["asset value one session old in the score"]=st(book(score(px/navlate-1),RA)[0]); O["asset value of the week before (5 old)"]=st(book(score(px/nav.shift(5)-1),RA)[0])
stale=(vol.fillna(0)<=0); O["share of fund days without trade"]=round(float(stale[px.notna()].sum().sum()/px.notna().sum().sum()),4)
dvol=(px*vol).rolling(60).median().shift(); O["funds only on days with over $500,000 traded a day"]=st(book(np.where(dvol>5e5,Z,np.nan),RA)[0]["2005":]); 
hl=((hi-lo)/px).rolling(20).median(); half=(np.maximum(.005/px,.0005)).fillna(.001).to_numpy(); O["pay half a cent or .05% a side"]=st(book(Z,RA,costmat=half)[0]); O["pay two cents a side"]=st(book(Z,RA,costmat=(.02/px).fillna(.002).to_numpy())[0]); O["same since 2016"]=st(book(Z,RA,costmat=(.02/px).fillna(.002).to_numpy())[0]["2016":])
# gap or only price? the same rule on the fund's own price against its 252-day mean, group mean taken off
rel=np.log(adj).sub(np.log(adj).T.groupby(g).transform("mean").T); 
O["rule on relative price alone, no asset value"]=st(book(score((np.exp(rel-rel.rolling(252,min_periods=150).mean())-1)),RA)[0])
bd=m.sort_values(); O["without best 5 / 20 / 60 days"]=[st(m.drop(bd.index[-k:]))[0] for k in (5,20,60)]; O["without 2008-09, March-June 2020"]=st(m[~((m.index.year==2008)|(m.index.year==2009)|((m.index>="2020-03")&(m.index<"2020-07")))])
# benchmark that a holder could buy: long book less exchange fund of the group, no short: is the book better than plain funds?
inv=pd.Series(W.sum(1),ix); O["money invested, mean"]=round(float(inv["1999":].mean()),2)
et={"mu":mub,"bo":hyg,"eq":spy}; hedge=sum(pd.Series(W[:,g==x].sum(1),ix)*et[x] for x in et); L=pd.Series((W*np.nan_to_num(RA.to_numpy())).sum(1)-np.abs(np.diff(W,axis=0,prepend=0)).sum(1)*.001,ix); al=(L-hedge)["2008":]; O["cheap funds less MUB, HYG, SPY one for one since 2008"]=st(al); c=(1+al).cumprod(); O["  its fall"]=round(float((c/c.cummax()-1).min()*100),1); O["  since 2016"]=st(al["2016":]); O["  without 2009"]=st(al[al.index.year!=2009])
bench=pd.Series(sum((np.nan_to_num(RA.to_numpy())[:,g==x]*np.isfinite(Z[:,g==x])).sum(1)/np.maximum(1,np.isfinite(Z[:,g==x]).sum(1))*W[:,g==x].sum(1) for x in et),ix); O["the group mean itself less the same exchange funds since 2008"]=st((bench-hedge)["2008":])
O["funds listed at start, by year: with score"]={str(y):int(np.isfinite(Z[ix.searchsorted(pd.Timestamp(f'{y}-06-30'))-1]).sum()) for y in (1999,2004,2008,2012,2016,2020,2025)}
json.dump(O,open("../out/p6_review.json","w"),indent=1,default=str); [print(k,":",v) for k,v in O.items()]
