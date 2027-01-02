import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from scipy.special import ndtr as N
Z='2025-06-30'
def bs(F,K,v,T,c): s=np.maximum(v*np.sqrt(np.maximum(T,1e-9)),1e-6); d=np.log(F/K)/s+s/2; C=F*N(d)-K*N(d-s); return np.where(c,C,C-F+K)
def dl(F,K,v,T,c): s=np.maximum(v*np.sqrt(np.maximum(T,1e-9)),1e-6); d=np.log(F/K)/s+s/2; return N(d)-np.where(c,0.,1.)
def vega(F,K,v,T): s=np.maximum(v*np.sqrt(T),1e-6); d=np.log(F/K)/s+s/2; return F*np.exp(-d*d/2)/(2*np.pi)**.5*np.sqrt(T)
def ivol(p,F,K,T,c):
    a=np.full(len(K),.01); b=np.full(len(K),4.)
    for _ in range(40): h=(a+b)/2; lo=bs(F,K,h,T,c)<p; a=np.where(lo,h,a); b=np.where(lo,b,h)
    return (a+b)/2
def under(m):
    U=pd.read_parquet(f'/tmp/opt/{m}.U.ok'); U.index=pd.to_datetime(U.date); U=U.sort_index(); U=U[~U.index.duplicated()][:Z]; S=U.close.astype(float)
    if m=='iwm':                                                              # no dividends in this file: a flat 1.25% a year, as the reviewer did
        r=S.pct_change()+.0125/252
    else: r=(S*U.split_coefficient.astype(float).fillna(1)+U.dividend_amount.astype(float).fillna(0))/S.shift(1)-1
    return S,r
def bills(i): t=pd.to_numeric(pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce').dropna()/100; return t.reindex(i,method='ffill').shift(1).bfill()
def prep(m,y):
    """per day and expiry: forward, volatility at the price; and clean quotes joined to them"""
    S,_=under(m); rf=bills(S.index); D=pd.read_parquet(f'/tmp/optfull/{m}.{y}.ok'); D=D[D.date.isin(S.index)].drop_duplicates(['date','expiration','strike','call']); D['n']=(D.expiration-D.date).dt.days; g=D[(D.n>0)&(D.ask>D.bid)].copy(); g['S']=g.date.map(S).astype(float); g['mid']=(g.bid.astype(float)+g.ask)/2; h=g[(g.bid>0)&((g.strike/g.S-1).abs()<.2)]
    k=['date','expiration','strike']; p=h[h.call][k+['mid','n','S']].merge(h[~h.call][k+['mid']],on=k,suffixes=('c','p')); p['a']=(p.midc-p.midp).abs(); c=p.groupby(['date','expiration']).size(); p=p.loc[p.groupby(['date','expiration']).a.idxmin()]; p['T']=p.n/365; p['df']=np.exp(-p.date.map(rf)*p['T']); p['F']=p.strike+(p.midc-p.midp)/p.df; p=p.set_index(['date','expiration']); p=p[(c.reindex(p.index)>=3)&((p.F/p.S-1).abs()<.01+.07*p['T'])&((p.strike/p.F-1).abs()<.06)]
    x=[ivol((p['mid'+s]/p.df).values,p.F.values,p.strike.values.astype(float),p['T'].values,s=='c') for s in 'cp']; p['atm']=(x[0]+x[1])/2; p=p[(p.atm>.03)&(p.atm<2)][['n','F','atm','S','df','T']]
    return D[['date','expiration','strike','call','bid','ask','n']],p
