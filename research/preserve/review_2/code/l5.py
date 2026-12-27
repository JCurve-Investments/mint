import os,sys; os.environ['NUMBA_CACHE_DIR']='/tmp/rv2/nbl'; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/preserve/learn2')
from two import *
lab.ready(); S=P1|dict(dl=1)
for b in 'ABC':
    a=[];c=[];z=[]; m=[]
    for s in range(64000,64250):
        r=lab.world(b,'none',s)[0]
        for rl,o,l in (('P1',P1,a),('D',S,c)):
            E=100*soft2.run(r,**o)[4]; d=np.abs(np.diff(E,axis=0)); f=int(np.searchsorted(np.cumsum(r[1]>0),100))+3; l.append((d.max()>8,d[f:].max()>8,d[f:].max()))
    print(b,'share over 8, all / after the first 100 held days / largest: P1',np.round([np.mean([x[0] for x in a]),np.mean([x[1] for x in a]),max(x[2] for x in a)],3),'D',np.round([np.mean([x[0] for x in c]),np.mean([x[1] for x in c]),max(x[2] for x in c)],3))
# ceiling by asset: perfect learner, account gain, own simple formula on version 6's real book for a spread tau (one-lesson best-of cuts after costs)
