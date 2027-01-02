from world import *
import time; t0=time.time(); ev=np.argwhere(np.random.default_rng(77).random((N,D),dtype=np.float32)<1/3650)
J.N=N; S=J.share(); e,l,st=shares(); print('insured shares: reward %.2f swing %.3f, loss on the joint day %.3f'%(*st,l.mean())); e1,l1,s1=shares(put=False); print('plain: reward %.2f swing %.3f loss %.3f'%(*s1,l1.mean())); g=bonds(); print('bond rule reward and swing in the record',O.stats(g,.1)); M=pd.DataFrame(dict(p=O.cal(e),f=O.cal(e1),g=O.cal(g)),CAL).resample('ME').sum(); print('monthly links',M.corr().round(2).to_dict())
X,sw,i=cats(S,ev,S['f']); print('disaster bonds: yearly swing %.3f'%sw,i); w=np.cumprod(1+X+.02/365,1); print('own ten-year fall median/95 %.1f %.1f'%tuple(100*np.quantile((1-w/np.maximum.accumulate(w,1)).max(1),[.5,.95])),time.time()-t0)
