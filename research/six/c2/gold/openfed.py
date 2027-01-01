"""The one look at PROPOSAL.md, decided by the coordinator of this cycle on 1 January 2027. Pass: gold net of 4 above two errors AND silver net of 8 above zero. Others described only."""
from lib import *
for s,c in(('xauusd',4),('xagusd',8),('eurusd',1),('usdjpy',1),('usdchf',1)):
    w=world(s,'2017-01-01','2025-03-21'); r,t=N1(w,('fed',),90); led('FED open','exam',s,r,t,c,'the one look')
    if s=='xauusd':
        g=pd.Series(r,t).dropna(); print('by year',g.groupby(g.index.year).mean().round(0).to_dict()); a=g.sort_values(ascending=False); print('without best 3',round(a[3:].mean(),1),'median',round(a.median(),1),'won',round((a>0).mean(),2))
