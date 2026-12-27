import sys;sys.path.insert(0,__file__.rsplit('/',2)[0])
from lib import *
t=cached('design');t['r']=(100*t.win-t.c)/t.c*100;t['mr']=(t.c-100*t.win)/(100-t.c)*100
print('mean of single-trade returns: taker %.1f%%, maker %.1f%%; total profit over total stake: taker %.2f%%, maker %.2f%%'%(t.r.mean(),t.mr.mean(),((100*t.win-t.c)*t.n).sum()/(t.c*t.n).sum()*100,((t.c-100*t.win)*t.n).sum()/((100-t.c)*t.n).sum()*100))
e=pd.concat([t[['c','win','ticker','ts','day']].assign(who='taker'),t[['ticker','ts','day']].assign(c=100-t.c,win=~t.win,who='maker')]); print('both sides, contracts under 10 cents: mean return %.1f%%; 50 cents or more %.2f%%'%tuple(((100*x.win-x.c)/x.c).mean()*100 for x in(e[e.c<10],e[e.c>=50])))
e['k']=np.ceil(e.c.clip(upper=11)).astype(int); print(e.groupby(['who','k']).agg(n=('c','size'),price=('c','mean'),won=('win',lambda s:100*s.mean())).round(2).unstack(0).to_string())
