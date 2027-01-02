import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/doors/review')
from f5 import *
F=lambda t:'%+.3f (%.3f)'%t; y=fwd()
V=U.drop(columns=['prem','night']); print('without the two repairs of failed forms (premium R1, 60-day night)',F(link(pool(V,4),y)),'2016 on',F(link(pool(V,4),y,'2016')))
W=U[['prem','night','vix']]; print('only premium, night, VIX',F(link(W.mean(axis=1).where(W.notna().sum(axis=1)>=2),y)),'| the other six',F(link(pool(U.drop(columns=['prem','night','vix']),3),y)))
V=U[['real','dollar','crowd','vix','wgc','funds','flow']]
# the five main forms that had been written as gold clues before bottle2 (to 2015 / 2016 on)
V=U[['real','dollar','crowd','vix','wgc','funds']]; print('six p226 clues',F(link(pool(V,4),y)))
# worth with the author's scaling, own ledger
B=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True); BT=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True)
wb_=(1+BT.e1-BT.tb).cumprod().reindex(B.index,method='ffill'); bt=(wb_.shift(-1)/wb_-1).fillna(0)
def go(u,cost,lag=1,cap=1.,full=False):
    x=(u/u.expanding(250).std()).clip(-1.5,1.5).shift(lag).reindex(B.index).fillna(0); h=(B.held*(1+.5*x)).clip(upper=cap); r=B.close.shift(-1)/B.close-1-B.tb; f=lambda h:(h*r-cost*h.diff().abs()).fillna(0); a,b=f(B.held)['2007':],f(h)['2007':]; b=b*a.std()/b.std(); O=[]
    for p,q in((a,b),((.5*a+.5*bt)['2015-10':],(.5*b+.5*bt)['2015-10':])):
        q=q*p.std()/q.std(); d=q-p; k=(d.index.year*12+d.index.month-1)//3; s=pd.concat([p,q],axis=1).groupby(k).agg(['sum',lambda z:(z*z).sum(),'size']).values; R=np.random.default_rng(4); z=s[R.integers(0,len(s),(2000,len(s)))].sum(1); g=lambda s:(s[...,3]/s[...,5]/np.sqrt(s[...,4]/s[...,5]-(s[...,3]/s[...,5])**2)-s[...,0]/s[...,2]/np.sqrt(s[...,1]/s[...,2]-(s[...,0]/s[...,2])**2))*p.std()*25200; O.append('%+.2f (%.2f)'%(g(s.sum(0)),g(z).std()))
    return O
print('worth gold half, MINT: ',go(u,.0005),'double',go(u,.001),'two days late',go(u,.0005,2)); u4=pd.read_pickle('/tmp/rv/f4.pkl'); c4=u4-u4.expanding(250).mean(); print('F4 centred',go(c4,.0005),'double',go(c4,.001)); print('F5 no repairs',go(pool(U.drop(columns=['prem','night']),4),.0005))
# what link would be expected if the best of k clues were kept: null draws with the clues' own spread
R=np.random.default_rng(9); e=np.array([link(U[k],y)[1] for k in U])
print('mean single link',np.mean([link(U[k],y)[0] for k in U]).round(4))
