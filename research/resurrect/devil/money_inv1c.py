"""inv1: off-by-one in the 2012-18 book, and the exposure cap in 2019-25."""
import money_inv1b as B, io
from money_inv1b import *
O={}; tb=None
def shifted(s,fn=lambda s:np.clip(1+.5*s,0,2)):
    m=np.ones(len(days))
    for t0,t1,x in zip(tr.t0,tr.t1,s): m[(days>t0)&(days<=t1)]=fn(x)
    return m
for nm,mm in (('sizes start on the entry decision (right)',mu(s)),('sizes start one day after entry (their path + book)',shifted(s))):
    full=book(np.ones(len(days))); a_=full!=0; av=mm[K][a_].mean(); x=book(mm); t=book(np.full(len(days),av)); O[nm]=[round(float(av),3),eq(t,x),sh(x),sh(t)]
# 2019-25 cap
b=best['2019-01-01':]; ix=b.index; X=pd.read_parquet(I+'own_btc.parquet'); G=pd.read_parquet(I+'own_gold.parquet')
def path(X,fn): 
    m=pd.Series(1.,ix)
    for q in X.itertuples(): m[(ix>q.t0)&(ix<=q.t1)]=fn(q.s)
    return m
f=lambda s:np.clip(1+.5*s,0,2); m,g=path(X,f),path(G,f); e=(sz.shift(1)).reindex(ix); a_=b.btc!=0
O['implied exposure check: link of btc part with exposure x price move']=round(float(np.corrcoef(b.btc[a_],(e*r.reindex(ix))[a_])[0,1]),3)
O['slope']=round(float(np.polyfit((e*r.reindex(ix))[a_],b.btc[a_],1)[0]),2)
O['days Bitcoin half above its .85 cap, of active; highest']=[int(((m*e>.851)&a_).sum()),int(a_.sum()),round(float((m*e)[a_].max()),2)]
def acc(m,g): return b.best+.5*b.btc*(m-1)+.5*b.gold*(g-1)-.25*.001*m.diff().abs().fillna(0)*a_-.25*.0005*g.diff().abs().fillna(0)*(b.gold!=0)
mc=np.minimum(m,(.85/e).clip(lower=1)); one=pd.Series(1.,ix); tw=lambda m,g:acc(one*m[a_].mean(),one*g[b.gold!=0].mean())
O['cap kept: against MINT, against twin']=[eq(b.best,acc(mc,g)),eq(tw(mc,g),acc(mc,g))]
dd=lambda x:round(100*float(((1+x).cumprod()/(1+x).cumprod().cummax()-1).min()),1); O['worst fall MINT, sized, sized capped, sized at equal risk']=[dd(b.best),dd(acc(m,g)),dd(acc(mc,g)),dd(acc(m,g)*b.best.std()/acc(m,g).std())]
O['overnight -40% on the highest exposure, share of account']=round(float(-.4*.5*(m*e)[a_].max()),3)
cs=(.25*.001*m.diff().abs().fillna(0)*a_).sum()/6.5*100; O['resize cost charged, points a year']=round(float(cs),3)
ce=(.5*.001*(m.diff().abs().fillna(0)*e)*a_).sum()/6.5*100; O['same at true exposure']=round(float(ce),3)
# shuffled over trades
A=acc(m,g); sg=b.best.std(); base=36500*(A*sg/A.std()-b.best).mean(); z=[]
for _ in range(500): Y=X.copy(); Y['s']=rng.permutation(X.s.values); q=acc(path(Y,f),g); z.append(36500*(q*sg/q.std()-b.best).mean())
O['2019-25 gain, shuffled mean, sd, share as good']=[round(float(base),2),round(float(np.mean(z)),2),round(float(np.std(z)),2),round(float((np.array(z)>=base).mean()),2)]
print('=====');print(json.dumps(O,indent=0))
