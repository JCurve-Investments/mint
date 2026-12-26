"""2012 to Feb 2018 exam of big-winner sizing, own code: clues, book and bootstrap."""
from money_inv1 import *
from scipy.stats import spearmanr, pearsonr
O={}; days=pd.date_range('2009-01-01','2025-06-30'); D=pd.Timedelta(days=1)
def fred(n,lag):
    a=pd.read_csv(I+n+'.csv',index_col=0,parse_dates=True).iloc[:,0]; a=pd.to_numeric(a,errors='coerce').dropna(); a=a[a.index<END]; a.index+=lag*D; return a[~a.index.duplicated(keep='last')].reindex(days.union(a.index)).ffill().reindex(days)
cm=pd.read_csv(R+'e1/inv1/cm.csv'); cm.index=pd.to_datetime(cm.time.str[:10]); cm=cm[cm.index<END]
p=cm.PriceUSD.astype(float).reindex(days); L=np.log(fred('WALCL',2)/1000-fred('WTREGEN',2)-fred('RRPONTSYD',1).fillna(0)); y2=fred('DGS2',1)
gr=lambda s:np.log(s.rolling(30,min_periods=20).mean()/s.rolling(365,min_periods=200).mean()).shift(2)
F=pd.DataFrame(dict(btc_mvrv=np.log(cm.CapMVRVCur.astype(float)).reindex(days).shift(2),own_mvrv=np.nan,addresses=gr(cm.AdrActCnt.astype(float).reindex(days)),hashrate=gr(cm.HashRate.astype(float).reindex(days)),easing=-(y2-y2.shift(182)),liquidity=L.diff(91)))
ref=pd.read_parquet(I+'own_btc.parquet'); chk=F.reindex(ref.t0); O['my clues against saved, largest gap']={c:round(float(np.nanmax(np.abs(chk[c].values-ref[c].values))),5) for c in CC if c!='own_mvrv'}
C=T[T.kind=='coin']; r=p.pct_change().fillna(0); v=np.sqrt((r**2).ewm(halflife=20,min_periods=40).mean()); on=((p>p.shift(30))&p.shift(30).notna()); sz=np.minimum(.4/365**.5/v,.85).fillna(0)
a,b='2012-01-01','2018-02-28'; o=on.astype(int); en=o.index[(o==1)&(o.shift(1)==0)]; ex=o.index[(o==0)&(o.shift(1)==1)]
tr=[(e,ex[ex>e][0]) for e in en if (ex>e).any()]; tr=pd.DataFrame(tr,columns=['t0','t1']); tr=tr[(tr.t0>=a)&(tr.t1<=b)].reset_index(drop=True)
K=(days>=a)&(days<=b)
def book(m,cost=.001,cap=1.7,band=.1,lag=1):
    w=np.minimum((on*sz).values*m,cap); h=np.zeros(len(w)); cur=0.; ov=on.values
    for i in range(1,len(w)):
        if abs(w[i]-cur)>band or ov[i]!=ov[i-1]: cur=w[i]
        h[i]=cur
    g=np.r_[np.zeros(lag),h[:-lag]]; return (g*r.values-np.abs(np.diff(g,append=g[-1]))*0-np.abs(np.r_[0,np.diff(h)])*cost)[K]
def mu(s,fn=lambda s:np.clip(1+.5*s,0,2)):
    m=np.ones(len(days)); 
    for t0,t1,x in zip(tr.t0,tr.t1,s): m[(days>=t0)&(days<t1)]=fn(x)
    return m
act=(on.values&K)
def run(s,**k):
    m=mu(s); tb=m[act].mean(); x=book(m,**k); t=book(np.full(len(days),tb),**k); full=book(np.ones(len(days)),**k)
    return dict(size=round(float(tb),2),vs_twin_at_twin_risk=eq(t,x),vs_twin_at_rule_risk=eq(t*full.std()/t.std(),x),sharpe=[sh(full),sh(t),sh(x)],rank=round(float(spearmanr(s,res)[0]),2))
Xt=F.reindex(tr.t0).reset_index(drop=True); res=np.array([np.log(p[x1]/p[x0])-.002 for x0,x1 in zip(tr.t0,tr.t1)])
f,w,raw=ridge(C,CC); s=f(Xt); Z=raw(Xt); O['trades']=len(tr); O['main']=run(s)
O['weights']=dict(zip(CC,w.round(4).tolist())); lo,hi=C[CC].min().values,C[CC].max().values; Xv=Xt.values.astype(float)
Q=C[C.t0>='2018'][CC]; O['clue z in 2012-18: mean, share beyond 3 sd, share outside 1-99% of training']={c:[round(float(np.nanmean(Z[:,i])),2),round(float(np.nanmean(np.abs(Z[:,i])>3)),2),round(float(np.nanmean((Xv[:,i]<C[c].quantile(.01))|(Xv[:,i]>C[c].quantile(.99)))),2)] for i,c in enumerate(CC) if c!='own_mvrv'}
O['score quantiles 2012-18']=np.quantile(s,[0,.1,.25,.5,.75,.9,1]).round(2).tolist(); O['share of trades at size 0, under .1']=[round(float((s<=-2).mean()),2),round(float((s<=-1.8).mean()),2)]
# is the zero-size saturation the cause? refit with fair recentring
sd=lambda x:(x-x.mean())/x.std()
O['score recentred to mean 0, sd 1 (hindsight)']=run(sd(s))
q=pd.Series(s); ec=((q-q.expanding(5).mean().shift(1))/q.expanding(5).std().shift(1)).fillna(0).clip(-3,3).values; O['score against its own past, no hindsight']=run(ec)
rk=(pd.Series(s).rank()/len(s)-.5).values*12**.5; O['score by rank']=run(rk)
for d in CC:
    if d=='own_mvrv': continue
    cc=[c for c in CC if c!=d]; ff,_,_=ridge(C,cc); s2=ff(Xt); O['without '+d]=run(s2)|{'recentred':run(sd(s2))['vs_twin_at_rule_risk']}
O['size cap .85 kept']=run(s,cap=.85); O['no band']=run(s,band=0.); O['one day later']=run(s,lag=2); O['costs x5 (2012-14 fees .5%)']=run(s,cost=.005)
# explain rank link against money
m=np.clip(1+.5*s,0,2); full=book(np.ones(len(days))); dd=pd.Series(full,days[K]); pnl=np.array([dd[(dd.index>x0)&(dd.index<=x1)].sum() for x0,x1 in zip(tr.t0,tr.t1)])
i=np.argsort(-pnl)[:8]; O['biggest trades: entry, points in the rule book, size, score']=[[str(tr.t0[j])[:10],round(100*float(pnl[j]),1),round(float(m[j]),2),round(float(s[j]),2)] for j in i]
O['share of rule profit from best five, their mean size against all']=[round(float(pnl[i[:5]].sum()/pnl.sum()),2),round(float(m[i[:5]].mean()),2),round(float(m.mean()),2)]; O['day-weighted size']=round(float(mu(s)[act].mean()),2)
O['linear link score-pnl, size-pnl; rank link size-pnl; rank without best 5']=[round(float(x),2) for x in (pearsonr(s,pnl)[0],pearsonr(m,pnl)[0],spearmanr(m,pnl)[0],spearmanr(np.delete(s,i[:5]),np.delete(pnl,i[:5]))[0])]
sr=[spearmanr(s,rng.permutation(res))[0] for _ in range(2000)]; O['error of rank link, single trades']=round(float(np.std(sr)),2)
O['rank link inside halves']=[round(float(spearmanr(s[tr.t0<'2015'],res[tr.t0<'2015'])[0]),2),round(float(spearmanr(s[tr.t0>='2015'],res[tr.t0>='2015'])[0]),2)]
# money under shuffled sizes: is a -12.8 usual?
sh_=[]; m0=np.array([1.]); 
for _ in range(300): u=run(rng.permutation(s)) if False else None
tb=mu(s)[act].mean(); t=book(np.full(len(days),tb))
def g1(x): y=book(mu(x)); return 36500*(y*t.std()/y.std()-t).mean()
z=[g1(rng.permutation(s)) for _ in range(300)]; O['shuffled sizes, gain against twin: mean, sd, share as bad']=[round(float(np.mean(z)),1),round(float(np.std(z)),1),round(float((np.array(z)<=g1(s)).mean()),2)]
core=mu(s,lambda x:np.clip(1+.5*max(x,0),1,2)); c=book(core); ct=book(np.full(len(days),core[act].mean())); O['core against twin']=eq(ct,c); O['core: share of trades sized over 1']=round(float((s>0).mean()),2)
print(json.dumps(O,indent=0))
