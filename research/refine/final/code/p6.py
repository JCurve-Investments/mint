"""Why Round III says MINT 24.8 / 12.6 and this round 25.2 / 11.2: gold future or the gold fund's own closes."""
from lib import *
G,Cp,H,_=FB.mixes(); O={}; M=real(.03); gl=H.X.gld(); gl=gl*np.exp(.004/365*(gl.index-gl.index[0]).days.values); M.pg=gl.reindex(M.days,method='ffill').values; M.dec=M.days.isin(gl.index); wg=H.X.gold_hold().reindex(M.days).fillna(0).values; FIN=dict(kap=.16,trig=.05,settle=1,fs=.0005,cfee=.0025,coll=2,every=24,off=0); T_=TBl[A:Z]
for n,wb in(('MINT',m1['wb']),('MINT + 200-day',m2['wb'])):
    for k,x in(('record costs',K.ledger(M,wb,wg,'recorded').total),('refined, safe form',run(M,wb,wg,**FIN)[1])): m=metrics(x[A:Z],T_); O[f'{n}, gold fund closes, {k}']=[m['cagr'],m['maxdd'],m['sharpe_over_cash']]
O['Round III series, MINT']=[metrics(FB.daily()['MINT'][A:Z],T_)[k] for k in('cagr','maxdd','sharpe_over_cash')]; print(clean(O)); save('p6',O)
