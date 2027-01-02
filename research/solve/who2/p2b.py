import sys;sys.path.insert(0,'/home/user/mint/research/solve/who2')
from p1 import *
g=np.random.default_rng(1)
# 12 lines looked at together: in and out, small / middle / large / all, large less small, net small, net large, swept... as in the first report's list
c=lambda q:clue(R[q].sum(axis=1)); I,M,G_,AL=[0,1,2],[3,4,5,6],[7,8,9],list(range(10)); o=lambda q:[i+24 for i in q]
Z=pd.DataFrame({'in_small':c(I),'in_mid':c(M),'in_large':c(G_),'in_all':c(AL),'out_small':c(o(I)),'out_mid':c(o(M)),'out_large':c(o(G_)),'out_all':c(o(AL))})
Z['L-S in']=Z.in_large-Z.in_small;Z['L-S out']=Z.out_large-Z.out_small;Z['net_small']=Z.in_small-Z.out_small;Z['net_large']=Z.in_large-Z.out_large
d=pd.concat([Z,y.rename('y'),W],axis=1).loc['2012':'2025-06-30'].dropna();n=len(d);X=np.c_[np.ones(n),rk(d[W.columns].values)];E=res(rk(d[Z.columns].values),X);e=res(rk(d[['y']].values),X)[:,0];E/=np.sqrt((E**2).sum(0));e/=np.sqrt(e@e);V=E.T@e
S=np.array([np.roll(E,k,0).T@e for k in g.integers(60,n-60,4000)])
print('12 lines',dict(zip(Z.columns,V.round(3))));print('errors',S.std(0).round(3))
v=V[0];print('in_small: one try p one-sided',(S[:,0]>=v).mean(),' best of 12 one-sided',(S.max(1)>=v).mean(),' two-sided',(abs(S).max(1)>=v).mean(),' eff. independent lines',round(np.log(1-(abs(S).max(1)>=.06).mean())/np.log(1-(abs(S[:,0])>=.06).mean()),1))
from math import erf,sqrt
z=v/max(S[:,0].std(),.032);p1=1-.5*(1+erf(z/sqrt(2)))
for m in(1,4,12,30,100,200): print('best of',m,'idle clues as good: chance',round(1-(1-p1)**m,3))
for tau in(.02,.03,.04): print('prior swing of true links',tau,'shrunk link',round(v*tau**2/(tau**2+.032**2),3))
# slow or fast?
s0=np.log(small.rolling(7).sum()+1)
for k in(30,90,180):
    f=(s0-s0.rolling(k).mean())/s0.rolling(k).std(); print('clue against its last',k,'days',s(link(f.clip(-3,3).shift(1),y,W)))
sl=x.rolling(90).mean(); print('slow part (90-day mean)',s(link(sl,y,W)),' fast part',s(link(x-sl,y,W)))
a=x.loc['2012':].dropna();rho=[a.autocorr(k) for k in(1,7,30,60,90)];print('clue persistence 1,7,30,60,90 days',np.round(rho,2)); print('sign changes of the clue',int((np.sign(a).diff()!=0).sum()))
r=p.pct_change();x1=x;
for h in(1,5,10,20,40): print('horizon',h,s(link(x,fwd(p,h),W)))
# does the crowd come after the rise? clue on earlier and later moves
l=np.log(p);print('link of the clue with moves',{k:round(link(x,(l.shift(-k+5)-l.shift(-k))*-1 if 0 else (l.shift(k-5 if k>=5 else 0)-l.shift(k)),None,nshift=20)[0],2) for k in(5,10,20,30,60,90)})
