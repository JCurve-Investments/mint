import pandas as pd,numpy as np
d=pd.read_csv('/tmp/bn1m/worlds.csv'); print(d.h.nunique(),d.world.nunique()); out=[]
b=d[d.name=='E1'].set_index(['world','h'])
for n,g in d.groupby('name',sort=False):
    g=g.set_index(['world','h']); 
    for s,nm in ((True,'stress'),(False,'ordinary')):
        q=g[g.stress==s]; o=dict(name=n,kind=nm,ret=q.ret.mean(),fall=q.fall.mean())
        for c in('eq','eqfall','saved'):
            w=q.groupby('world')[c].mean(); m=q.groupby('mech')[c].mean(); o[c]=w.mean(); o[c+'_err']=max(w.std()/len(w)**.5,m.std()/2)
        o['mechs_plus']=int((q.groupby('mech').eq.mean()>0).sum()); out.append(o)
o=pd.DataFrame(out); o.to_csv('out_worlds.csv',index=False,float_format='%.3f'); print(o.round(2).to_string())
