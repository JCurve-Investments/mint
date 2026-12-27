import pickle,pandas as pd
exec(open('/tmp/rv2/cmp2.py').read().split("print('switch")[0]); c=D[D.o_cl>0]
print(c.assign(on=c.o_end<0,rn=c.r_end<0,sn=c.s_end<0,rl=c.r_end<c.o_end-.05,m=c.r_cl>1).groupby('delay')[['on','rn','sn','rl','m']].agg(['sum','count']).to_string())
print(c[(c.delay==24)&(c.r_cl>1)][['J','after','vol','r_cl','r_day']].describe().to_string())
