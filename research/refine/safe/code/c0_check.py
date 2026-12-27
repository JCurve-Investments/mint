"""Checks of the ledger: against costlib, a made-up forced closing, no look-ahead."""
from safelib import *; O={}
for F in(.03,'actual'):
    M=real(F); m=mint(M); wb,wg=m['wb'],m['wg']
    for nm,mine,k in(('X',dict(flat=.025,coll=1),'best'),('own, flat cash',dict(flat=.125,coll=1),'best_outside'),('coins for the trend',dict(c='trend',flat=0.,coll=1),'coins_tbills'),('contracts',dict(c=0.,mu=1/3,tol=0.,every=1),'simple')):
        o,r=run(M,wb,wg,**mine); L=K.ledger(M,wb,wg,k); 
        for w,(a,b) in WIN.items(): O[f'{F} {nm} {w}']=36500*float((r[a:b]-L.total[a:b]).mean())
        print(F,nm,{w:round(O[f'{F} {nm} {w}'],3) for w in WIN},'orders a year',round(o.orders.sum()/M.n*365,1),'forced',o.forced.sum())
M=real(); m=mint(M); a,r=run(M,m['wb'],m['wg']); N=NS(**vars(M)); k=4*2500; N.p6=M.p6.copy(); N.p6[k+1:]*=3.; N.r6=np.diff(N.p6)/N.p6[:-1]; import safelib as Z
c,h,l=hours(M); 
b,q=run(N,m['wb'],m['wg']); O['earlier days unchanged when later prices change']=bool(np.allclose(r[:2499],q[:2499]))
H=(c.copy(),h.copy(),l.copy()); W0=np.zeros_like(m['wb']); G0=np.zeros_like(m['wg']); H[0][:]=1; H[1][:]=1; H[2][:]=1; H[1][k,2]=1.6; Y=NS(**vars(M)); Y.p6=M.p6*1.; Z._H[id(Y.p6)]=H; b,q=run(Y,W0,G0); O['planted +60% hour: forced closings, size']=[float(b.forced.sum()),float(b.forced_size.sum())]
H[1][k,2]=1.30; b,q=run(Y,W0,G0); O['planted +30% hour: forced closings']=float(b.forced.sum()); print({x:O[x] for x in list(O)[-3:]}); save('c0_check',O)
