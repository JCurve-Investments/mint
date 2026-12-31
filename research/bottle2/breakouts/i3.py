"""I3 absorption. usage: i3.py dev|exam"""
import sys,numpy as np,pandas as pd,hashlib; MODE=sys.argv[1]; U='/tmp/bk/um/'; rng=np.random.default_rng(0)
d,d1,dv,tb=[pd.read_pickle(U+f'{n}.pkl').astype(float) for n in('d','d1','dv','tb')]; d1.index=d1.index-pd.Timedelta(hours=1)
lr=np.log(d).diff(); sd=lr.rolling(30,min_periods=20).std(); im=2*tb.rolling(5).sum()/dv.rolling(5).sum()-1; im=im-im.shift(5).rolling(60,min_periods=30).mean(); mv=np.log(d).diff(5)/sd/5**.5; mv30=np.log(d).diff(30)/sd/30**.5; liq=dv.rolling(60,min_periods=60).median()>10e6
def fw(k): 
    a=d1.ffill(limit=3); return np.log(d1.ffill().shift(-5-k)/a.shift(-k))/sd/5**.5
F={0:fw(0),1:fw(1)}; h=pd.Series({c:int(hashlib.md5(c.encode()).hexdigest(),16)%2 for c in d}); W=[t for t in d.index if t.weekday()==0 and t+pd.Timedelta(days=7)<=pd.Timestamp('2025-06-30')]
def run(half,a,b,delay=0,raw=False):
    R=[]
    for t in W:
        if not(pd.Timestamp(a)<=t<pd.Timestamp(b)): continue
        x=pd.DataFrame(dict(z=im.loc[t],m=mv.loc[t],m2=mv30.loc[t],f=F[delay].loc[t]))[liq.loc[t]&(h==half)&~h.index.isin(['BTCUSDT','ETHUSDT'])].dropna()
        if len(x)<12: continue
        x=x.rank()-(len(x)+1)/2; z=x.z.values
        if not raw: A=x[['m','m2']].values; z=z-A@np.linalg.lstsq(A,z,rcond=None)[0]
        w=z/np.abs(z).sum(); R.append((t,z@x.f.values/np.sqrt(z@z*(x.f.values@x.f.values)),len(x)))
    R=pd.DataFrame(R,columns=['t','l','n']).set_index('t'); g=[v.values for _,v in R.l.groupby(R.index.to_period('M'))]; B=[np.concatenate([g[i] for i in rng.integers(0,len(g),len(g))]).mean() for _ in range(2000)]; return f'{R.l.mean():+.4f} ({np.std(B):.4f}) weeks {len(R)}, coins {R.n.mean():.0f}'
C=[('DEV',0,'2020-06-01','2024-01-01')]+([('EXAM',1,'2024-01-01','2025-07-01'),('B before 2024',1,'2020-06-01','2024-01-01'),('A 2024 on',0,'2024-01-01','2025-07-01')] if MODE=='exam' else [])
for n,k,a,b in C: print(n,'main',run(k,a,b),'| day late',run(k,a,b,1),'| raw imbalance',run(k,a,b,0,True))
for c in('BTCUSDT','ETHUSDT'):
    x=pd.DataFrame(dict(z=im[c],m=mv[c],m2=mv30[c],f=F[0][c])).loc[[t for t in W if t>=pd.Timestamp('2020-06-01')]].dropna(); r=[]
    for i in range(52,len(x)):
        A=np.c_[np.ones(52),x[['m','m2']].values[i-52:i]]; b=np.linalg.lstsq(A,x.z.values[i-52:i],rcond=None)[0]; e=x.z.values[i-52:i]-A@b; r.append((x.index[i],(x.z.values[i]-b@np.r_[1,x[['m','m2']].values[i]])/e.std(),x.f.iloc[i]))
    r=pd.DataFrame(r,columns=['t','u','f']).set_index('t')
    for n,a,b in(('dev','2021','2023-12-31'),('exam','2024','2025-06-30')):
        if n=='exam' and MODE=='dev': continue
        q=r[a:b]; print(c,n,round(q.u.corr(q.f,method='spearman'),3),f'({1/len(q)**.5:.3f}) n={len(q)}')
