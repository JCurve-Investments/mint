"""Descriptive baseline for the Ideal MINT plan (23 Dec 2026). Development data only (2020-01..2025-06); no holdout.
Run from the repo root. BTC = HYBF daily net returns (copied from claude/project-thread-ee9zkn, research/hybrid/carry/out).
Gold = nominated hybrid from docs/timemachine/replay_hybrid_gold.json, moved one session later: that file labels gold P&L
one session before the price move that earned it (display labels only, not look-ahead).
Not pre-registered; the 50/50 account is an exploratory finding, not a pass."""
import json,csv,numpy as np,datetime as dt
H={r['date']:(float(r['held']),float(r['net'])) for r in csv.DictReader(open('research/ideal/data/hybf_btc.csv')) if '2020-01-01'<=r['date']<='2025-06-30'}
db=sorted(H); held=np.array([H[d][0] for d in db]); b=np.array([H[d][1] for d in db])
RB=json.load(open('docs/timemachine/replay_hybrid_btc.json')); RG=json.load(open('docs/timemachine/replay_hybrid_gold.json'))
_d=RG['days'];eqg={_d[i][0]:_d[max(i-1,0)][2] for i in range(len(_d))}; pg={x[0]:x[1] for x in RG['days']}; pb={x[0]:x[1] for x in RB['days']}
def ff(m):
    v=None;o=[]
    for d in db:
        if d in m: v=m[d]
        elif v is None: v=m['2019-12-31']
        o.append(v)
    return np.array(o,float)
G=ff(eqg); g=np.diff(np.r_[eqg['2019-12-31'],G])/np.r_[eqg['2019-12-31'],G[:-1]]
PB=ff(pb);PG=ff(pg)
c=.5*b+.5*g
def dd(r): e=np.cumprod(1+r); e=np.r_[1,e]; return (e/np.maximum.accumulate(e)-1).min()
sh=lambda r:r.mean()/r.std()*365**.5
for n,r in(('btc',b),('gold',g),('5050 daily rebal',c)): print(n,'CAGR',round((np.prod(1+r)**(365/len(r))-1)*100,1),'Sh',round(sh(r),2),'DD',round(dd(r)*100,1),'worst day',round(r.min()*100,1))
print('btc flat days',(np.abs(held)<1e-9).mean(),'mean held',held.mean(),'corr',np.corrcoef(b,g)[0,1])
W=np.array([x[6] for x in RG['days']]);print('gold flat',(W<1e-9).mean())
# btc trades from HYBF holding episodes; trade return per unit capital
def eps(h,r):
    o=[];cur=None
    for x,y in zip(h,r):
        if x>1e-9: cur=(cur or 0)+np.log1p(y)
        elif cur is not None: o.append(cur+np.log1p(y));cur=None
    if cur is not None:o.append(cur)
    return np.expm1(np.array(o))
E=eps(held,b);print('btc eps',len(E),'win',(E>0).mean(),'avgW',E[E>0].mean(),'avgL',E[E<=0].mean(),'worst',E.min())
hg=ff({_d[i][0]:_d[max(i-1,0)][6] for i in range(len(_d))});Eg=eps(hg,g);print('gold eps',len(Eg),'win',(Eg>0).mean(),Eg[Eg>0].mean(),Eg[Eg<=0].mean())
def seg(a,z):
    i=[k for k,d in enumerate(db) if a<=d<=z]; f=lambda r:round((np.prod(1+r[i])-1)*100,1)
    j=i[0]-1
    return dict(btcM=f(b),btcBH=round((PB[i[-1]]/PB[j]-1)*100,1),btcDD=round(dd(b[i])*100,1),goldM=f(g),goldBH=round((PG[i[-1]]/PG[j]-1)*100,1),both=f(c))
for n,a,z in(('covid crash','2020-02-15','2020-03-31'),('2020-21 bull','2020-10-01','2021-04-14'),('May21','2021-05-01','2021-07-20'),('2022 hikes','2022-01-01','2022-12-31'),('FTX','2022-11-05','2022-11-30'),('SVB','2023-03-01','2023-04-15'),('flat 2023','2023-04-15','2023-10-14'),('ETF rally','2024-01-01','2024-03-14'),('chop 2024','2024-03-15','2024-10-31'),('tariff 2025','2025-02-01','2025-04-30')): print(n,seg(a,z))
rng=np.random.default_rng(20261223)
def boot(r,T,N=4000,L=21):
    n=len(r);out=np.empty((N,T))
    idx=np.empty((N,T),int);cur=rng.integers(0,n,N)
    for t in range(T):
        new=rng.random(N)<1/L if t else np.ones(N,bool)
        cur=np.where(new,rng.integers(0,n,N),(cur+1)%n);idx[:,t]=cur
    return r[idx]
for n,r in(('btc',b),('gold',g),('both',c)):
    for T in(182,365,1095):
        X=boot(r,T);e=np.cumprod(1+X,1);e1=np.c_[np.ones(len(e)),e];D=(e1/np.maximum.accumulate(e1,1)-1).min(1)
        Z=boot(r-r.mean(),T);z=np.prod(1+Z,1)
        print(n,T,'P(loss)',round((e[:,-1]<1).mean(),2),'noedge P(profit)',round((z>1).mean(),2),'DD med/95/99',np.round(np.percentile(D,[50,5,1])*100,1),'P(DD<-20)',round((D<-.2).mean(),2),'P(DD<-15)',round((D<-.15).mean(),2),'ret med',round((np.median(e[:,-1])-1)*100,1))
for s in(.76,1.31,1.68,sh(c)): print('SR',round(s,2),'yrs 80% power 5% one-sided',round((2.486/s)**2,1))
print('-----')
rb=np.diff(np.r_[pb['2019-12-31'],PB])/np.r_[pb['2019-12-31'],PB[:-1]]; rg=np.diff(np.r_[pg['2019-12-31'],PG])/np.r_[pg['2019-12-31'],PG[:-1]]
ann=lambda r:round(r.mean()*36500,1)
for n,h,r in(('btc',held,rb),('gold',hg,rg)):
    f=h<1e-9; 
    for lag in(0,1):
        q=np.roll(f,lag) if lag else f
        print(n,'lag',lag,'market ann mean on cash days',ann(r[q]),'vol',round(r[q].std()*1910,1),'invested',ann(r[~q]),round(r[~q].std()*1910,1))
print('check corr held*r vs net lag0',np.corrcoef(held*rb,b)[0,1],'gold',np.corrcoef(hg*rg,g)[0,1],np.corrcoef(np.roll(hg,1)*rg,g)[0,1])
for T in(365,):
    for nm,r in(('edge',c),('half',c-.5*c.mean()),('none',c-c.mean())):
        X=boot(r,T,8000);e=np.cumprod(1+X,1);e1=np.c_[np.ones(len(e)),e];D=(e1/np.maximum.accumulate(e1,1)-1).min(1)
        print(T,nm,'pass: >4% & DD>-20',round(((e[:,-1]>1.04)&(D>-.2)).mean(),2))
# account profit without best k trades (log contributions, half weight)
def epl(h,r):
    o=[];cur=None
    for x,y in zip(h,r):
        if x>1e-9: cur=(cur or 0)+np.log1p(y)
        elif cur is not None:o.append(cur+np.log1p(y));cur=None
    if cur is not None:o.append(cur)
    return o
a=np.sort(np.r_[epl(held,.5*b),epl(hg,.5*g)])[::-1];print('acct trades',len(a),'win',(a>0).mean(),'top1/3/5 share',[round(a[:k].sum()/a.sum(),2) for k in(1,3,5)])
for k in(0.25,.5,.75):
    x=k*b+(1-k)*g;print('btc share',k,'DD',dd(x),'Sh',sh(x))
