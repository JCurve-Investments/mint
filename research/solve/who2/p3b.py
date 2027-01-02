"""Shown only, after the look: is it one shared season?"""
import sys;sys.path.insert(0,"/home/user/mint/research/solve/who2")
from p3 import *
import p1
X={'btc':p1.x,'xrp':xr([0,1,2]),'eth':et([0,1,2])}
print('facts with each other\n',pd.DataFrame(X).loc['2016-07':].corr('spearman').round(2))
for a in X:
    print(a,{b:s(link(X[a],fwd(cm(b).PriceUSD),world(cm(b).PriceUSD),'2016-07')) for b in X})
# fast part in the three coins: less the last 90 days
for a in('xrp','eth'): w=world(cm(a).PriceUSD);print('fast part',a,s(link(X[a]-X[a].rolling(90).mean(),fwd(cm(a).PriceUSD),w,'2016-07')))
# planted check of the program: a made clue with a known link and a dead one
p=cm('xrp').PriceUSD;Y=fwd(p);g=np.random.default_rng(5);n=pd.Series(g.normal(size=len(Y)),Y.index).rolling(20).mean();n=n/n.std()
print('dead clue',s(link(n,Y,world(p),'2016')),' planted .10',s(link(.1*Y.rank().sub(Y.rank().mean()).div(Y.rank().std())+n,Y,world(p),'2016')))
