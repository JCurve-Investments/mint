import numpy as np,pandas as pd,hashlib
END=pd.Timestamp('2025-07-01'); BB='/home/user/mint/research/bottle2/'
half=lambda c:'A' if int(hashlib.md5(c.encode()).hexdigest(),16)%2==0 else 'B'
LB=pd.read_csv(BB+'base_btc.csv',index_col=0,parse_dates=True); LG=pd.read_csv(BB+'base_gold.csv',index_col=0,parse_dates=True); LB=LB[LB.index<END]; LG=LG[LG.index<END]
TB=(LB.tb).reindex(pd.date_range('2015-10-01','2025-06-30')).ffill()
CO=('sideways','false','rally_decline')
def blk(x,by='M',yr=365.):
    """yearly mean in points and its error, sums by block (ratio form)"""
    x=x.dropna()
    if len(x)<20: return np.nan,np.nan,0
    g=x.groupby(x.index.to_period(by)); s,n=g.sum().values,g.size().values; m=s.sum()/n.sum(); k=len(s)
    return 100*yr*m,100*yr*np.sqrt(k/max(k-1,1)*((s-m*n)**2).sum())/n.sum(),k
def f(t,d=1): return f'{t[0]:+.{d}f} ({t[1]:.{d}f})'
def sharpe(x,by='M',yr=365.):
    x=x.dropna(); a=blk(x,by,yr); sd=100*x.std()*yr**.5; return (a[0]/sd,a[1]/sd,a[2])
def cond(x,L=LB,yr=365.): return {k:f(blk(x[x.index.isin(L.index[L[k].astype(bool)])],'Q',yr)) for k in CO}
def desc(x,yr=365.):
    x=x.dropna(); e=(1+x).cumprod(); m=x.groupby(x.index.to_period('M')).sum(); return dict(mean=f(blk(x,'M',yr)),sharpe=f(sharpe(x,'M',yr),2),risk=round(100*x.std()*yr**.5,1),fall=round(100*(1-e/e.cummax()).max(),1),worst_month=round(100*m.min(),1),worst_day=round(100*x.min(),1),days=len(x))
