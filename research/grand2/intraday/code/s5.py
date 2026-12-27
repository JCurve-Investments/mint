import sys
from maker import *
from s4sig import mk,SG
ms=months(sys.argv[1],sys.argv[2])
for n,b in (('Pmix_all',.5),('Pmix_all',1.),('P96',.5),('P96_peer',.5)):
    t=mk(SG[n],'rank',1)
    print(line(f'{n} b{b} taker',run(ms,t,band=b)),flush=True)
    for kw in (dict(off=0.),dict(off=.0005),dict(off=.001),dict(off=.002),dict(off=0.,taker_after=6),dict(off=.0005,taker_after=11),dict(off=.0005,urgent=3.)):
        o=mrun(ms,t,band=b,**kw);print(line(f'{n} b{b} mk '+' '.join(f'{k[:5]}{v}' for k,v in kw.items()),o),'fill %.2f taker share %.2f'%(o.attrs['fill'],o.attrs['taker_share']),flush=True)
