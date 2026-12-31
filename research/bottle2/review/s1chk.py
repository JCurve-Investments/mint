"""S1a from 2024 on, own short code: funding of both contracts by day, hourly prices of both, 30-day gap, in at 6%, out at 1%"""
import numpy as np,pandas as pd; END=pd.Timestamp('2025-07-01')
def day(F): F=F.drop_duplicates(['s','t']).copy(); F['d']=(pd.to_datetime(F.t,unit='s')-pd.Timedelta('5min')).dt.floor('D'); F=F[pd.to_datetime(F.t,unit='s')<END]; return F.groupby(['d','s'],observed=True).f.sum().unstack()
c=pd.read_parquet('/tmp/bk/structure/cmf.parquet'); c['s']=c.s.astype(str); C=day(c); C=C[[x for x in C if x.endswith('USD_PERP')]]; C.columns=[x.replace('USD_PERP','') for x in C]
u=pd.read_parquet('/tmp/refraw/e8/raw/mind/funding.parquet'); U=day(u[u.s.isin([k+'USDT' for k in C])]); U.columns=[x[:-4] for x in U]
def px(f,suf):
    x=pd.read_parquet(f); print(f,list(x.columns)[:8],len(x)) if suf=='?' else None; return x
a=px('/tmp/bk/structure/cm1h.parquet','?'); b=px('/tmp/bk/structure/um1h.parquet','?'); 
def daily(x):
    x=x.copy(); x['s']=x.s.astype(str); tc='t'; T=pd.to_datetime(x[tc],unit=('s' if x[tc].max()<1e11 else 'ms')) if x[tc].dtype.kind in'iuf' else x[tc]; x['T']=T; x=x[(x['T']<END)&(x['T'].dt.hour==1)]; pc='o' if 'o' in x else 'c'; p=x.drop_duplicates(['T','s']).pivot(index='T',columns='s',values=pc); p.index=p.index.floor('D'); return p
A,B=daily(a),daily(b); A.columns=[k.replace('USD_PERP','') for k in A]; B.columns=[k.replace('USDT','') for k in B]; k=sorted(set(A)&set(B)&set(C)&set(U)); ix=pd.date_range('2022-07-01','2025-06-29'); A,B,C,U=[z.reindex(index=ix,columns=k).astype(float) for z in(A,B,C,U)]
ok=C.notna()&U.notna()&A.notna()&B.notna()&(A.diff().abs().rolling(5).sum()>0); G=(C-U).where(ok); m=G.rolling(30,min_periods=24).mean().shift(1)*365; ra=(A.shift(-1)/A-1).clip(-.9,3); rb=(B.shift(-1)/B-1).clip(-.9,3); tb=pd.read_csv('/tmp/ext/dtb3.csv'); print(tb.columns.tolist())
tb=pd.to_numeric(tb.iloc[:,1],errors='coerce').set_axis(pd.to_datetime(tb.iloc[:,0])).reindex(ix,method='ffill').ffill()/36500; tot=[]
for s in k:
    g=m[s].values; st=np.zeros(len(g)); h=0
    for i,x in enumerate(g):
        if x!=x: h=0
        elif h==0: h=np.sign(x) if abs(x)>=.06 else 0
        elif x*h<.01: h=0
        st[i]=h
    st=pd.Series(st,ix); r=st*(G[s]-(ra[s]-rb[s])).fillna(0)-st.diff().abs().fillna(0)*2*.0005-(st!=0)*tb; tot.append(r.where(ok[s]))
Z=pd.concat(tot,axis=1); y=Z.mean(axis=1); 
for a_,b_ in(('2022-08','2022'),('2023','2023'),('2024','2025')): x=y[a_:b_]; q=x.groupby(x.index.to_period('M')).sum(); print(a_,b_,'S1a over T-bills %+.2f (%.2f) a year, coins %d, open %.0f%%'%(36500*x.mean(),1200*q.std()/len(q)**.5,len(k),100*(Z[a_:b_].notna()&(m[a_:b_].abs()>.06).values).sum().sum()/Z[a_:b_].notna().sum().sum()))
