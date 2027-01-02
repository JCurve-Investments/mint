"""G4: Shanghai-hours move over 5 days on silver, WTI, Brent; controls. All years once."""
from test import *
import importlib.util
sp=importlib.util.spec_from_file_location('fl',R+'doors/facts/lib.py'); L=importlib.util.module_from_spec(sp); sp.loader.exec_module(L); ix=pd.bdate_range('2009-03-16','2025-03-21')
def one(sym):
    d=L.hd(sym); s=np.log(d if isinstance(d,pd.Series) else d.iloc[:,0]); s=s[~s.index.duplicated()]
    def at(h,tz): t=(ix+pd.Timedelta(h+':00')).tz_localize(tz).tz_convert('UTC').tz_localize(None); return pd.Series(s.reindex(s.index.union(t)).ffill(limit=12).reindex(t).values,ix)
    c=at('16:00','America/New_York'); ok=c.notna(); m=(at('15:30','Asia/Shanghai')-at('09:00','Asia/Shanghai'))[ok].fillna(0).clip(-.15,.15); c=c[ok]; r=c.diff().clip(-.15,.15); p=r.fillna(0).cumsum(); q=lambda x:x.rolling(5).sum()/(x.rolling(365,min_periods=250).std()*5**.5); k=std(q(m)-q(r.fillna(0)-m)); w=r.rolling(60).std()
    print(sym,c.index[0].date(),c.index[-1].date(),len(c),'Shanghai share of variance',round(m.var()/r.var(),2))
    p2=p+np.log(50); return pd.DataFrame(dict(c=k.shift(1),y=fwd(p2,w,5)),c.index),ctl(p2,w)
def many(names,z):
    D={}
    for s in names:
        a,C=S[s]; d=pd.concat([a,C],axis=1)[z].dropna(); K=np.apply_along_axis(rankdata,0,d.values); X=np.c_[np.ones(len(d)),K[:,2:]]; D[s]=pd.DataFrame(dict(a=res(K[:,0],X),y=res(K[:,1],X)),d.index)
    T=pd.DatetimeIndex(sorted(set().union(*[D[s].index for s in names]))); A=np.stack([D[s].a.reindex(T).values for s in names],1); Y=np.stack([D[s].y.reindex(T).values for s in names],1)
    def f(A,Y): ok=np.isfinite(A)&np.isfinite(Y); a=np.where(ok,A,0); y=np.where(ok,Y,0); return (a*y).sum(0)/np.sqrt((a*a).sum(0)*(y*y).sum(0))
    v=f(A,Y); n=len(T); g=np.random.default_rng(1); s=np.array([f(np.roll(A,k,0),Y) for k in g.integers(60,n-60,400)]); b=np.array([f(A[j],Y[j]) for j in (((g.integers(0,n,n//40+1)[:,None]+np.arange(40)).ravel()[:n])%n for _ in range(800))])
    e=np.maximum(s.std(0),b.std(0)); return v,e,(v.mean(),max(s.mean(1).std(),b.mean(1).std()),n)
M=['xagusd','wtiusd','bcousd']; O=[x for x in('spxusd','eurusd','gbpusd','usdcad','xauusd')]
import os; S={s:one(s) for s in M+O if os.path.exists(f'/tmp/facts/hd/{s}.parquet')}; O=[o for o in O if o in S]
def gap(z):
    (v,e,t),(a,b,c)=many(M+["xauusd"],z),many([o for o in O if o!="xauusd"],z); print("gap needs-China less controls %+.3f, errors if unlinked %.3f"%(t[0]-c[0],(t[1]**2+c[1]**2)**.5))
for nm,z in dict(all=slice('2010','2025-03-14'),early=slice('2010','2016'),late=slice('2017','2025-03-14')).items():
    v,e,t=many(M,z); show(('G4 MAIN ' if nm=='all' else 'shown ')+nm+' mean of silver, WTI, Brent',t); print('   ',dict(zip(M,[f'{a:+.3f} ({b:.3f})' for a,b in zip(v,e)])))
    v,e,t=many(O,z); print('    controls',dict(zip(O,[f'{a:+.3f} ({b:.3f})' for a,b in zip(v,e)])))
for z in (slice('2010','2025-03-14'),slice('2010','2016'),slice('2017','2025-03-14')): gap(z)
