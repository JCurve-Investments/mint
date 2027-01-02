from b4 import *
M=world('blocks',.14); print('fixed',solve(lambda a:fixed(M,a,tb),5,1.))
for nm,kw in {'no band no cost no wait':dict(band=0,cost=0,lag=-1),'no band no cost':dict(band=0,cost=0),'no band':dict(band=0),'band 5%':dict(band=.05)}.items():
    a,z=solve(lambda d:paths(M,d,4,tb,**kw)[0],5,.35); print(nm,round(a,3),z,'turn',round(paths(M[:500],a,4,tb,**kw)[2],2),flush=True)
