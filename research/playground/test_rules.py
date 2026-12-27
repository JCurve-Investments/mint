"""python3 -B test_rules.py: all switches off or E alone = academy's engine, in the real past and made-up worlds"""
from rules import *
import worlds2
def go(M,x,tag):
    for v in '2346':
        for s in({},dict(E=.5),dict(ma=False),dict(brake=9.)):
            r=one(M,x,v,s,{})[0]; q=one2(M,x,v,s,{})[0]; d=np.abs(r-q).max(); assert d<1e-12,(tag,v,s,d)
        for k,c in C_.items(): q=one2(M,x,v,c,{})[0]; assert np.isfinite(q).all() and (k=='C2' or np.abs(q-one2(M,x,v,{},{})[0]).max()>0 or print('no effect',tag,v,k) is None)
    print('ok',tag)
for w,g in(('v_shape',1),('exchange_fails',2),('thin_markets',1),('late_and_dear',2),('false_breakouts',1)): go(*worlds2.make(w,g,3),w)
import run; calendar(RD); run.DT=len(RD); go(NS(**vars(REAL)),dict(mult=1.,late=0,bad=None,ev={},hurt=None),'real past')
