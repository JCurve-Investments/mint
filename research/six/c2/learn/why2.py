"""the part of trend health common to all markets, and the value of perfect knowledge. After the exam"""
import sys; sys.argv=['x']; from h2 import *; import pickle
K_=pickle.load(open('/tmp/six_learner.pkl','rb'))[4]; zy=pd.read_pickle('/tmp/c2learn/zy.pkl').loc[1986:2024]
for l,c in(('others',[m for m in zy if K_[m]!='share']),('shares',[m for m in zy if K_[m]=='share'])):
    x=zy[c].mean(axis=1); x=x-x.mean(); print(l,'mean of all markets by year, spread',round(x.std(),2),'link with the year before',round(x.corr(x.shift(1)),2),'two before',round(x.corr(x.shift(2)),2),f'error about {1/len(x)**.5:.2f}, years {len(x)}')
for S,v,n in((.85,18.6,'Bitcoin half'),(.5,14.3,'gold half')):
    for s in(.16,.25,.38): per=(S*S+s*s)**.5-S; r2=s*s/(s*s+1/3); print(n,f'lasting spread of the ratio {s}: perfect knowledge worth {per*v:.2f} points, own results of the last three years {((S*S+s*s*r2)**.5-S)*v:.2f}')
