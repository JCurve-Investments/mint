"""Q2c: decide's own planner (its code, a copy) against the repaired rule WITH the brake: one change at a time. And pooled over all new markets."""
import sys; sys.path[:0]=['/tmp/run/review_b/dec','/home/user/mint/research/refine/review/b/code']
import q1_exits as Q, pickle, json, numpy as np, pandas as pd
from test import planner,vols; from lockout import book
M=Q.markets(); O={}
for nm,MK in {'old':M['old'],'unused':M['unused'],'fresh':M['fresh'],'new, all':{**M['unused'],**{'f:'+k:x for k,x in M['fresh'].items()}}}.items():
    R={k:[] for k in('MINT','repaired, with brake','repaired, no brake','repair alone (repaired, with brake, less MINT)')}
    for s,g,_ in MK.values():
        r=s.values[:,None].astype(float); v=np.maximum(vols(r),1e-6); n=lambda a:(a[250:,0]/a[250:,0].std()) if a[250:,0].std()>1e-9 else a[250:,0]*0; p=n(planner(r,v,g)[0]); b={'MINT':n(book(r,v,g,False)[0]),'repaired, with brake':n(book(r,v,g,True)[0]),'repaired, no brake':n(book(r,v,g,True,(9.,1.))[0])}
        for k,x in b.items():
            if x.std()>0 and p.std()>0: R[k].append((pd.Series(p-x,s.index[250:]),g))
        if b['MINT'].std()>0: R['repair alone (repaired, with brake, less MINT)'].append((pd.Series(b['repaired, with brake']-b['MINT'],s.index[250:]),g))
    O[nm]={k:Q.boot2(x) for k,x in R.items()}; print(nm,json.dumps(Q.clean(O[nm])),flush=True)
e=O['new, all']['repaired, with brake']['both']; from math import erf
O['power of the pooled new test to find']={f'{d:.2f}':.5*(1+erf((d/e[1]-1.645)/2**.5)) for d in(.05,.08,.11,.15,.20)}; O['95% ceiling, pooled new, against repaired with brake']=e[0]+1.645*e[1]; print(O['power of the pooled new test to find'],O['95% ceiling, pooled new, against repaired with brake']); json.dump(Q.clean(O),open(Q.OUT+'q2c_fair.json','w'),indent=1)
