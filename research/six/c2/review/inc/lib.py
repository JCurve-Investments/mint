import hd,numpy as np,pandas as pd,os
NY,LN,BE,TK,HK='America/New_York','Europe/London','Europe/Berlin','Asia/Tokyo','Asia/Hong_Kong'
M={'spxusd':('index',NY,16,0,1),'nsxusd':('index',NY,16,0,1),'udxusd':('index',NY,16,0,1),'grxeur':('index',BE,17,30,1),'frxeur':('index',BE,17,30,1),'etxeur':('index',BE,17,30,1),'ukxgbp':('index',LN,16,30,1),'jpxjpy':('index',TK,15,0,1),'hkxhkd':('index',HK,16,0,1),
'wtiusd':('oil',NY,14,30,2),'bcousd':('oil',LN,19,30,2),'xauusd':('metal',NY,13,30,2),'xagusd':('metal',NY,13,25,4)}
for c in 'eurusd gbpusd usdjpy usdchf usdcad audusd nzdusd'.split(): M[c]=('currency',NY,15,0,1)
M['usdmxn']=('currency',NY,15,0,4)
G=['index','oil','metal','currency']; U={**{g:[g] for g in G},'three':G[:3]}
def days(a='2009-01-01',z='2025-03-21'): return pd.bdate_range(a,z)
def clock(x,D,m,off,key=None):
    """price 'off' minutes after the market's clock (negative = before)"""
    g,tz,h,mi,c=M[m] if key is None else key; 
    def f(D,h,mi): t=h*60+mi+off; D2=D+pd.Timedelta(days=t//1440); s=hd.at(x,D2,(t%1440)//60,(t%1440)%60,tz); s.index=D; return s
    if m=='jpxjpy' and key is None: 
        k=D<pd.Timestamp('2024-11-05'); return pd.concat([f(D[k],15,0),f(D[~k],15,30)])
    return f(D,h,mi)
def trades(x,m,z,key=None):
    D=days(z=z); C=clock(x,D,m,0,key); s=clock(x,D,m,-31,key); e=clock(x,D,m,-30,key)
    L=C.dropna(); pv=L.shift(1).reindex(D); pd_=pd.Series(L.index,L.index).shift(1).reindex(D); gap=(D.to_series()-pd_).dt.days; pv=pv.where(gap<=5)
    T=pd.DataFrame(dict(sig=1e4*np.log(s/pv),ret=1e4*np.log(C/e))).dropna(); T['ss']=(T.sig**2).rolling(60,min_periods=40).mean().shift(1)**.5; T['sr']=(T.ret**2).rolling(60,min_periods=40).mean().shift(1)**.5; return T.dropna()
def pos(T,f):
    if f=='F1': return np.sign(T.sig)
    if f=='F2': return np.sign(T.sig)*(T.sig.abs()>T.ss)
    return (T.sig/T.ss).clip(-2,2)
def book(TT,f,groups,k=1.,cost=None):
    B={}
    for g in groups: B[g]=pd.DataFrame({m:(pos(T,f)*T.ret-k*(M[m][4] if cost is None else cost)*pos(T,f).abs())/T.sr for m,T in TT.items() if M[m][0]==g}).mean(axis=1)
    return pd.DataFrame(B).mean(axis=1)
def st(b,n=252.):
    """Sharpe, t from monthly sums"""
    q=b.groupby(b.index.to_period('M')).sum(); n=len(b)/((b.index[-1]-b.index[0]).days/365.25); return b.mean()/b.std()*n**.5, q.mean()/q.std()*len(q)**.5
def bp(TT,f,groups,a=None,z=None):
    """mean bp per traded day, equal markets pooled, error from monthly sums"""
    R=pd.concat([(pos(T,f)*T.ret)[pos(T,f)!=0] for m,T in TT.items() if M[m][0] in groups]); W=pd.concat([pos(T,f).abs()[pos(T,f)!=0] for m,T in TT.items() if M[m][0] in groups]); R,W=R[a:z] if 0 else R[(R.index>=(a or '1900'))&(R.index<=(z or '2100'))],W[(W.index>=(a or '1900'))&(W.index<=(z or '2100'))]
    mu=R.sum()/W.sum(); e=(R-mu*W); q=e.groupby(e.index.to_period('M')).sum(); return mu,(q**2).sum()**.5/W.sum(),len(R)
