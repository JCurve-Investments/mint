import sys
from adapt import *
ms=months('2021-01','2023-12')
P=lambda n,o:print(line(n,o),flush=True)
for h,win in((8,12),(24,12),(24,6)):
    for b in((.5,1.) if win==12 else (1.,)): P(f'adapt h{h} win{win} b{b} maker',mrun(ms,atgt(h,win),band=b))
for b in(.5,.75,1.): P(f'Pmix_all ex0 b{b} maker',mrun(ms,mk(SG['Pmix_all'],'rank',0),band=b));P(f'Pmix_all ex1 b{b} maker',mrun(ms,mk(SG['Pmix_all'],'rank',1),band=b))
P('P96 ex1 b0.5 maker',mrun(ms,mk(SG['P96'],'rank',1),band=.5));P('P96_peer ex0 b1 maker',mrun(ms,mk(SG['P96_peer'],'rank',0),band=1.))
P('Pmix_all ex1 rankiv b0.75 maker',mrun(ms,mk(SG['Pmix_all'],'rankiv',1),band=.75))
P('adapt h24 win12 rankiv b1',mrun(ms,atgt(24,12,mode='rankiv'),band=1.))
P('adapt h24 win12 b0.75',mrun(ms,atgt(24,12),band=.75))
P('adapt h24 win12 ex0 b1',mrun(ms,atgt(24,12,excl=0),band=1.))
P('adapt h24 win12 lam1 b1',mrun(ms,atgt(24,12,lam=1.),band=1.))
P('adapt h24 win12 b1 taker',run(ms,atgt(24,12),band=1.))
P('adapt h8 win12 b1.25 maker',mrun(ms,atgt(8,12),band=1.25))
