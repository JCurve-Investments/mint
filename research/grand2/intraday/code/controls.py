import json,numpy as np,core
from core import *;import map as mp
R={};m='2021-06';o=lambda k:k in('REV1','REV12','PEER6','PREM12','FLOW6','LEAD3','TOD5')
base=mp.run(m,tag='_base',only=o);b=np.load(RUN+f'map_base_{m}.npz')
def plant(r,rng):
    r=r.copy();mk=r.mean(1,keepdims=True);z=xrank(r-mk,np.ones_like(r,bool));r[2:]+=-9e-4*np.nan_to_num(z[:-2]);return r
mp.run(m,plant=plant,tag='_plant',only=o);p=np.load(RUN+f'map_plant_{m}.npz')
i=list(b['names']).index('REV1');d=np.nanmean(p['E'][i,0]-b['E'][i,0],-1)
R['planted: extra bp of REV1 at delay 1, 1 bar (3.0 expected at most)']=float(d[1,0]);R['planted: delay 0 1 bar, delay 2 1 bar (0 expected)']=[float(d[0,0]),float(d[2,0])]
x=[]
for q in ('2021-06','2021-07','2021-08'):
    mp.run(q,shuffle=True,tag='_shuf',only=o);x.append(np.load(RUN+f'map_shuf_{q}.npz')['E'][:,0,1])
s=np.concatenate(x,-1);t=np.nanmean(s,-1)/(np.nanstd(s,-1)/np.sqrt(s.shape[-1]));R['shuffled: largest |t| over 49 cells']=float(np.abs(t).max());R['shuffled: share |t|>2']=float((np.abs(t)>2).mean())
# look-ahead: scramble everything after a cut
S=load(m);A=signals(S);w0=core.wide;cut=S.Tc+4000
def bad(mm,syms):
    o_,T=w0(mm,syms)
    if mm==m:
        g=np.random.default_rng(1)
        for f in o_: o_[f][4001:]*=g.uniform(.5,2,o_[f][4001:].shape).astype('f4')
    return o_,T
core.wide=bad;S2=core.load(m);B=signals(S2);core.wide=w0
R['look-ahead: signals that change']=[k for k in A if not np.allclose(np.nan_to_num(A[k][cut]),np.nan_to_num(B[k][cut]),atol=1e-6)]
R['look-ahead: signals checked']=len(A)
json.dump(R,open(OUT+'controls_map.json','w'),indent=1);print(json.dumps(R,indent=1))
