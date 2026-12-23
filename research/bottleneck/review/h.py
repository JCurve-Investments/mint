import sys;sys.path[:0]=['/tmp/e8/review3','/home/user/wt/e8/research/bottleneck']
from tests import *
import tests
tests.save=lambda n,r:print(n,{k:r[k] for k in('n','base_loss','gain','se','p','halves','auc','count_of_alarms_auc','events_pct')})
w=sys.argv[1]
if w=='gold':p=yh("GLD").adj;on=p.rolling(35).mean()>p.rolling(138).mean();st0="2010-01-01"
else:p=btc_day();on=p>p.shift(30);st0="2021-07-01"
S=G.clue_series()[w=='gold'];C=clues(w)
def dead(X):
    x=X.reindex(p.index,method="ffill",limit=4);c=x.rolling(5).sum();b=c.shift(5).rolling(250,min_periods=60);z=(c-b.mean())/b.std();return {k:round(float(z[k].notna()[on].mean()),2) for k in z}
F=pd.DataFrame({k:(lambda s:s[~s.index.duplicated(keep='last')].sort_index().reindex(p.index,method='ffill',limit=(8 if 'positions' in k else 4)))(v.dropna()) for k,v in S.items()})
print(w,'share of trend days clue available, as coded',dead(C));print('fixed',dead(F))
warn('as coded',p,on,C,st0);warn('fixed',p,on,F,st0)
