"""Chosen AFTER seeing development (shown only, cannot pass): Fed days, carry on after the first 5 minutes. Development years only. Also the clues at the engine's entries."""
from lib import *
for s,c in(('xauusd',2),('xagusd',4),('auxaud',4),('eurusd',1),('usdjpy',1),('usdchf',1),('audusd',1),('spxusd',1),('usdcad',1)):
    w=world(s); r,t=N1(w,('fed',),90); k=~np.isnan(r); led('FED 90 min','dev',s,r,t,c,'chosen after seeing; shown'); 
    if s=='xauusd': G=pd.Series(r,t)
    else: print('      link with gold',round(np.corrcoef(G.reindex(t).fillna(0),r)[0,1],2))
print(G.groupby(G.index.year).agg(['mean','size']).round(1).T); a=G.sort_values(ascending=False); print('best 5',a[:5].round(0).to_dict()); print('without best 3',a[3:].mean().round(1),err(a[3:],a[3:].index).round(1),'median',a.median().round(1),'share won',(a>0).mean().round(2)); 
w=world('xauusd')
for c in(1,3,5,10,15): led(f'FED first {c} min','dev','xauusd',*N1(w,('fed',),90,c),2,'shown')
for h in(60,120,160): led(f'FED to min {h}','dev','xauusd',*N1(w,('fed',),h),2,'shown')
E=ev(w,('fed',)); pl=[]  # same clock on other days: 2000 draws of 63 days
rng=np.random.default_rng(1); m=E.m.mode()[0]; I=np.setdiff1d(np.arange(w.n),ev(w).i.values); z=w.P[I]; q=np.sign(z[:,m+5]-z[:,m-1])*lg(z[:,m+6],z[:,m+90]); print('same clock, other days',q.mean().round(2),(q.std()/len(q)**.5).round(2))
d=daily(w); f=d.x.rolling(50).mean(); g=d.x.rolling(200).mean(); st=(f>g)&g.notna(); sp=(st!=st.shift()).cumsum(); sm=d.sm.rolling(20).mean(); med=sm.rolling(250,min_periods=100).median()
for _,y in d[st].groupby(sp[st]): print('rise signal',y.index[0].date(),'days',len(y),'result %',round(y.nx.sum()/100,1),'smoothness 20d against own median',round(sm[y.index[0]]/med[y.index[0]],2))
