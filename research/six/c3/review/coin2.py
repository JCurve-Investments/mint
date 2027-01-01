import sys; sys.path.insert(0,'/home/user/mint/research/six/c3')
import numpy as np,pandas as pd,hd
rng=np.random.default_rng(3); x=hd.load('xauusd'); t=x.index.tz_localize('UTC').tz_convert('America/New_York'); D=(t+pd.Timedelta(hours=7)).normalize().tz_localize(None)
s=x.groupby(D).agg(c=('c','last'),hi=('c','max'),lo=('c','min'),n=('c','size')); s=s[s.n>=300]; H=s.hi.rolling(20).max().shift(1);Lo=s.lo.rolling(20).min().shift(1); sw=np.log(s.c).diff().rolling(20).std().shift(1)
x['D']=D; x=x[x.D.isin(s.index)]; c=x.c.values; h=x.D.map(H).values;l=x.D.map(Lo).values; k=np.where(c>h,1,np.where(c<l,-1,0)); f=x[k!=0].copy(); f['d']=k[k!=0]; f['t']=f.index; f=f.groupby('D').first()
i=np.searchsorted(x.index.values,(f.t+pd.Timedelta(minutes=62)).values.astype('datetime64[ns]')); ok=i<len(x); f=f[ok]; en=x.o.values[i[ok]]; out=s.c.shift(-5).reindex(f.index)
g=((np.log(out.values/en)*f.d-2e-4)/sw.reindex(f.index)).dropna()
for nm,v in(('exam 2016-',g['2016':]),('2009-15',g[:'2015'])):
    a=v.values; I=pd.factorize(v.index.to_period('M'))[0]; top=np.argsort(-a)[:10]; neg=np.minimum(a,0)
    for lab,cl in(('month sums',I),('single trades',np.arange(len(a)))):
        s0=np.bincount(cl,a).std(); W=np.where(rng.random((4000,len(a)))<.5,1.5,.5); fac=np.array([s0/np.bincount(cl,w*a).std() for w in W]); L=1-(W*neg).sum(1)*fac/neg.sum();K=(W*a)[:,top].sum(1)*fac/a[top].sum()
        print(nm,lab,len(a),'saved',L.mean().round(3),L.std().round(3),'kept',K.mean().round(2),'both',np.mean((L>=.1)&(K>=.9)).round(3),'and two own errors',np.mean((L>=.1)&(L>2*L.std())&(K>=.9)).round(3))
