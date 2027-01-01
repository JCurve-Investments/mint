"""coverage of c: part of UNSEEN days 2017 on (and Bitcoin, gold) on which the lower bound allows a departure from E1"""
from run import *; P,K,S,C,M,F=pickle.load(open('/tmp/arch3.pkl','rb')); TR={m:P[m] for m in P if S[m]=='A'}; w=wts(TR,K)
for z in(0,1,1.64,2.33):
    O={y:celltab([(D[:T(f'{y-1}-12-31')],w[m]) for m,D in TR.items()],z) for y in range(2017,2026)}
    f=lambda D:np.mean(np.concatenate([np.isin(cells(D[D.index.year==y]),list(O[y])) for y in O if len(D[D.index.year==y])]))
    print(f'z {z}: UNSEEN {np.mean([f(P[m].loc["2017":]) for m in P if S[m]=="B"])*100:.0f}% of days, Bitcoin {f(M["btc"].loc["2019":])*100:.0f}%, gold {f(M["gold"].loc["2017":])*100:.0f}%; actions 2025 (0 out, 1 half more, 2 hold):',pd.Series(O[2025]).value_counts().to_dict())
