import sys;sys.path.insert(0,'/home/user/mint/research/solve/who2')
from p4 import *
T=table();l=np.log(cm('btc').PriceUSD)
for n in'LSA':
    a=zz(I(T,n,k=1));print(n,{k:round(pd.concat([a,l.diff(k)],axis=1).loc['2016':].dropna().corr('spearman').iloc[0,1],2) for k in(1,5)},'two halves of a day',round(pd.concat([I(T,n,(h,),1) for h in(0,1)],axis=1).dropna().corr('spearman').iloc[0,1],2))
