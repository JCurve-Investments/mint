import numpy as np,pandas as pd
src=open('fu.py').read().split('F=E[E.fut]')[0]; exec(src); rng=np.random.default_rng(5)
F=E[E.fut].dropna(subset=['ret']).copy()
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','v','m']); y=y[(y.date<'2025-07-01')&(y.v>0)&y.m.isin(F.m.unique())].sort_values(['m','date'])
g=y.groupby('m').v; r=np.log(y.v/g.shift(1)).abs(); y['j']=r.groupby(y.m).transform(lambda s:s.rolling(11,min_periods=1).max().shift(-7)) # largest one-day jump, day -3 to +7
F=F.merge(y[['date','m','j']],on=['date','m'])
for p,k in {'dev':F.date<'2016','exam':F.date>='2016','all':F.date>'1900'}.items():
    f=F[k]; print(p,'no volume jump >3x near',fit(f[f.j<np.log(3)]),' >2.5x',fit(f[f.j<np.log(2.5)]),'with jump',fit(f[f.j>=np.log(3)]))
    net=(f.ret-4e-4/(f.sw*5**.5)).values;M=pd.factorize(f.date.dt.to_period('M'))[0];a=np.bincount(M,net)
    def q(w): b=np.bincount(M,net*w); return (b.mean()/b.std()-a.mean()/a.std())*12**.5
    o=q(np.where(f.rA-f.rV>0,1.5,.5)); # placebo: shuffle clue in blocks by rotating within market
    Z=[]
    k0=(f.rA-f.rV>0).values; ix=[np.where(f.m.values==m)[0] for m in f.m.unique()]
    for _ in range(1000):
        s=k0.copy()
        for i in ix: s[i]=np.roll(k0[i],rng.integers(20,len(i)-20))
        Z.append(q(np.where(s,1.5,.5)))
    print('   Sharpe gain',round(o,2),'placebo mean',round(np.mean(Z),2),'sd',round(np.std(Z),2),'beaten by',np.mean(np.array(Z)>=o))
