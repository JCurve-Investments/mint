"""A and DECIDER in worlds with single days shuffled: is their gain memory inside the 60-day blocks?"""
import sys; sys.path[:0]=['/home/user/mint/research/six/learner']; from worlds import *
g=np.random.default_rng(78); N=2000; ix1=g.integers(0,len(Z0),(N,n)); ix60=draw(602)
for lab,ix in(('60-day blocks',ix60),('single days',ix1)):
    for kind in KIN:
        e=Z0[ix]+ratios(kind)*sd/Y; F=e[:,:,0]+IR; xF=F-IR; s=f'{lab:14s} {kind:11s}'
        K=decider(xF); RD=K*F+(1-K)*IR-COST*np.abs(np.diff(K,axis=1,prepend=1)); RA=np.array([share(np.c_[F[i],np.full(n,IR),e[i,:,1]+IR,.5*e[i,:,0]+IR,e[i,:,2]+IR])[0] for i in range(N)])
        for nm,R in(('A',RA),('DECIDER',RD)):
            x=R-IR; u=xF.std(1).mean()/x.std(1).mean(); d=100*Y*(u*x.mean(1)-xF.mean(1)); s+=f' | {nm} {d.mean():+.2f} ({d.std()/N**.5:.2f})'
        print(s)
