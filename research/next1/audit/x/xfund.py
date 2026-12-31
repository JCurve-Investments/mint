"""FG-XFUND rule (resolve153/teams/micro/code/carry.py) again: in at a 7-day gap of 10% a year, out at 2% or sign change, .15% a side a leg (.10% BTC), T-bills off. Steps: as archived; repeated rows out; frozen contracts out; price gap in."""
import numpy as np,pandas as pd
B='/tmp/bk/structure/'; END=pd.Timestamp('2025-07-01'); D=pd.Timedelta(days=1)
f=pd.read_parquet(B+'cmf.parquet'); f['s']=f.s.astype(str); f=f[f.t<END.value//10**9]
dup=f.duplicated(['s','t']); print('rows',len(f),'repeated',int(dup.sum()),'by contract',f.s[dup].value_counts().head(12).to_dict())
near=f.drop_duplicates(['s','t']).copy(); near['k']=near.t//28800; print('repeated inside the same 8 h after that',int(near.duplicated(['s','k']).sum()))
def pan(g): g=g.copy(); g['d']=(pd.to_datetime(g.t,unit='s')-pd.Timedelta(seconds=60)).dt.normalize(); return g.groupby(['d','s']).f.sum().unstack().reindex(pd.date_range('2020-07-01',END-D))
u=pd.read_parquet('/tmp/e8/raw/income/funding.parquet'); u=u[u.t<END.value//10**9]; print('dollar rows repeated',int(u.duplicated(['s','t']).sum())); U=pan(u.drop_duplicates(['s','t']))
b=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv'); print(b.columns.tolist())
T=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; T=pd.to_numeric(T,errors='coerce')[:'2025-06-30'].reindex(U.index,method='ffill')/100/365
S=pd.read_pickle(B+'s1.pkl')['P']; vol=S['vol']; live=(vol>0)&(vol.shift(1)>0)
def one(a,d,c,pg=None,hi=.10,lo=.02,bills=True):
    z=pd.concat([a,d],axis=1).dropna(); spr=z.iloc[:,0]-z.iloc[:,1]; q=spr.rolling(7).mean().values*365; P=np.zeros(len(q)); s=0.
    for i,x in enumerate(q):
        if np.isnan(x): continue
        if s==0 and abs(x)>hi: s=float(np.sign(x))
        elif s!=0 and (abs(x)<lo or np.sign(x)!=s): s=0.
        P[i]=s
    p=pd.Series(P,spr.index).shift(1).fillna(0); r=p*spr-c*p.diff().abs().fillna(0)-(p!=0)*T.reindex(p.index).ffill()*bills
    if pg is not None: r=r+p*pg.reindex(p.index).fillna(0)
    return r,p
def blk(x,n=2000,L=91):
    v=x.values; g=np.random.default_rng(0); k=len(v)//L+1; m=[v[(g.integers(0,len(v),k)[:,None]+np.arange(L)).ravel()%len(v)][:len(v)].mean() for _ in range(n)]; return '%+.2f (%.2f)'%(36500*v.mean(),36500*np.std(m))
def rep(name,C,lv=False,pg=False):
    R={};N=0
    for s in C.columns:
        c=s.split('USD_')[0]; k=c+'USDT'
        if k not in U: continue
        a,d=U[k],C[s]
        if lv:
            if c not in live: continue
            m=live[c].reindex(d.index).fillna(False).astype(bool); d=d.where(m)
        if pd.concat([a,d],axis=1).dropna().shape[0]<=300: continue
        g=None
        if pg:
            um,cm=S['um'][c],S['cm'][c]; g=(um.shift(-1)/um-1)-(cm.shift(-1)/cm-1); g=-g  # position +1: receives dollar-contract funding = short dollar contract, long coin contract
        R[s],p=one(a,d,.002 if c=='BTC' else .003,g); N+=(p.diff().abs()>0).sum()
    X=pd.DataFrame(R).mean(axis=1).dropna(); print(f'{name}: pairs {len(R)}, all {blk(X)} | 2022H2 {blk(X["2022"])} | 2023 on {blk(X["2023":])} | 2024 on {blk(X["2024":])} | years',{int(k):round(100*float(v),2) for k,v in X.groupby(X.index.year).sum().items()}); return pd.DataFrame(R)
C0=pan(f); C1=pan(f.drop_duplicates(['s','t']))
a=rep('as archived',C0); r=rep('repeated rows out',C1); l=rep('and frozen contracts out',C1,True); g=rep('and price gap counted',C1,True,True)
x=(a.fillna(0)-r.reindex_like(a).fillna(0)).abs().sum().sort_values()[::-1].head(6); print('largest change by repeats',(100*x).round(2).to_dict()); y=(100*(a.sum()-l.reindex(columns=a.columns).sum())).sort_values(); print('change by both, per pair, % in all',y.head(4).round(1).to_dict(),y.tail(6).round(1).to_dict())
