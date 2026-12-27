import sys; sys.argv=['x','0']; sys.path.insert(0,'/home/user/mint/research/round4/plan/code'); from s7_assume import *
for m,s in((14.,4.6),(12.,4.7)): x=go(B=6000,mid=m,sd=s)['MINT refined'][:,0]; print(m,'realised 5.5 y quantiles 5,25,50,75,95',np.quantile(x,[.05,.25,.5,.75,.95]).round(1))
rng=np.random.default_rng(0); n=X0['m'].size; X={k:v for k,v in X0.items() if k!='days'}; sd=.15/365**.5; X['m']=rng.standard_normal(n)*sd+.0003+X['tb']; X['rm']=np.ones(n)
r=go(B=3000,sd=.001,mid=10,X=X,NLs=['MINT refined'],cheap=0.)['MINT refined']; y=rng.standard_normal((3000,3650))*sd; e=np.cumsum(y+np.log(1.1)/365,1); u=np.maximum(np.maximum.accumulate(e,1),0); print('planted: growth %.2f, fall 10y %.2f; direct %.2f'%(np.median(r[:,2]),np.median(r[:,3]),np.median(100*-np.expm1(-(u-e).max(1)))))
