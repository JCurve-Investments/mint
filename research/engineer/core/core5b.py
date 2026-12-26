import sys; sys.path.insert(0,'/home/user/mint/research/round4/final/code'); sys.dont_write_bytecode=True
from sim import *
M=world(); S=shapes(M); SG=np.round(np.arange(0,1.001,.04),2)
for sd in(4.6,5.8):
    for c in (0,.4,1.):
        o=run(S,[dict(E=s,cheap=s,crash=c) for s in SG],B=4000,mid=14.,sd=sd); f=np.maximum.accumulate(np.median(o[:,:,1],1)); r=np.median(o[:,:,0],1); print(sd,'crash dollars',10*c,[round(float(np.interp(t,f,r)),1) if t>=f[0] else None for t in(1,2,3,5,7.5,10)])
