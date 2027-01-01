from lib import *
US=['spxusd','nsxusd','udxusd']
def tr2(x,Z,sig,out,sh=0):
    """sh = minutes the whole rule is moved (placebo)"""
    D=days(z=Z)
    def c(t): t+=sh; s=hd.at(x,D+pd.Timedelta(days=t//1440),(t%1440)//60,(t%1440)%60); s.index=D; return s
    C=c(960); L=C.dropna(); pv=(L.shift(1).reindex(D)).where((D.to_series()-pd.Series(L.index,L.index).shift(1).reindex(D)).dt.days<=5) if sig=='day' else c(900)
    e=c(965); o=c(out); ol=o.dropna(); i=np.searchsorted(ol.index.values,D.values,side='right'); ok=i<len(ol); i=np.minimum(i,len(ol)-1); X=pd.Series(np.where(ok,ol.values[i],np.nan),D); gap=(ol.index[i]-D).days; X=X.where(gap<=4)
    T=pd.DataFrame(dict(sig=1e4*np.log(C/pv),ret=1e4*np.log(X/e))).dropna(); T['ss']=(T.sig**2).rolling(60,min_periods=40).mean().shift(1)**.5; T['sr']=(T.ret**2).rolling(61,min_periods=40).mean().shift(2)**.5; return T.dropna()
def p2(T,side): p=-(T.sig/T.ss).clip(-2,2); return p.clip(lower=0) if side=='falls' else p
def bk2(TT,side,k=1.,long=False):
    o={}
    for m,T in TT.items(): p=p2(T,side); p=p*0+p.mean() if long else p; o[m]=(p*T.ret-k*p.abs())/T.sr
    return pd.DataFrame(o).mean(axis=1)
def bpp(TT,side,a='1900',z='2100'):
    R=pd.concat([p2(T,side)*T.ret for T in TT.values()]); W=pd.concat([p2(T,side).abs() for T in TT.values()]); k=(R.index>=a)&(R.index<=z); R,W=R[k],W[k]; mu=R.sum()/W.sum(); q=(R-mu*W); q=q.groupby(q.index.to_period('M')).sum(); return mu,(q**2).sum()**.5/W.sum()
