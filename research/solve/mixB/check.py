from sim import *
import time
# checks: levels, swings, links, no result of the mix
for w in (1,2):
  for pl in (1.14,1.10):
    t=time.time();W=World(n=2000,seeds=1,world=w,plan=pl)
    W.run([],grid=True);M,H,I,P,B=W.sample
    Wn=World(n=2000,seeds=1,world=w,plan=pl,loss=0.);X=gen(1000+(500 if w==2 else 0),2000,*Wn.args)
    G,D,Y,_,_=ev(*X,1.,0.,0.,0.,0.,0.,0.,0.,ML);print('world',w,'plan',pl,'half averages above bills',round(W.mub,4),round(W.mug,4))
    print(' no failures: growth %.4f +-%.4f fall %.3f losing %.3f'%(np.expm1(G.mean()),G.std()/2000**.5,np.median(D),Y.mean()))
    for i in (4,8,18):print('  size %.2f'%GR[i],np.round(summ(*W.grid[0][i]),4))
    yr=lambda A:A.reshape(-1,10,365).sum(2).ravel()
    for n_,A in dict(M=M,I=I,P=P,B=B).items(): print('  ',n_,'yearly mean %.4f swing %.4f'%(yr(A).mean(),yr(A).std()),end='')
    print();ys=np.array([yr(A) for A in (M,I,P,B)]);print(np.round(np.corrcoef(ys),3),'storm 34%% years: %.4f'%(yr(I)<-.31).mean(),'rare',W.rare,round(time.time()-t,1),'s')
