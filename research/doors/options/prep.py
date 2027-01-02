import sys; sys.path.insert(0,'/home/user/mint/research/doors/options'); sys.dont_write_bytecode=True
from olib import *; import os
for m in('spy','iwm','qqq'):
    o=[]
    for y in range(2008,2026):
        if os.path.exists(f'/tmp/optfull/{m}.{y}.ok'): o.append(prep(m,y)[1])
    P=pd.concat(o); P.to_pickle(f'/tmp/optfull/p_{m}.pkl'); E=P[:'2016']; print(m,len(P),'expiries a day, 2008-16: %.1f'%(len(E)/E.index.get_level_values(0).nunique()),flush=True)
