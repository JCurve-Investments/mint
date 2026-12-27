"""rules2 with every switch off equals playground/rules.py, on made-up worlds and the past; each switch acts"""
import sys; sys.path.insert(0,'/home/user/mint/research/playground')
from rules2 import *; import pg
bad=0
for w in('fair_starts',pg.WORLDS[8],pg.WORLDS[-1]):
    M,x=pg.make(w,3,901,1.); c={};d={}
    for v in '2346':
        for s in({},dict(F1=1.),dict(F1=1.,C2=5.),dict(C1=5.)):
            a=one2(M,x,v,s|dict(refill=1),c)[0]; b=one3(M,x,v,s,d)[0]; bad+=np.abs(a-b).max()>1e-9
        b=one3(M,x,v,{},d)[0]
        for k,s in CAND.items():
            if np.abs(one3(M,x,v,s,d)[0]-b).max()<1e-9: print('no effect',w,v,k)
print('different',bad); assert not bad
