"""Planning at the PLAN team's lower level (12% for full-size MINT)."""
from base4 import *; import lib as F; O={}
for mid in(14.,12.):
    for nm,s in {'candidate, rule = smaller size':(.9,'M',.1,0,0,.5),'refined MINT':(1.,'M',0,0,0,.5)}.items(): z=F.plan(s,B=6000,mid=mid); O[f'{nm}, MINT {mid:.0f}%']=[float(np.median(z[:,2])),float(np.median(z[:,1])),float(np.median(z[:,3]))]
print(clean(O)); save4('a9_plan',O)
