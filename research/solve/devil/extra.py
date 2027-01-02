import sys; sys.path.insert(0,'/home/user/mint/research/solve/devil')
from a2c import *
o=run(); a=run(always=True); d=o.copy(); d['x']=o.x-a.x
for s in('2018-01-01','2022-01-01','2022-06-23'): print('rule less always held since',s,'%+.2f (%.2f)'%sm(d,s),'rule %+.2f always %+.2f'%(sm(o,s)[0],sm(a,s)[0]))
