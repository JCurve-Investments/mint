from ridge import *
import itertools,sys
from s4sig import *
A,Bm=sys.argv[1],sys.argv[2];ms=months(A,Bm)
R=[]
for (n,sg),mode,ex,(b,e) in itertools.product(SG.items(),('rank','rankiv','top20'),(0,1),((.5,1),(1.,1),(1.5,1),(0,24),(.5,24))):
    o=run(ms,mk(sg,mode,ex),band=b*(1.5 if mode=='top20' else 1),every=e);R.append((stat(o)['sh'],min(stat(q)['sh'] for _,q in o.groupby(o.index.year)),line(f'{n} {mode} ex{ex} b{b} ev{e}',o)))
R.sort(key=lambda x:-x[0])
for r in R[:35]:print(r[2])
print('-- by worst year');R.sort(key=lambda x:-x[1])
for r in R[:15]:print(r[2])
print(len(R),'variants')
json.dump([r[2] for r in R],open(RUN+f's4_{A}_{Bm}.json','w'))
