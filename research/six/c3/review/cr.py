import numpy as np,pandas as pd
d=pd.read_parquet('/tmp/crowd/raw/legacy.parquet'); print(d.groupby('g').m.unique())
d=d[(d.m!='BTC')&(d.oi>0)&(d.g!='btc')]; d['d']=pd.to_datetime(d.d)
# several codes per market: keep largest open interest that day
d=d.sort_values('oi').drop_duplicates(['m','d'],keep='last').sort_values(['m','d'])
d['x']=(d.l-d.s)/d.oi
out=[]
for m,q in d.groupby('m'):
    q=q.set_index('d'); r=q.x.rolling('1095D',min_periods=30); q['z']=(q.x-r.mean())/r.std(); out.append(q[['m','g','z']].reset_index())
Z=pd.concat(out).dropna()
def avail(t):
    if t<pd.Timestamp('1992-10-01'): k=20
    elif t<pd.Timestamp('2000-01-01'): k=13
    elif (pd.Timestamp('2013-10-01')<=t<=pd.Timestamp('2013-10-31')) or (pd.Timestamp('2018-12-18')<=t<=pd.Timestamp('2019-02-28')) or (pd.Timestamp('2023-01-31')<=t<=pd.Timestamp('2023-03-14')): k=42
    else: k=6
    return t+pd.Timedelta(days=k)
Z['av']=Z.d.map(avail)
a=pd.read_csv('/tmp/crowd/raw/aqr.csv',parse_dates=['date']).set_index('date').TSMOM
vol=a.rolling(36).std()
P=pd.period_range('1986Q1','2025Q2',freq='Q'); rows=[]
def crowd(t0,f=lambda z:np.minimum(abs(z),3),win=35):
    z=Z[(Z.av<t0)&(Z.d>=t0-pd.Timedelta(days=win+20))].sort_values('d').drop_duplicates('m',keep='last')
    if win<30: pass
    G=f(z.z).groupby(z.g).mean()
    return G.mean() if len(G)>=4 and len(z)>=15 else np.nan
for p in P:
    t0=p.start_time; q=a[(a.index>=t0)&(a.index<=p.end_time)]; prev=a[a.index<t0]; v=vol[vol.index<t0]
    rows.append((p,crowd(t0),np.prod(1+q)-1,v.iloc[-1] if len(v) else np.nan,prev.iloc[-12:].sum(),prev.iloc[-3:].sum(),len(q)))
R=pd.DataFrame(rows,columns=['p','C','r','v','y12','y3','n']).set_index('p'); R['Y']=R.r/(R.v*3**.5); R=R[R.n==3].dropna()
def link(c,y,name):
    n=len(c); cr,yr=c.rank().values,y.rank().values; r=np.corrcoef(cr,yr)[0,1]
    sh=np.array([np.corrcoef(np.roll(cr,k),yr)[0,1] for k in range(1,n)]); return f'{name} {r:+.3f} ({max(n**-.5,sh.std()):.3f}) n{n} shift one-sided p {np.mean(sh<=r):.2f}'
S={'dev':R[:'2012Q4'],'exam':R['2013Q1':],'all':R}
def part(s,cols):
    k=s.rank(); X=np.column_stack([np.ones(len(k))]+[k[c] if c in k else np.arange(len(k)) for c in cols]); f=lambda u:u-X@np.linalg.lstsq(X,u,rcond=None)[0]; return pd.Series(f(k.C.values)),pd.Series(f(k.Y.values))
for k,s in S.items():
    print(link(s.C,s.Y,k)); print('   past off',link(*part(s,['y12','y3']),k),'| time off',link(*part(s,['T']),k),'| both',link(*part(s,['y12','y3','T']),k))
    print('   raw return',link(s.C,s.r,k))
    b=np.polyfit(s.C.rank(pct=True),s.Y,1)[0]; print('   slope',round(b,2))
    for L in(1,2): print('   placebo lead/lag',L,link(s.C.iloc[L:],s.Y.iloc[:-L],'C after'))
# leave one out
e=S['exam']; rr=[e.drop(i)[['C','Y']].corr('spearman').iloc[0,1] for i in e.index]; print('exam leave one out',min(rr),max(rr))
t=pd.qcut(e.C,3,labels=False); print(e.Y.groupby(t).agg(['mean','sem'])); print('scale',R.C.std())
# expanding rank timing overlay
c=R.C; rk=pd.Series([ (c.iloc[:i]<c.iloc[i]).mean() if i>=20 else np.nan for i in range(len(c))],c.index); w=1.25-.5*rk*1
for k in('dev','exam','all'):
    s=S[k];u=w.reindex(s.index).dropna(); y=s.Y[u.index]; sr=lambda v:v.mean()/v.std()*2; print(k,'quarterly Sharpe plain',round(sr(y),2),'overlay',round(sr(y*u),2))
R.to_pickle('/tmp/rev_cr.pkl')
