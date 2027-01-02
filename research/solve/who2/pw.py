import sys;sys.path.insert(0,'/home/user/mint/research/solve/who2')
from p1 import *
# if the other coin had Bitcoin's own numbers: weekly sample of ONE day against the whole daily form
for wd in range(7):
    q=small[small.index.dayofweek==wd]; 
    for m in(1,4):
        s0=np.log(q.rolling(m).sum()+1); c=((s0-s0.rolling(52,min_periods=40).mean())/s0.rolling(52,min_periods=40).std()).clip(-3,3)
        c.index=c.index+pd.Timedelta(days=1); cc=c.reindex(p.index)
        v=link(cc,y,W,'2016','2025-06-30'); d=pd.concat([cc,x],axis=1).loc['2012':].dropna()
        if m==4 or wd==2: print(wd,'days summed',m,'agreement with daily clue',round(d.corr('spearman').iloc[0,1],2),s(v),'whole daily same years',s(link(x,y,W,'2016','2025-06-30')) if wd==2 else '')
