"""T6 squeeze breaks: forced trades at 20-day breaks, coins pooled. usage: t6.py look|dev|exam"""
from lib import *; import re
mode=sys.argv[1]; L=pd.read_parquet('/tmp/binfo/liq.parquet'); L=L[~L.s.str.contains('TEST')]; L['c']=L.s.str[1:].str.replace(r'(F0)?:?(USTF0|USD|UST|EUR|BTC|BTCF0|GBP|JPY|EURF0)$','',regex=True); L['px']=L.px.fillna(L.base); L['usd']=(L.amt.abs()*L.px)
L['day']=pd.to_datetime(L.t,unit='ms').dt.normalize(); g=L.groupby(['id','s','c','day']); E=pd.DataFrame(dict(sg=np.sign(g.amt.first()),usd=g.usd.max())).reset_index()   # one line a closed position; a positive amount = a LONG was closed (sale)
E.usd=E.usd.clip(upper=5e6); q=pd.read_parquet('/tmp/core/income/coins.parquet'); 
if mode=='look': print(E.groupby(E.day.dt.year).agg(n=('usd','size'),med=('usd','median'),tot=('usd','sum'))); n=E.groupby('c').day.nunique().sort_values(ascending=False); print(n.head(60).to_dict()); 
n=E.groupby('c').day.nunique(); C=[c for c in n.index[n>=10] if c in set(q.s.str[:-4])]
Q=q.drop(columns='c'); Q['coin']=q.s.str[:-4]; raw=pd.read_parquet('/tmp/core/income/coins.parquet'); Q['px']=raw.c.values; P=Q[Q.coin.isin(C)].pivot_table(index='date',columns='coin',values='px',aggfunc='last'); P=P[P.index<END]; P=P.where(P>0)
r=np.log(P).diff().clip(-1,1); Y,past=fwd(r,(1,5,20)); rel=r.sub(r.BTC,axis=0); YR,_=fwd(rel,(20,))
up=E[E.sg<0].groupby(['day','c']).usd.sum().unstack().reindex(index=P.index,columns=P.columns).fillna(0); dn=E[E.sg>0].groupby(['day','c']).usd.sum().unstack().reindex(index=P.index,columns=P.columns).fillna(0)   # up: shorts closed by force (buying)
u2,d2=up,dn; N=((u2-d2)/(u2+d2)).where(u2+d2>0)
if mode!='look':
    a,z=('2017','2022') if mode=='dev' else ('2023','2025'); s=breaks(P,r); e=s[a:z].stack(); e=e[e!=0].rename('s').reset_index(); e.columns=['D','m','s']
    for n,T in(('n',N),('y20',Y[20]),('y5',Y[5]),('x20',YR[20])): t=T.stack().rename(n).reset_index(); t.columns=['D','m',n]; e=e.merge(t,on=['D','m'],how='left'); e[n]*=e.s
    first=E.day.min(); e=e[e.D>first]; print('##',mode,'coins',len(C),'breaks',len(e),'with forced trades',int(e.n.notna().sum()),'from',first.date(),'true share',round(float((e.y20>0).mean()),2)); nb=e[e.m!='BTC']
    led('T6','MAIN forced share of the break > 20 days',blink(e,'n','y20')); led('T6','same > 5',blink(e,'n','y5')); led('T6','ups > 20',blink(e[e.s>0],'n','y20')); led('T6','downs > 20',blink(e[e.s<0],'n','y20')); led('T6','Bitcoin alone > 20',blink(e[e.m=='BTC'],'n','y20')); led('T6','less Bitcoin move > 20',blink(nb,'n','x20'))
    S0=s.BTC[s.BTC!=0]; e['b']=e.D.map(S0); cc=e[(e.b==e.s)]; led('T6','same day and direction as Bitcoin (the collected days) > 20',blink(cc,'n','y20'))
    print('mean move in break direction, 20 days, swings: squeeze (n>.5)',round(float(e.y20[e.n>.5].mean()),3),'no squeeze (n<-.5)',round(float(e.y20[e.n<-.5].mean()),3),'no forced trades',round(float(e.y20[e.n.isna()].mean()),3))
    tot=(up+dn).BTC; nf=np.log1p(dn.BTC)-np.log1p(up.BTC); g=lambda v:v[max(str(first.date()),a):z].values[:,None]; 
    for k in(1,5): pass
