import sys; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from pool import *; from prem import fix
lr=np.log; Fr=[]; K=[]
def jp(f,u):
    y=Y(f).close; us=Y(u).close; j=hd_jpy; ix=y.index; h=['15:30' if d>=pd.Timestamp('2024-11-05') else '15:00' for d in ix]
    i=us.index.searchsorted(ix)-1; ok=i>=0; w=pd.Series(np.where(ok,us.values[np.maximum(i,0)],np.nan),ix); p=fix(lr(y)-lr(w)-lr(at(j,ix,h,'Asia/Tokyo',tol=30))); return p
hd_jpy=hd('usdjpy')
def fr(f,u,lag=1,h=5,a=None,b=None):
    t=Y(u).close; z=clue(jp(f,u)); z=z.reindex(z.index.union(t.index)).ffill(limit=4).reindex(t.index); l=lr(t); return frame(z,t,h,lag,a,b,dict(m1=l.diff(),m5=l.diff(5).shift(1),m20=l.diff(20).shift(6)))
M=('m1','m5','m20')
for n,L in(('S1 platinum palladium (fresh)',[('1541.T','PPLT'),('1543.T','PALL')]),('same rough method, gold silver (seen)',[('1540.T','GLD'),('1542.T','SLV')])):
    G=lambda **k:[fr(f,u,**k) for f,u in L]; m,e,q=panel(G(),M); p=panel(G(),n=500); d=panel(G(lag=2),M,n=300); a=panel(G(b='2016-12-31'),M,n=300); b=panel(G(a='2017-01-01'),M,n=300); t=panel(G(h=20),M,n=300,months=3)
    print(f'{n}: net {m:+.3f} ({e:.3f}) each {q.round(3)} | plain {p[0]:+.3f} ({p[1]:.3f}) {p[2].round(3)} | day later {d[0]:+.3f} ({d[1]:.3f}) | to 2016 {a[0]:+.3f} ({a[1]:.3f}) 2017 on {b[0]:+.3f} ({b[1]:.3f}) | 20 days {t[0]:+.3f} ({t[1]:.3f})',flush=True)
# S2
Z=[]
for m in('GC','SI','HG','PL','PA'):
    c=COT[COT.m.isin([m,m+'F'])]; c=c.set_index(pd.to_datetime(c.report_date_as_yyyy_mm_dd.str[:10])).sort_index(); c=c[~c.index.duplicated()]; f=lambda k:pd.to_numeric(c[k],errors='coerce'); N=((f('noncomm_positions_long_all')-f('noncomm_positions_short_all'))/f('open_interest_all')).dropna(); px=Y(m+'=F').close; P=px.reindex(N.index,method='ffill',limit=5); d=N.diff(); cost=pd.Series(np.nan,N.index)
    for i in range(13,len(N)):
        s=np.sign(N.iloc[i]); w=np.maximum(s*d.iloc[i-12:i+1].values,0); pp=P.iloc[i-12:i+1].values; ok=np.isfinite(pp); cost.iloc[i]=np.sum(w[ok]*pp[ok])/w[ok].sum() if w[ok].sum()>0 else np.nanmean(pp)
    av=N.index+pd.Timedelta(days=6)
    for a,e,dd in(('2013-10-01','2013-10-22','2013-11-04'),('2018-12-24','2019-02-26','2019-03-11'),('2023-01-31','2023-03-14','2023-03-27')): av=av.where(~((N.index>=a)&(N.index<=e)),pd.Timestamp(dd))
    g=lambda s:on(pd.Series(s.values,av),px.index,8); n=g(N); k=g(cost); pn=n*(px/k-1); u=-np.sign(n)*np.minimum(pn,0).abs(); u=std0(u,750,250); l=lr(px); Z.append(frame(u,px,5,1,'2001-01-01',None,dict(m1=l.diff(),m5=l.diff(5).shift(1),m20=l.diff(20).shift(6))))
m,e,q=panel(Z); a=panel(Z,M,n=400); h1=panel([z[:'2012'] for z in Z],n=300); h2=panel([z['2013':] for z in Z],n=300); print(f'S2 losses: {m:+.3f} ({e:.3f}) each {q.round(3)} | net of moves {a[0]:+.3f} ({a[1]:.3f}) | to 2012 {h1[0]:+.3f} ({h1[1]:.3f}) 2013 on {h2[0]:+.3f} ({h2[1]:.3f})')
