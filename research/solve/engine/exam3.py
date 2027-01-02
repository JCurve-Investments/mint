"""T4, opened once: funds that rank by cash flow, payout or several styles, less their index fund."""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine'); import names3
from d1lib import *
E0='/home/user/mint/research/solve/engine/'; D=T+'SEALED_multi/'; import os
rd=lambda s:(lambda q:q[~q.index.duplicated()])(pd.read_csv(D+s+'.csv',index_col=0,parse_dates=True).adj)
rep=lambda t,x:print('%-34s %.2f (%.2f) %d months'%(t,sr(x),err(x),len(x)))
def run(mult=1):
    L={}
    for s,(st,b) in names3.MULTI.items():
        if not(os.path.exists(D+s+'.csv') and os.path.exists(D+b+'.csv')): continue
        p=pd.concat([rd(s),rd(b)],axis=1,join='inner').dropna(); r=p.pct_change().dropna(); r=r[(r.abs()<.25).all(axis=1)]; a,m=r.iloc[:,0],r.iloc[:,1]
        a5,m5=a.rolling(5).sum(),m.rolling(5).sum(); be=(a5.rolling(252,min_periods=200).cov(m5)/m5.rolling(252,min_periods=200).var()).shift(2); h=a-be*m-.01*mult/252*be
        me=h.index.to_series().groupby(h.index.to_period('M')).transform('last')==h.index
        w=(.1/252**.5/h.rolling(126,min_periods=100).std()).clip(upper=4); w=w.where(me).ffill().shift(1); L[s]=(w*h-.0005*mult*(w.diff().abs()*2).fillna(0)).dropna()
    X=pd.DataFrame(L); return X[X.notna().sum(axis=1)>=4]
if __name__=='__main__':
    X=run(); mo=lambda x:x.resample('ME').sum(); x=X.mean(axis=1); print('from',x.index[0].date(),'funds',X.shape[1]); rep('T4 main, net',mo(x)); rep('  since 2015',mo(x)['2015':]); rep('  before 2015',mo(x)[:'2014']); rep('  doubled cost',mo(run(2).mean(axis=1))); rep('  nothing for the fund sold, no spread',mo(run(0).mean(axis=1)))
    for k in('cash','payout','multi'): rep('  '+k,mo(X[[c for c in X if names3.MULTI[c][0]==k]].mean(axis=1).dropna()))
    for k in sorted({v[1] for v in names3.MULTI.values()}):
        c=[c for c in X if names3.MULTI[c][1]==k]
        if c: rep('  less '+k+' x%d'%len(c),mo(X[c].mean(axis=1).dropna()))
    s=pd.Series({c:sr(mo(X[c].dropna())) for c in X}); print('funds above zero %d of %d'%((s>0).sum(),len(s))); x.to_csv(E0+'daily_T4.csv')
