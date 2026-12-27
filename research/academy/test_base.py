"""python3 -B test_base.py: with switches off my engine equals round4/final, in the real past and in made-up worlds."""
from base import *
def ok(n,c): print('ok  ' if c else 'FAIL',n); assert c,n
def cmp(M,tag):
    I=cand.allin(M); mx=lambda a,b:np.abs(np.asarray(a)-np.asarray(b)).max()
    for k,(ma,ev) in dict(m=(False,False),l=(True,False),e=(True,True)).items():
        J=inputs(M,ma,ev); ok(f'{tag} books {k}',mx(J.wb,I[k].wb)<1e-12 and mx(J.wg,I[k].wg)<1e-12 and mx(J.pg,I[k].pg)<1e-9 and (J.ses==I[k].ses).all() and mx(J.vb,I[k].vb)<1e-12)
        for kw in(dict(),dict(crash=0),dict(k=.9)): ok(f'{tag} ledger {k} {kw}',mx(ledger(M,J,**kw),eng.v2(M,I[k],**kw).values)<1e-9)
    ok(f'{tag} CORE',mx(core(M,inputs(M,True,False)),.6*eng.fundtrend(M,I['l']).r+.2*M.res+.1*M.ir+.1*M.kd)<1e-12)
    ok(f'{tag} CORE corrected brake',mx(core(M,inputs(M),ev=True),.6*eng.fundtrend(M,I['e'],ev=True).r+.2*M.res+.1*M.ir+.1*M.kd)<1e-12)
calendar(RD); cmp(NS(**vars(REAL)),'real'); calendar(CAL)
for w,g in(('neutral',1),('squeeze',2),('highvol',2),('whipsaw',1)): o,x=gen.make(w,g,3); cmp(finish(o,x),f'{w}{g}')
