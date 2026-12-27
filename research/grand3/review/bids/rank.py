"""Ranking of waiting cash against the fair baseline (the same cash spread over every contract with a smaller cap), and against a one-line rank."""
import pandas as pd,numpy as np,json
RUN='/home/user/w/run/r3/bids/';import pyarrow.parquet as pq
c=pq.ParquetFile(RUN+'cyc3_test.parquet').schema_arrow.names
T=pd.read_parquet(RUN+'cyc3_test.parquet',columns=[x for x in 'g h bid fill vs vh pnl event close p_haz p_net_gb vol24 no24 hod toend age rng'.split() if x in c]).reset_index(drop=True)
P=pd.concat([pd.read_parquet(RUN+f'panel_poly_{x}.parquet') for x in 'AB']).reset_index(drop=True);P=P[P.h>=1719792000].reset_index(drop=True).rename(columns=dict(haz='p_haz',net='p_net_gb'))
def usd(X,sc,C,K):
    cost=X.bid.values/100;o=np.lexsort((-sc,X.h.values));w=K*cost[o];h=X.h.values[o];cs=np.cumsum(w);s=np.r_[True,h[1:]!=h[:-1]];b=np.maximum.accumulate(np.where(s,cs-w,0));q=np.clip((C-(cs-w-b))/w,0,1)*K;a=np.empty(len(X));a[o]=q
    F=X.fill.values==1;u=np.minimum(a[F],.5*X.vs.values[F])*X.pnl.values[F]/100;ev=pd.Series(u).groupby(X.event[F].astype(str).values).sum();return u,round(u.sum()),round(np.sqrt((ev**2).sum()))
def even(X,C):   # every contract the same number, so that each hour uses the cash C at most
    cost=X.groupby('h').bid.transform('sum').values/100;return np.minimum(100,C/cost)
def flat(X,C):
    a=even(X,C);F=X.fill.values==1;u=np.minimum(a[F],.5*X.vs.values[F])*X.pnl.values[F]/100;ev=pd.Series(u).groupby(X.event[F].astype(str).values).sum();return round(u.sum()),round(np.sqrt((ev**2).sum())),'cash used',round((a*X.bid.values/100).sum()/X.h.nunique()),'median cap',round(np.median(a[F]))
R={}
for l,X in(('Kalshi',T),('Polymarket',P)):
    X=X[X.bid>=1].reset_index(drop=True);h2=X.h.values>=1735689600
    for C in(500,1000,2000):
        r={'random order cap 100':[usd(X,np.random.default_rng(s).random(len(X)),C,100)[1] for s in range(4)],'spread evenly':flat(X,C),'model rank':usd(X,(X.p_haz*X.p_net_gb.clip(0)/X.bid).values,C,100)[1:],'model rank, 2025 half':usd(X[h2].reset_index(drop=True),(X.p_haz*X.p_net_gb.clip(0)/X.bid).values[h2],C,100)[1:],'spread, 2025 half':flat(X[h2].reset_index(drop=True),C)[:2]}
        if 'vol24' in X: r['one line: 24h volume / bid']=usd(X,(X.vol24/X.bid).values,C,100)[1:]
        if 'vol24' in X and 'p_haz' in X: r['chance only']=usd(X,(X.p_haz/X.bid).values,C,100)[1:]
        r['model rank, cap 50']=usd(X,(X.p_haz*X.p_net_gb.clip(0)/X.bid).values,C,50)[1:]
        R[f'{l} {C}']=r;print(l,C);[print('   ',k,v) for k,v in r.items()]
json.dump(R,open('out/rank.json','w'),indent=1,default=float)
