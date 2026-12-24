"""The single look. Merges the 12 weeks with the seen tape by contract, runs the frozen rule, keeps only fills inside the 12 weeks."""
from pick2 import line
from eng import *
import eng
WK=pd.to_datetime(['2025-01-20','2025-02-03','2025-02-17','2025-03-03','2025-03-17','2025-03-31','2025-04-14','2025-04-28','2025-05-12','2025-05-26','2025-06-09','2025-06-23'])
def inweeks(t): d=pd.to_datetime(t,unit='us'); w=(d.dt.normalize()-pd.to_timedelta(d.dt.weekday,unit='D')); return w.isin(WK)
def fills(x,D,sh=False,**k):
    f=x.fills(D,sh,**dict(dict(mn=True,look=24),**k)); f=f[~f['cat'].astype(str).isin(['Financials','Crypto'])]
    for c in('event','cat','series','ticker'): f[c]=f[c].astype(str).astype('category')
    f=early(f); f=f[inweeks(f.t.astype('int64'))&(~f.dated|(f.tocut>=-5))].copy(); f['per']='H'; return f
def verdict(z,nm):
    from scipy.stats import t as T
    w=np.minimum(z['size'],100); m,s=se(z.g,np.ones(len(z)),z); mw,sw=se(z.g,w,z); ms,ss=se(z.gs,w,z); k=min(z.day.nunique(),z.event.nunique())
    d=(z.g*w/100).groupby(z.day).sum().sort_values(); return dict(what=nm,fills=len(z),events=z.event.nunique(),days=z.day.nunique(),bid=z.bid.mean(),won=100*z.won.mean(),count_c=m,se=s,p=T.sf(m/s,k-1),size_c=mw,size_se=sw,stress_size_c=ms,stress_se=ss,usd=(z.g*w).sum()/100,usd_stress=(z.gs*w).sum()/100,usd_less5=d.iloc[:-5].sum(),usd300=(z.g*np.minimum(z['size'],300)).sum()/100)
