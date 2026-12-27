"""Why the floor gains less here than in round4/partials: MINT alone, ten years, belief 14, their comparison; then the parts one by one."""
from sim import *; O={}
M=world(); S=shapes(M); SG=np.round(np.arange(.02,1.0001,.02),2)
def cmp(tag,W,WC,d,part=False,h=(2,3),**k):
    o=run(S,[W]+[WC(s) for s in SG],FL=[d]+[0]*len(SG),B=4000,part=part,**k); r,f=o[0][:,h[0]],o[0][:,h[1]]; R=np.median(o[1:,:,h[0]],1); a=dict(ret=np.median(r),typical=np.median(f),bad=np.quantile(f,.95))
    for q,nm in((.5,'gain_same_typical'),(.95,'gain_same_bad')): F=np.quantile(o[1:,:,h[1]],q,axis=1); a[nm]=a['ret']-float(np.interp(np.quantile(f,q),F,R))
    O[f'{tag} | floor {100*d:.0f}']=a; print(f'{tag:75s} floor {100*d:.0f}',{x:round(float(y),2) for x,y in a.items()},flush=True)
fl=dict(L=1,cheap=1,crash=1)
for d in(.10,.15):
    cmp('original MINT alone, 14%, ten years (as partials)',dict(O=1),lambda s:dict(O=s),d,mid=14.,sd=4.6)
    cmp('original MINT alone, 12%, ten years',dict(O=1),lambda s:dict(O=s),d)
    cmp('candidate 5, 12%, ten years, rival = smaller 5',fl,lambda s:{a:b*s for a,b in fl.items()},d)
    cmp('candidate 5, 12%, ten years, rival keeps all crash dollars',fl,lambda s:dict(L=s,cheap=s,crash=1),d)
    cmp('floor on the trend only, 12%, ten years, rival keeps all crash dollars',fl,lambda s:dict(L=s,cheap=s,crash=1),d,part=True)
    cmp('floor on the trend only, 12%, 5.5 years, rival keeps all crash dollars',fl,lambda s:dict(L=s,cheap=s,crash=1),d,part=True,h=(0,1))
    cmp('floor on the trend only, 14%, ten years, rival keeps all crash dollars',fl,lambda s:dict(L=s,cheap=s,crash=1),d,part=True,mid=14.,sd=4.6)
save('s6_floor',O)
