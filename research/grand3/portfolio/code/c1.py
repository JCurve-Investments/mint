"""Cycle 1: where do the falls of MINT + 200-day come from? Only data to December 2021 (choice part)."""
from lib import *; import json
g=gold_hold(); A='2015-10'; Z='2021-12-31'
P=mint(W_ex(),g,parts=True)[A:Z]; b=P.filter(like='b_').sum(axis=1)+P.split; h=P.filter(like='g_').sum(axis=1); x=b+h; O={}
e=(1+x).cumprod(); pk=e.cummax(); dd=1-e/pk; ep=(pk!=pk.shift()).cumsum(); L=[]
for k,q in dd.groupby(ep):
    if q.max()>.04:
        lo=q.idxmax(); a=q.index[0]; w=slice(a+pd.Timedelta('1D'),lo); L.append(dict(start=str(a.date()),low=str(lo.date()),end=str(q.index[-1].date()),fall=round(100*q.max(),1),bitcoin=round(100*b[w].sum(),1),gold=round(100*h[w].sum(),1),days_down=(lo-a).days,days_back=(q.index[-1]-lo).days))
O['falls over 4%']=L
for l in L: print(l)
px=btc()[::4].reindex(DAYS); W=pd.Series(W_ex().mean(0).reshape(len(DAYS),4).mean(1),DAYS); v=pd.Series(ew(px.pct_change().values),DAYS)*365**.5
sp=pd.DataFrame({l:(px>px.shift(l)).astype(int) for l in SPEEDS}).sum(axis=1)
S=pd.DataFrame(dict(b=b,h=h,x=x,agree=sp.shift(1),vol=pd.qcut(v.shift(1).reindex(x.index),4,labels=False),far=pd.qcut((px/px.rolling(200).mean()-1).shift(1).reindex(x.index),4,labels=False),dd=pd.cut(dd.shift(1).fillna(0),[-1,.01,.03,.06,1],labels=False),w=W.shift(1).reindex(x.index)))
for c in ('agree','vol','far','dd'):
    q=S.groupby(c).agg(days=('x','size'),gain=('x',lambda z:36500*z.mean()),swing=('x',lambda z:100*z.std()*365**.5),bit=('b',lambda z:36500*z.mean()),gold=('h',lambda z:36500*z.mean()),size=('w','mean'),worst=('x',lambda z:100*z.min())).round(1); q['sharpe']=(q.gain/q.swing).round(2); print(c); print(q); O[c]=q.reset_index().to_dict('records')
print('link of halves',b.corr(h),'5-day',b.rolling(5).sum()[::5].corr(h.rolling(5).sum()[::5]),'on worst 5% of coin days',b[b<b.quantile(.05)].corr(h[b<b.quantile(.05)]))
json.dump(O,open(G+'grand3/portfolio/out/c1.json','w'),indent=1,default=float)
