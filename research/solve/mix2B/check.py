from sim import *
for w in (1,2):
  for pl in (1.14,1.10):
    W=World(world=w,plan=pl,noexch=1);X=W.draw(0);r=ev(*X,1.,0.,0.,0.,0.,0.,0.,0.,0.,ML)
    print(w,pl,'no failures growth %.4f +-%.4f'%(np.expm1(r[0].mean()),r[0].std()/2000**.5))
    W=World(world=w,plan=pl);X=W.draw(0);d=W.design();y=lambda A:A.reshape(-1,10,365).sum(2).ravel()
    c=d[6]*X[4]+X[5]-I6/365;A=np.array([y(X[0]),y(X[2]),y(X[3]),y(c)]);print(' yearly mean',np.round(A.mean(1)*100+np.array([0,RP*100,RB*100,0]),3),'swing',np.round(A.std(1)*100,2),'win factor %.3f'%d[6],'exchange loss a year %.3f'%(100*y(X[6]).mean()))
    print(np.round(np.corrcoef(A),3).tolist())
