from eng import *;import a1
own=pd.read_csv('own.csv',index_col=0,parse_dates=True);k=a1.k;t=a1.t;f=a1.f
# ---- own exchange MINT: four books at 00,06,12,18 UTC
D0=T('2015-07-21');b=pd.read_parquet(RW+'dd/btc6.parquet').px;b=b[b.index<T('2025-07-01')].reindex(pd.date_range(D0,'2025-06-30 18:00',freq='6h')).ffill()
def exch(ma,pair=.03):
    p=b.values;W=np.zeros((4,len(p)));V=np.zeros(len(p))
    for h in range(4):
        q=b.iloc[h::4];w=book(q,q,np.ones(len(q),bool),ma);x=np.full(len(p),np.nan);x[h::4]=w.values;W[h]=pd.Series(x).ffill().fillna(0);V[h::4]=ewv(q).fillna(.04)
    w=W.mean(0);r=np.r_[p[1:]/p[:-1]-1,0];cb=.0008+.02*V;x=w*r-np.abs(np.diff(w,prepend=0))*cb-np.abs(w*r*(1-w))*cb+(.75*(1-w)*pair-.01)/1460
    n=len(p)//4;d=pd.date_range(D0,periods=n);bh=pd.Series(x[:4*n].reshape(n,4).sum(1),d);w1=pd.Series(w[:4*n].reshape(n,4).max(1),d)
    g=gd.reindex(d,method='ffill');rg=g.pct_change().fillna(0);wgx=GW.reindex(d).fillna(0);wp=wgx.shift(1).fillna(0);cg=.0032+.02*ewv(gd).reindex(d,method='ffill');tb=(t3/365).reindex(d,method='ffill')
    gh=wp*rg-(wgx-wp).abs()*cg-(wp*rg*(1-wp)).abs()*cg+(1-wp)*(tb-.0025/365).clip(lower=0)
    return (.5*bh+.5*gh-.25*(bh-gh).abs()*(cb[:4*n:4]*w[:4*n:4]+cg*wp)),w1,wgx
def goldfull():
    global CAL
    import eng;o=eng.CAL;eng.CAL=pd.date_range('2015-07-21','2025-06-30');x=eng.gold();eng.CAL=o;return x
GW=goldfull()
m200,wb,wgx=exch(200);m0,wb0,_=exch(0)
for n,x,y in(('MINT',m0,f.mint),('MINT200',m200,f.mint200)):print(n,'own',stats(x,t),'theirs',stats(y,t),'corr',x.reindex(y.index).corr(y))
m2=m200.reindex(k.index);G=.9*m2+k;print('OWN GROWTH',stats(G,t))
own=own.reindex(k.index);C=own.core;C.to_frame('core').assign(growth=G,mint=m0.reindex(k.index),mint200=m2).to_csv('own_exch.csv')
# ---- money used
u=wb.reindex(k.index);print('BTC share of whole account (coin) quantiles',(.5*u).quantile([.5,.9,.99,1]).round(3).to_dict(),'gold',(.5*wgx.reindex(k.index)).quantile([.5,.9,1]).round(3).to_dict())
free=1-.5*u-.5*wgx.reindex(k.index);print('money not in coin or gold: min, 1%,5%,median',free.quantile([0,.01,.05,.5]).round(3).to_dict(),'days <10%',(free<.1).mean(),'exchange-side idle (1-w)/2: min',(.5*(1-u)).min(),'days<10%',(.5*(1-u)<.1).mean(),'after pair needs: always 0 (pair takes .75+.25 margin of idle)')
cd=k.index[k.abs()>1e-4];print('on crash days: exchange idle',(.5*(1-u))[cd].quantile([0,.05,.5]).round(3).to_dict(),'days<10%',(.5*(1-u)[cd]<.1).mean())
idle=(.5*(1-u.shift(1).fillna(0)));kk=k*np.minimum(1,idle/.1)
pr,_,_=exch(200,pair=0.);a=.1/idle.clip(lower=.1);loss=(m2-pr.reindex(k.index))*np.minimum(1,.1/idle.clip(lower=1e-3))
full=m2+kk-loss;print('100% MINT200 + crash from pair money, pair income given up on 10%',stats(full,t),'half crash',stats(m2+.5*kk-loss,t))
# ---- (4) crash variants on CORE and GROWTH
nk=C-k;cr=pd.read_pickle('crash.pkl');dd=lambda s:s.groupby(cr.d).sum().reindex(k.index).fillna(0)
c1=np.where(cr.g>0,.0025,.001)+.0025
V={'as recorded':k,'none, dollars idle':0*k,'none, dollars in bills':.1*t,'half':.5*k,'double cost':dd(cr.w*(cr.v-c1)),'without best 5 days':k.where(~k.index.isin(k.nlargest(5).index),0)}
q=cr[cr.qv>=20000];hard=(np.minimum(q.raw-np.where(q.g>0,.0025,.001)-.0025,.06)-.005)*q.w;V['hard fills (>20k, cap 6%, .5% worse)']=hard.groupby(q.d).sum().reindex(k.index).fillna(0);rg=np.random.default_rng(1);h2=hard*((q.v<0)|(rg.random(len(q))>.3));V['hard and 30% winners missed']=h2.groupby(q.d).sum().reindex(k.index).fillna(0);V['hard + half']=.5*V['hard fills (>20k, cap 6%, .5% worse)'];V['median day dead: drop fills in first minute of a day with >30 fills']=0*k
for n,x in V.items():
    if 'dead' in n:continue
    print(f'{n:40s} pts {100*x.sum()/5.5:.2f} 22+ {100*x["2022":].sum()/3.5:.2f} CORE',list(stats(nk+x,t).values()),'GROWTH',list(stats(.9*m2+x,t).values()))
# account sizes: order .1%; below minimum -> no order; minimum 10 until June 2023 then 5; exit value must also clear the minimum
for A in(5000,10000,20000,50000):
    mn=np.where(cr.d<'2023-06-01',10.,5.);o=A*cr.w;ok=o>=mn;okx=o*(1+cr.raw)*.999>=mn;stuck=ok&~okx;print(A,'order $',A*.001,'share of orders allowed',round(ok.mean(),2),'sold leg too small',round(stuck.mean(),3))
# ---- (3) multi-day
E=pd.DataFrame(dict(CORE=C,GROWTH=G,MINT=m0.reindex(k.index),CORE_theirs=a1.C));al=pd.read_csv('core_aligned.csv',index_col=0,parse_dates=True).iloc[:,0];E['CORE_aligned']=al
for n in E:
    x=E[n]-t;print(n,'Sharpe by k-day sums',{j:round(float(np.mean([x.iloc[o:].groupby(np.arange(len(x)-o)//j).sum().iloc[:-1].pipe(lambda z:z.mean()/z.std()*(365/j)**.5) for o in range(j)])),2) for j in(1,2,3,5,10,21)},'worst k-day loss',{j:round(100*((1+E[n]).rolling(j).apply(np.prod,raw=True)-1).min(),2) for j in(1,2,3,5,10)})
# worst fall if a sleeve's marks are shifted a day either way
for s in(-2,-1,1,2):
    z=.6*own.reg200+.2*own.reserve+.1*own.shrix.shift(s).fillna(0)+k.shift(1 if s>0 else 0).fillna(0);print('SHRIX shift',s,stats(z,t)['fall'],end=' ')
print()
# ---- (5) days
P={'reg200 (.6)':.6*own.reg200,'reserve (.2)':.2*own.reserve,'shrix (.1)':.1*own.shrix,'crash':k,'CORE':C,'GROWTH':G,'MINT':m0.reindex(k.index)}
for n,(a,b_) in {'12-13 Mar 2020':('2020-03-08','2020-03-16'),'19 May 2021':('2021-05-12','2021-05-23'),'June 2022':('2022-06-08','2022-06-18'),'FTX Nov 2022':('2022-11-06','2022-11-14'),'5 Aug 2024':('2024-07-30','2024-08-07'),'Ian':('2022-09-26','2022-10-10'),'2024 worst fall':('2024-07-29','2024-08-06'),'tariffs Apr 2025':('2025-04-02','2025-04-09'),'Feb 2025':('2025-02-01','2025-02-28')}.items():print(n,{q:round(100*x[a:b_].sum(),2) for q,x in P.items()},'| fall in window',{q:round(100*(1-(1+x[a:b_]).cumprod()/np.maximum((1+x[a:b_]).cumprod().cummax(),1)).max(),2) for q,x in (('CORE',C),('GROWTH',G),('MINT',P['MINT']))})
E.to_csv('series5.csv')
