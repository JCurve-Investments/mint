"""Null check of the standard's trade questions: MINT's present forecasts scored by measure.probability on Bitcoin's own days in shuffled order, average move kept."""
from fc import *
import aw
d,p=M.load(BF,GF)['btc']; r=np.diff(p)/p[:-1]; rng=np.random.default_rng(4); S={k:[] for k in('continuation','false_start','expected_profit')}; dd=np.array(d)
def score(z,k):
    R=(FC.continuation if k=='continuation' else (lambda *a:FC.entries(*a)[k=='expected_profit']))('btc',d,z,None); on,_=C.trend('btc',d,z); t=np.asarray(R['t'],int); return M.probability(R,(dd[t]>='2018-01-01')&on[t],quick=True)[0]['link']
real={k:float(score(p,k)) for k in S}
for _ in range(60):
    z=100*np.cumprod(np.r_[1,1+rng.permutation(r)]); [S[k].append(score(z,k)) for k in S]
mark=dict(continuation=.046,false_start=.246,expected_profit=.118); o={k:dict(real=real[k],shuffled_mean=np.mean(v),shuffled_sd=np.std(v),mark=mark[k],share_of_shuffled_over_mark=float(np.mean(np.array(v)>mark[k]))) for k,v in S.items()}; print(json.dumps(o,indent=1,default=float)); dump('null_of_marks',o)
