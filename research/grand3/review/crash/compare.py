"""Fill by fill against the team's own fill lists (their functions, read only)."""
import sys;sys.dont_write_bytecode=True;sys.path.insert(0,'/home/user/w/r/research/grand3/crash/code')
from confirm import *
W='/home/user/w/run/r3/rev_crash/work/'
for k in sys.argv[1]:
    D={dep:load_(k,dep) for dep in(.08,.16)};out=[]
    for f in('base','C'):
        F=base(D[.08]) if f=='base' else [leg(D[dep],ex,w,cap) for dep,ex,w,cap in FORMS[f]]
        for l,x in enumerate(F):
            r=x[0][['sym','ts','e','ref','g','nset']].copy();r['net']=x[2];r['w']=x[1];r['form']=f;r['leg']=0 if f=='base' else l;r['J']=x[4];out.append(r)
    r=pd.concat(out);r['t']=r.ts//60000;r.to_parquet(W+f'theirs_{k}.parquet');print(k,r.groupby(['form','leg']).size().to_dict())
