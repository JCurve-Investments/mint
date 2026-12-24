"""Devil's Advocate A: own rebuild of best MINT from raw prices. Imports no team code. Data end 30 June 2025."""
import numpy as np, pandas as pd, json, os
V='/tmp/e8/raw/fund1_verify/'; END=pd.Timestamp('2025-07-01')
def cut(x): return x[x.index<END]
def prices():
    a=cut(pd.read_parquet(V+'cb.parquet')).c; b=cut(pd.read_parquet(V+'bn.parquet')).c4
    s=pd.concat([a[:'2017-08-17 03:00'],b]).astype(float); s.index=s.index+pd.Timedelta(hours=1)
    return s[~s.index.duplicated()].reindex(pd.date_range('2015-01-02','2025-06-30 18:00',freq='h')).ffill()
def gold(): return cut(pd.read_parquet(V+'y_GCF.parquet')).close.dropna().astype(float)
def bills():
    d=cut(pd.read_csv(V+'dtb3.csv',index_col=0,parse_dates=True)).iloc[:,0]; return pd.to_numeric(d,errors='coerce').dropna().reindex(pd.date_range('2000-01-01','2025-06-30')).ffill()/100
def evol(r,hl=20):
    a=1-.5**(1/hl); out=np.full(len(r),np.nan); v=np.nan
    for i,x in enumerate(r):
        if x==x: v=x*x if v!=v else (1-a)*v+a*x*x
        out[i]=v
    return np.sqrt(out)
def book(raw,ret,cap=.85,band=.2,trig=.15,netbrake=False,cost=None,income=None,halfafter=False,fac=.5):
    """raw[i]: wanted size before cap, known and filled at i; earns ret[i+1]. Brake: peak-to-now of the book's own profit."""
    n=len(raw); w=np.zeros(n); h=0.; e=pk=1.
    for i in range(n):
        if i: e*=1+h*ret[i]+((.75-h)*.03/365-.01/365 if netbrake and isinstance(income,str) else (1-h)*income[i] if netbrake and income is not None else 0)
        pk=max(pk,e); low=trig is not None and e<=pk*(1-trig)
        x=min(cap,raw[i])*(fac if low else 1) if halfafter else min(cap,raw[i]*(fac if low else 1))
        if (x==0 and h!=0) or abs(x-h)>band:
            if netbrake and cost is not None: e*=1-abs(x-h)*cost[i]
            h=x
        w[i]=h
    return w
def btc_weights(H,start='2015-07-20',look=30,tv=.4,hours=(0,6,12,18),log=False,**k):
    W={}
    for h in hours:
        q=H[H.index.hour==h][start:]; r=q.pct_change().values; dv=evol(np.log1p(r) if log else r); raw=np.where((q>q.shift(look)).values&np.isfinite(dv),np.minimum(1,tv/(dv*365**.5)),0.)
        W[h]=pd.Series(book(np.nan_to_num(raw),np.nan_to_num(r),cost=np.nan_to_num(.0008+.02*dv),income='btc',**k),q.index)
    return pd.DataFrame(W)
def gold_weights(g,start='2014-09-29',fast=50,slow=200,tv=.12,always=False,log=False,T=None,**k):
    c=g.resample('D').last().ffill(); on=(c.rolling(fast).mean()>c.rolling(slow).mean()); g2=g[start:]; r=g.pct_change(); dv=pd.Series(evol(np.log1p(r.values) if log else r.values),g.index)
    raw=pd.Series(np.minimum(1,tv/(dv*252**.5)),g.index)*(1. if always else on.reindex(g.index).astype(float)); raw=raw.shift(1)   # known the session before, filled at this close
    days=g2.index.to_series().diff().dt.days.fillna(0).values; return pd.Series(book(np.nan_to_num(raw[g2.index].values),np.nan_to_num(r[g2.index].values),cost=np.nan_to_num(.0032+.02*dv[g2.index].values),income=None if T is None else (T.shift(1).reindex(g2.index).values-.0025)*days/365,**k),g2.index),dv[g2.index]
def account(H,g,T,WB,WG,dvg,cm=1.,parts=False):
    """published convention: free daily reset, flat funding"""
    p6=H[H.index.hour%6==0]['2015-07-20':]; r6=p6.pct_change().fillna(0); d=(p6.index-pd.Timedelta(hours=6)).normalize(); x=0; c=0; e=0; nb=WB.shape[1]
    for h in WB:
        w=WB[h].dropna(); q=H[H.index.hour==h][w.index[0]:]; dv=pd.Series(evol(q.pct_change().values),q.index); k=(w.diff().abs().fillna(w.iloc[0])*(.0008+.02*dv.fillna(0))).reindex(p6.index).fillna(0); held=w.reindex(p6.index).ffill().shift(1).fillna(0)
        x=x+(held*r6).groupby(d).sum()/nb; c=c+cm*k.groupby(d).sum()/nb; e=e+held.groupby(d).mean()/nb
    b=x-c+(.75-e)*.03/365-.01/365
    rg=g.pct_change(); D=pd.date_range(WG.index[0],WG.index[-1]); w=WG.reindex(D).ffill().shift(1).fillna(0); go=(WG.shift(1)*rg).reindex(D).fillna(0)-cm*(WG.diff().abs()*(.0032+.02*dvg)).reindex(D).fillna(0)+(1-w)*(T.shift(1).reindex(D)-.0025)/365
    o=pd.DataFrame(dict(b=b,g=go,eb=e,eg=w,xb=x-c)).dropna(); o['r']=.5*o.b+.5*o.g; return o
def st(r,a='2020-01-01',z='2025-06-26'):
    r=r[a:z]; e=np.cumprod(1+r.values); return dict(cagr=round(100*(e[-1]**(365/len(r))-1),2),sharpe=round(r.mean()/r.std()*365**.5,3),fall=round(100*(e/np.maximum.accumulate(np.r_[1,e])[1:]-1).min(),2),vol=round(100*r.std()*365**.5,2))
def put(k,v):
    f='/home/user/mint/research/fundamental/devil/a/checks_a.json'; o=json.load(open(f)) if os.path.exists(f) else {}; o[k]=v; json.dump(o,open(f,'w'),indent=1,default=float)
def boot(x,L=91,B=4000,ppy=365):
    x=np.asarray(x,float); n=len(x); C=np.r_[0,np.cumsum(x)]; a=np.random.default_rng(7).integers(0,n-L+1,(B,n//L)); return 100*ppy*x.mean(),100*ppy*((C[a+L]-C[a]).sum(1)/(n//L*L)).std()
