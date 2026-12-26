import numpy as np,pandas as pd
CUT='2025-07-01'
p=pd.read_csv('/tmp/e8/raw/r4_income_trad/pp/index_return.csv'); p=p[p.date<'2025-07']; X=p.pivot(index='date',columns='id',values='mtd'); X.index=pd.PeriodIndex(X.index,freq='M')
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet'); y=y[y.date.astype(str)<CUT]; n=[m for m in y.m.unique() if 'GSPC' in str(m).upper() or str(m).upper() in('SPY','SPX')]; print(n); y=y[y.m==n[0]]; S=pd.Series(y.adj.values.astype(float),pd.to_datetime(y.date.values)).sort_index().dropna()
tb=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0].pipe(pd.to_numeric,errors='coerce').ffill(); tb2=pd.read_csv('/tmp/e8/raw/r4_income_trad/fred/DTB3.csv',index_col=0,parse_dates=True).iloc[:,0].pipe(pd.to_numeric,errors='coerce').ffill(); rf=(tb2[:'2025-06-30']/1200).resample('ME').mean().to_period('M')
sp=S.resample('ME').last().pct_change().to_period('M'); sx=(sp-rf).dropna()
def clean(ids,pen=.02,win=36,mn=24):
    Z={}
    for i in ids:
        r=(X[i]-rf).dropna(); d=pd.concat([r,sx,sx.shift()],axis=1).dropna(); d.columns=['r','a','b']; o=pd.Series(np.nan,d.index)
        for t in range(mn,len(d)):
            w=d.iloc[max(0,t-win):t]; A=np.c_[np.ones(len(w)),w.a,w.b]; b=np.linalg.lstsq(A,w.r,rcond=None)[0]; o.iloc[t]=d.r.iloc[t]-b[1]*d.a.iloc[t]-b[2]*d.b.iloc[t]
        o=o.dropna()-pen/12; v=o.rolling(win,min_periods=mn).std().shift(); Z[i]=o/v*.1/12**.5
    return pd.DataFrame(Z)
def sr(x):
    x=x.dropna(); s=x.mean()/x.std()*12**.5; rg=np.random.default_rng(1); n=len(x); j=(rg.integers(0,n,(3000,n//3))[...,None]+np.arange(3)).reshape(3000,-1)%n; q=x.values[j]; return '%.2f (%.2f) n=%d'%(s,(q.mean(1)/q.std(1)*12**.5).std(),n)
Z=clean(['iRVI','iQNT','iGBM','iMFT','iMST']); b=Z['2006':].mean(axis=1); print('T4 since 2006',sr(b),'since 2013',sr(b['2013':]),'2006-2012',sr(b[:'2012'])); print({k:sr(Z[k]['2006':]) for k in Z}); print('two more points of penalty',sr(clean(Z.columns,.04)['2006':].mean(axis=1)))
q=b.dropna(); print('monthly stickiness',q.autocorr().round(2),'unsmoothed Sharpe (error inflated by it)', round(q.mean()/q.std()*12**.5*np.sqrt((1-q.autocorr())/(1+q.autocorr())),2))
# value table
B=pd.read_csv('/home/user/mint/research/refine/final/out/candidates_daily.csv',index_col=0,parse_dates=True); c=B['T-bills']; sd=S.pct_change().reindex(pd.date_range(S.index[0],S.index[-1])).fillna(0).reindex(B.index).fillna(0)
rg=np.random.default_rng(3); N=len(B); L=3650; J=(rg.integers(0,N,(700,L//91+1))[...,None]+np.arange(91)).reshape(700,-1)[:,:L]%N
def md(E): e=np.cumprod(1+E,1); return (1-e/np.maximum(np.maximum.accumulate(e,1),1)).max(1)
ca=lambda E:np.expm1(np.log1p(E).mean(1)*365)
def lev(x,l):
    k=0
    for _ in range(6): k+=np.median(ca((x-k)[J] if 0 else (x-k).values[J]))*0+ (np.log1p(np.median(ca((x-k).values[J])))-np.log1p(l))/365
    return x-k
def add(base,s,share,link=0,real=None,lev_=None):
    o=[]
    vb=(base-c).std()
    for f in share:
        g=[]
        for sd_ in (range(1) if real is not None else range(5)):
            if real is not None: z=real.values/real.std()
            else: e=np.random.default_rng(50+sd_).standard_normal(N); e-=e.mean(); u=((base-c)/vb).values; u=u-u.mean(); e-=u*(e@u)/(u@u); e/=e.std(); z=link*u+np.sqrt(1-link**2)*e
            z=z-z.mean()+s/365**.5; x=z*f*vb
            f0=np.median(md(base.values[J])); lo,hi=.1,4
            for _ in range(14):
                k=(lo+hi)/2; w=c.values+k*(base.values-c.values+x)-max(k-1,0)*0*.015/365; lo,hi=(k,hi) if np.median(md(w[J]))<f0 else (lo,k)
            g.append(100*(np.median(ca(w[J]))-np.median(ca(base.values[J]))))
        o.append(round(np.mean(g),1))
    return o
for nm,L1 in (('Refined Best MINT',(.12,.14)),('Refined CORE',(.09,.105)),('Full trend + crash orders',(.127,.147))):
    for l in L1:
        b=lev(B[nm],l); print(nm,l,'typical fall %.0f'%(100*np.median(md(b.values[J]))),'| shares .35 at swing 1/4,1/2,1 of base:',add(b,.35,(.25,.5,1),real=sd),end=' ')
        if l==L1[0]: print('| shares .50',add(b,.5,(.25,.5,1),real=sd),'| link of shares with it %.2f'%b.corr(sd),'| no link .43/.5/.75/1/1.5 at half:',[add(b,s,(.5,))[0] for s in (.35,.43,.5,.75,1,1.5)],'link .3:',[add(b,s,(.5,),link=.3)[0] for s in (.5,.75,1,1.5)])
        else: print()
r=sd['2020':]; print('S&P Sharpe since 1970 (price only)',round((S.pct_change()['1970':].mean()/S.pct_change()['1970':].std()*252**.5),2),'2020-25',round(r.mean()/r.std()*365**.5,2))
Z0=clean(['iRVI','iQNT','iGBM','iMFT','iMST'],0.); b0=Z0['2006':].mean(axis=1); print('no charge',sr(b0),sr(b0['2013':])); k=.02/12; v=b0.std()*12**.5; print('2 points charged on the book at a 10%% swing',sr(b0/v*.1-k),sr((b0/v*.1-k)['2013':])); print('own yearly swing of the indexes %',{i:round(100*X[i]['2006':].std()*12**.5,1) for i in Z0})
