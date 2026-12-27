"""Errors by crash episode: chosen days under 3 days apart are one; episodes without a fill count as zero."""
import numpy as np,pandas as pd
from scipy import stats
def epi(r,v,days,flips=100000):
    d=pd.to_datetime(sorted(days));g=np.cumsum(np.r_[True,np.diff(d)>=np.timedelta64(3,'D')]);dd=r.date.values
    # a fill just after midnight of the last chosen day belongs to that day
    s=pd.Series(np.asarray(v,float)).groupby(np.searchsorted(d.values,dd,side='right')-1).sum().reindex(range(len(d)),fill_value=0.);e=s.groupby(g).sum().values;N=len(e);t=e.mean()/e.std(ddof=1)*N**.5
    sg=np.random.default_rng(1).choice([-1,1],(flips,N));p2=((sg*e).sum(1)>=e.sum()-1e-15).mean();return dict(sum=100*e.sum(),se=100*e.std(ddof=1)*N**.5,t=t,p=float(max(stats.t.sf(t,N-1),p2)),episodes=N,up=int((e>0).sum()),down=int((e<0).sum()),worst=100*e.min())
