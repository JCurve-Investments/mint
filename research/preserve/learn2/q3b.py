"""3: pooled answer"""
from two import *
import glob
from math import erf
D=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob('/tmp/pr_learn2/q3_*.pkl'))]); D['costs']=D.old-D.old_nocost; out=[]
for b,d in D.groupby('b'):
    m,s,e=d.old.mean(),d.old.std(),d.old.sem(); z=(.15+m)/(s/500**.5); fail=1-.5*(1+erf(z/2**.5)); r=dict(world=b,histories=len(d),harm=-m,err=e,verdict='real miss' if -m-2*e>.15 else 'chance' if -m+2*e<.15 else 'at the mark',sd_one_history=s,chance_500_fail=fail,costs=-d.costs.mean(),wrong_cuts=-d.old_nocost.mean(),today=-d.today.mean(),less_today=(d.today-d.old).mean(),less_today_err=(d.today-d.old).sem(),whole_day_shuffle=-d.whole.mean(),whole_err=d.whole.sem(),false_proof=100*d.proof.mean(),tails_shuffled=d['kurt'].median(),tails_own=d.kurt0.median()); out.append(r)
O=pd.DataFrame(out).round(4); print(O.T.to_string()); O.to_csv(H2+'/out/shuffled.csv',index=False)
