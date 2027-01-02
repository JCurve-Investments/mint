import time; t0=time.time(); from simA import *
h=Hist(seed=99,N=2000); print('%.0fs'%(time.time()-t0)); print(h.info,h.sy,h.sm,h.catinfo['q'],'MEsw',MEsw,'hold share',h.hd,'on',h.on.mean(),PRs.mean(),'pair switches a year',(PRs.diff().abs().sum())/7.53)
for pl in h.E:
    E=h.mint(pl); print(pl,'E mean',365*E.mean(),'swing yr',ysw(E),'mon',msw(E),'max idle',h.held.mean(),h.held.max())
    P=h.payers(E,doubt=False,split=True); print(h.last,'mean',365*P.mean(),'swing',ysw(P)); m=np.stack([month(E).ravel()]+[month(h.cache[k]).ravel() for k in('cat','pair','me')]+[month(P).ravel()]); print(np.corrcoef(m).round(3)); print('sum check',abs(sum(h.cache[k] for k in('cat','pair','me'))-P).max())
print('%.0fs'%(time.time()-t0))
# evaluator against the old one
r=T/365+.5*E+P; x=Wd.meas(r); G,F,Y=ev(E,P,.5,1.,0.); print(x,100*(np.exp(np.median(G))-1),100*np.median(F),100*Y.mean())
