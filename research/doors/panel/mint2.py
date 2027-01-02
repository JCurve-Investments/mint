"""description: the same parts on Bitcoin (daily close 00:00 UTC) and gold (GLD) alone. Seen years. Also Holm over all main tests"""
from parts import *; import pan
b=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',parse_dates=['open_time']).set_index('open_time')[:'2025-06-30'].close; b=b[b.index.hour==23].resample('D').last().ffill(); g=pd.read_csv('/tmp/e8/raw/y_GLD.csv',index_col=0,parse_dates=True).adj[:'2025-06-30'].dropna()
for nm,s,ppy,c in(('Bitcoin',b,365.,.001),('Gold',g,252.,.0005)):
    p=s.values.astype(float); dt=np.r_[np.diff(s.index.values)/np.timedelta64(1,'D'),1.]; ex=np.r_[p[1:]/p[:-1]-1,0.]-pan.TB.reindex(s.index,method='ffill').fillna(.02).values/365*dt; m,f,y,O=one((nm,('x',ppy,s.index,p,ex,c),0.))
    print(nm,s.index[0].date(),s.index[-1].date())
    for k,d in O.items():
        if (nm=='Gold')!=(k[:2] in('S3','P6')) and k[:2] not in('P2','P4','S1','S2'): continue
        Y=y.sum(); e=lambda x:(x[y>0].sum()/Y,x[y>0].std(ddof=1)*(y>0).sum()**.5/Y); a=e(d['a']-d['r']); n=e(d['n1']); F=d['F'].sum(1); print(f"   {k:25s} skill vs random {a[0]:+.2f} ({max(a[1],d['RR'].std()):.2f}); net gain {n[0]:+.2f} ({n[1]:.2f}); false-rise loss saved {100*(1-F[1]/F[0]):.0f}%, random {100*(1-F[2]/F[0]):.0f}%; ten best kept {100*d['K'][1]/d['K'][0]:.0f}%")
d=pd.read_csv('out_main_res.csv'); T=[(k,p) for k,p in zip(d.k,d.p)]+[('H1',.886),('H1b',.973)]; T.sort(key=lambda z:z[1]); h=0
for i,(k,p) in enumerate(T): h=max(h,min(1,p*(len(T)-i))); print(f'{k:26s} p {p:.4f} Holm {h:.3f}')
