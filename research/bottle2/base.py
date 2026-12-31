"""BOTTLE-2 shared base: the two engines' daily returns on the real past, T-bills, and hindsight labels of the three weak conditions. Labels are for JUDGING only, never for deciding."""
import sys; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']
from spec import *; import real
def engines():
    O={}
    for a,W in(('btc',real.btc()),('gold',real.gld())):
        w,V=weights(W); r,l=one(W,w['E1'],V); d=pd.DatetimeIndex(W['days']); k=PPD[a]; O[a]=pd.DataFrame(dict(close=W['p'][:-1][::k][:len(r)],e1=r,low=l,held=w['E1'].reshape(-1,k).mean(1)[:len(r)],tb=(W['ir']/YR[a])[:len(r)]),index=d[:len(r)])
    return O
def labels(X,a):
    c=np.log(X.close); q=c.index.to_period('Q'); L=pd.DataFrame(index=X.index); r=c.shift(-1)-c; sd=r.groupby(q).transform('std')*r.groupby(q).transform('count')**.5; mv=r.groupby(q).transform('sum')
    L['sideways']=(mv.abs()<.5*sd)
    # false breakouts: whole holding spells of the engine that ended in a loss
    h=X.held>.05; s=(h!=h.shift()).cumsum(); L['false']=h&((X.e1-X.tb).groupby(s).transform('sum')<0)
    # decline with violent rallies: under the 200-day average at the quarter's start or falling quarter, and a rise from a low within it of over 20% (gold 6%)
    up=.18 if a=='btc' else .06; ral=c.groupby(q).transform(lambda x:(x-x.cummin()).max()); L['rally_decline']=(mv<0)&(ral>up)
    return L
if __name__=='__main__':
    E=engines()
    for a,X in E.items():
        L=labels(X,a); i=X.index>=('2015-10-01' if a=='btc' else '2006-01-01'); X[i].join(L[i]).to_csv(f'/home/user/mint/research/bottle2/base_{a}.csv'); y=YR[a]; print(a,'all',round(100*y*np.log1p(X.e1[i]).mean(),1),{k:(f'{100*L[k][i].mean():.0f}% of days',f'{100*y*np.log1p(X.e1[i][L[k][i]]).mean():+.1f}',f'hold {100*y*np.log(X.close).diff().shift(-1)[i][L[k][i]].mean():+.0f}') for k in L})
