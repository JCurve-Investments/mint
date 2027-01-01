"""BR20: largest link of the family. Runs the author's event builder, then my own errors and controls."""
import sys,os; sys.dont_write_bytecode=True; os.chdir('/home/user/mint/research/barrier/arch'); sys.path.insert(0,'.'); sys.argv=['x','exam']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('breadth.py').read())
import numpy as np; z=R[R.h==20].copy(); rng=np.random.default_rng(2)
def bl(z,key):
    x=z.q.rank(); y=z.y.rank(); x=((x-x.mean())/x.std()).values; y=((y-y.mean())/y.std()).values; u,i=np.unique(key,return_inverse=True); s=np.bincount(i,x*y); n=np.bincount(i); j=rng.integers(0,len(u),(4000,len(u))); return (x*y).mean(),(s[j].sum(1)/n[j].sum(1)).std(),len(u)
for nm,k in(('half-year',z.hy),('year',z.d.dt.year),('month',z.d.dt.to_period('M').astype(str))): print(nm,'%+.3f (%.3f) blocks %d'%bl(z,k))
print('by year',{y:round(g.q.corr(g.y),2) for y,g in z.groupby(z.d.dt.year)}); w=z.copy(); w['y']=w.y-w.groupby(w.d.dt.year).y.transform('mean'); w['q']=w.q-w.groupby(w.d.dt.year).q.transform('mean'); print('within year %+.3f (%.3f)'%bl(w,w.hy)[:2])
