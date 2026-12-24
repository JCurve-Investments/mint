import sys
from adapt import *
ms=months(sys.argv[1],sys.argv[2])
for h in(4,8,24):
    for win in(6,12,24):
        for b in(.5,1.):
            print(line(f'adapt h{h} win{win} b{b} maker',mrun(ms,atgt(h,win),band=b)),flush=True)
print(line('adapt h8 win12 b.5 taker',run(ms,atgt(8,12),band=.5)))
print(line('adapt h24 win12 b1 taker',run(ms,atgt(24,12),band=1.)))
print(line('adapt h8 win12 b.5 maker rankiv',mrun(ms,atgt(8,12,mode='rankiv'),band=.5)))
for b in(.5,1.): print(line(f'Pmix_all ex0 b{b} maker',mrun(ms,mk(SG['Pmix_all'],'rank',0),band=b)));print(line(f'Pmix_all ex1 b{b} maker',mrun(ms,mk(SG['Pmix_all'],'rank',1),band=b)))
