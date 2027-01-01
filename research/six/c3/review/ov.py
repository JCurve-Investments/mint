import sys; sys.path.insert(0,'/home/user/mint/research/six/c3')
import numpy as np,pandas as pd,fixed,hd
L=fixed.load
rng=np.random.default_rng(1)
def tm(D,h,m,tz): return (pd.DatetimeIndex(D)+pd.Timedelta(hours=h,minutes=m)).tz_localize(tz).tz_convert('UTC').tz_localize(None).as_unit('ns').values
def px(x,t,tol=5):
    I=x.index.values;i=np.searchsorted(I,t);ok=i<len(I);i=np.minimum(i,len(I)-1);ok&=(I[i]-t)<=np.timedelta64(tol,'m');return np.where(ok,x.o.values[i],np.nan)
def me(v):
    v=v.dropna(); g=v.groupby(v.index.to_period('M')); s=g.sum().values;n=g.size().values
    m=s.sum()/n.sum(); return m, np.sqrt(((s-m*n)**2).sum())/n.sum(), len(v)
def minuteclock(s,tz,x,times):
    r=(x.h/x.l-1)*1e4; l=r.index.tz_localize('UTC').tz_convert(tz)
    d=pd.DataFrame({'r':r.values,'hm':l.strftime('%H:%M'),'y':l.year,'su':np.isin(l.month,[4,5,6,7,8,9])}); d=d[d.hm.isin(times)]
    print(s,tz);print(d.pivot_table(index=['y','su'],columns='hm',values='r').round(1).to_string())
M={'jpxjpy':('Asia/Tokyo',15,0),'hkxhkd':('Asia/Hong_Kong',16,0),'grxeur':('Europe/Berlin',17,30),'frxeur':('Europe/Berlin',17,30),'etxeur':('Europe/Berlin',17,30),'ukxgbp':('Europe/London',16,30)}
cost={'jpxjpy':3,'hkxhkd':2,'grxeur':1.5,'frxeur':1.5,'etxeur':3,'ukxgbp':1.5}
P={};RAW={}
for s,(tz,h,m) in M.items():
    x=L(s); x=x[x.index<'2025-06-30']
    if s=='jpxjpy': minuteclock(s,tz,x,['07:00','08:00','08:45','09:00','09:59','10:00','15:00','15:15'])
    if s=='hkxhkd': minuteclock(s,tz,x,['08:15','09:15','09:30','10:30','13:00','16:00'])
    D=pd.bdate_range('2010-11-01','2025-03-20')
    if s=='hkxhkd': D=D[D>='2013-04-08']
    c=np.where((D>='2024-11-05')&(s=='jpxjpy'),30,m)
    t0=np.array([tm([d],h,0,tz)[0] for d in D[:0]])
    def T(extra): 
        a=tm(D,h,m+extra,tz); b=tm(D,h,30+extra,tz) if s=='jpxjpy' else a; return np.where(c==30,b,a) if s=='jpxjpy' else a
    sig=px(x,T(0))/px(x,T(-60))-1
    en=px(x,T({'jpxjpy':5}.get(s,10)))
    if s=='jpxjpy': o=px(x,tm(D,8,0,'Europe/London'))
    elif s=='hkxhkd': o=px(x,tm(D,9,30,'America/New_York'))
    else:
        o=pd.Series(px(x,tm(D,8,0,'Europe/London')),D).shift(-1).values
    r=pd.Series(o/en-1,D); g=pd.Series(sig,D); ok=r.notna()&g.notna(); r=r[ok]; g=g[ok]
    sg=g.rolling(60,40).std().shift(1); sh=r.rolling(60,40).std().shift(1)
    z=(g/sg).clip(-2,2)
    f=(-z).clip(lower=0); u=z.clip(lower=0)
    RAW[s]=pd.DataFrame(dict(r=r,g=g,z=z,sh=sh))
    # bp per unit: size weighted
    def unit(w,dd=None):
        w=w.dropna(); rr=r.reindex(w.index); k=w>0; w=w[k];rr=rr[k]
        G=w.index.to_period('M'); num=(w*rr).groupby(G).sum();den=w.groupby(G).sum();b=num.sum()/den.sum(); return round(b*1e4,2),round(np.sqrt(((num-b*den)**2).sum())/den.sum()*1e4,2),len(w)
    eq=lambda k:tuple(np.round([me(r[k])[0]*1e4,me(r[k])[1]*1e4,k.sum()],2))
    print(s,'weighted fall',unit(f),'rise',unit(u),'| equal fall',eq(g<0),'rise',eq(g>0))
    for a,b in(('2010','2016'),('2017','2020'),('2021','2025')): print('   ',a,b,unit(f[a:b]),unit(u[a:b]))
    P[s]=dict(gf=f/sh*r,nf=f/sh*(r-cost[s]/1e4),n2=f/sh*(r-2*cost[s]/1e4),gr=u/sh*r,nr=u/sh*(r-cost[s]/1e4))
D=pd.bdate_range('2011-01-20','2025-03-20')
def sh(v,t): mo=v.groupby(v.index.to_period('M')).sum();tt=mo.mean()/mo.std()*len(mo)**.5; print(t,'Sharpe',round(v.mean()/v.std()*260**.5,2),'t',round(tt,2))
for k in('gf','nf','n2','gr','nr'):
    E=pd.concat([P[s][k] for s in('grxeur','frxeur','etxeur','ukxgbp')],axis=1).mean(axis=1)
    R=pd.concat([P['jpxjpy'][k],P['hkxhkd'][k],E],axis=1).reindex(D)
    st=[R.iloc[:,c].first_valid_index() for c in range(3)]; 
    R.columns=range(3)
    for c,q in zip(list(R),st): R.loc[q:,c]=R.loc[q:,c].fillna(0)
    sh(R.mean(axis=1),'group '+k)
    for c,n in zip(R,('JP','HK','EU')): sh(R[c].dropna(),'   '+n)
pd.to_pickle(RAW,'/tmp/rev_raw.pkl')
