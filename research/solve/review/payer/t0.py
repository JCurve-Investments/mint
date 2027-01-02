from sim import *
import time
m=bonds();print('bond',len(m),m.index[0],m.std()*12**.5,m.mean()*12)
for p in(.10,.14):
    t=time.time();W=World(p);print('PLAN',p,W.mu,np.round(W.cov,4).tolist(),'vd',W.vd**.5,'sd disaster yr',float(W.X[:,:,2].astype(np.float64).reshape(4000,10,365).sum(2).std()),float(np.quantile(W.X[:,:,2].astype(np.float64).reshape(4000,10,365).sum(2),.02)),float(W.X[:,:,2].mean()*365),float(W.X[:,:,3].mean()*365),time.time()-t)
    print('fused full',stats(W.X,[.5,.5,0,0]),'.52',stats(W.X,[.26,.26,0,0]));print('formula',W.formula((1,1,1,1)))
    show(W,[.16,.5,.2,0],'D3b stated');show(W,[.16,.5,0,0],'its halves only')
    show(W,W.sized((1,1,1,0)),'D3b formula');show(W,W.sized((1,1,0,0)),'free halves')
    show(W,W.sized((1,1,1,1)),'D3 formula')
    print(time.time()-t)
