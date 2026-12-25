"""REVIEW-A engine: MINT and MINT + 200-day from raw hourly prices, own program from SPEC. 6-hour steps."""
import numpy as np, pandas as pd, json, os
from numba import njit
X='/tmp/ext/'; END=pd.Timestamp('2025-07-01'); OUT='/home/user/mint/research/round4/review_a/out/'
def cut(s): s=s[s.index<END]; assert s.index.max()<END; return s
def hourly():
    a=pd.read_csv(X+'coinbase_btcusd_1h.csv',index_col=0,parse_dates=True).astype(float); b=pd.read_csv(X+'binance_btcusdt_1h.csv',index_col=0,parse_dates=True).astype(float)
    x=pd.concat([a[a.index<b.index[0]],b]); x.index=x.index.floor('h'); x=cut(x[~x.index.duplicated(keep='last')])
    g=pd.date_range('2015-07-20',END-pd.Timedelta('1h'),freq='h'); x=x.reindex(g); c=x.close.ffill(); p=c.shift(1).fillna(c); lo=x.low.fillna(c); lo=lo.where(lo>.6*np.minimum(p,c),np.minimum(p,c)); hi=x.high.fillna(c); return pd.DataFrame(dict(c=c,l=lo,h=hi))
def gold(kind='gcf'):
    f=X+'gold_gcf_daily.csv' if kind=='gcf' else '/tmp/e8/raw/y_GLD.csv'; g=pd.read_csv(f,index_col=0,parse_dates=True)['close'].astype(float); return cut(g[~g.index.duplicated()].dropna())
def bill(days): t=pd.read_csv(X+'dtb3.csv',index_col=0,parse_dates=True).DTB3; return pd.to_numeric(t,errors='coerce').ffill().reindex(days,method='ffill').values/36500
@njit(cache=True)
def ew(p,L):
    n=len(p); o=np.full(n,np.nan); v=-1.
    for i in range(1,n):
        r=p[i]/p[i-1]-1; v=r*r if v<0 else L*v+(1-L)*r*r; o[i]=v**.5
    return o
LAM=.5**(1/20)
@njit(cache=True)
def book(p,want,low,rule,band,cap,dd,cutb,mode):
    """mode 0 original, 1 FIRST (entry from zero always trades), 2 EVENT (entry, exit, switches of brake and 200-day state trade)"""
    n=len(p); w=np.zeros(n); e=pk=1.; h=0.; was=False; wb=False
    for i in range(n):
        if i: e*=1+h*(p[i]/p[i-1]-1); pk=max(pk,e)
        b=e<(1-dd)*pk; lo=rule<1 and low[i]; t=0.
        if want[i]>0: t=min(want[i]*(rule if lo else 1.)*(cutb if b else 1.),cap)
        go=abs(t-h)>band or (t==0 and h>0) or (rule<1 and lo!=was and t!=h)
        if mode>=1 and h==0 and t>0: go=True
        if mode==2 and b!=wb: go=True
        if go: h=t
        was=lo; wb=b; w[i]=h
    return w
def build(rule=.5,ma=200,goldk='gcf',fund=.03,mode=0,brake=.15):
    """returns frame on 6-hour steps t (start of step): wb, wg (in force), rb, lowb (lowest hourly low in the step / start), rg, sig vols, parts."""
    H=hourly(); days=pd.date_range('2015-07-21','2025-06-30'); m=pd.date_range(days[0],END,freq='6h'); c=H.c.copy(); c.index=c.index+pd.Timedelta('1h'); p=c.reindex(m).values; assert np.isfinite(p).all(); n=len(m)-1; q=p[:-1]
    W=np.zeros((4,n)); S=np.zeros(n)
    for h in range(4):
        x=q[h::4]; v=ew(x,LAM); s=np.zeros(len(x)); s[30:]=x[30:]>x[:-30]; want=np.nan_to_num(s*np.minimum(.4/(v*365**.5),1)); a=pd.Series(x).rolling(ma).mean().values; lo=np.nan_to_num(x<a)*np.isfinite(a)>0
        w=book(x,want,lo,rule,.2,.85,brake,.5,mode); S[h::4]=np.nan_to_num(v,nan=.04); W[h]=np.repeat(np.r_[0,w],4)[4-h:][:n]
    wb=W.mean(0); rb=p[1:]/p[:-1]-1; l=H.l.values[24:].reshape(-1,6).min(1); lowb=np.minimum(l/q-1,np.minimum(rb,0))
    g0=gold(goldk); cal=pd.date_range(g0.index[0],'2025-06-30'); gf=g0.reindex(cal).ffill(); sig=(gf.rolling(50).mean()>gf.rolling(200).mean()).reindex(g0.index).values; gv=ew(g0.values,LAM); k=g0.index>=days[0]
    gp=g0.values[k]; w=book(gp,np.nan_to_num(sig*np.minimum(.12/(gv*252**.5),1))[k],np.zeros(k.sum(),bool),1.,.2,.85,.15,.5,0); inforce=pd.Series(np.r_[0,w[:-1]],g0.index[k]).reindex(days).ffill().fillna(0).values
    gd=gf.reindex(days).values; rg=np.r_[0,gd[1:]/gd[:-1]-1]; pw=np.r_[0,inforce[:-1]]; sg=pd.Series(gv,g0.index).reindex(cal).ffill().reindex(days).values; ses=np.isin(days,g0.index); T=bill(days)
    if isinstance(fund,str): f=pd.read_csv(X+'binance_btcusdt_funding.csv',index_col=0,parse_dates=True).last_funding_rate; f=f.groupby(f.index.normalize()).mean()*3*365; F=f.reindex(days).fillna(.03).values
    else: F=np.full(len(days),fund)
    D=dict(days=days,t=m[:-1],wb=wb,rb=rb,lowb=lowb,sb=S,W=W,pw=pw,inforce=inforce,rg=rg,sg=sg,ses=ses,T=T,F=F,n=len(days),H=H,q=q); return D
def account(D,mult=1.,late=0,parts=False):
    """6-hour returns of MINT, whole account, all SPEC costs"""
    n=D['n']; wb=D['wb']; wb=np.r_[np.zeros(late),wb[:len(wb)-late]]; cb=(.0008+.02*D['sb'])*mult; cg=(.0032+.02*D['sg'])*mult
    b=.5*wb*D['rb']-.5*np.abs(np.diff(wb,prepend=0))*cb+.5*(-(wb-.75)*np.repeat(D['F'],4)/1460-.01/1460)
    r1=np.prod((1+D['rb']).reshape(-1,4),1)-1; w0=wb[::4]; pw=D['pw']; R=.5*w0*r1+.5*pw*D['rg']
    g=.5*pw*D['rg']+.5*((1-pw)*np.maximum(D['T']-.0025/365,0)-pw*.004/365)-.5*np.abs(np.diff(D['inforce'],prepend=0))*cg
    kr=.5*np.abs(w0*(r1-R))*cb[::4]+.5*np.abs(pw*(D['rg']-R))*cg*D['ses']; x=b.copy(); x[3::4]+=g-kr
    if parts: return x,b,g
    return x
def day(x): return np.prod((1+x).reshape(-1,4),1)-1
def mdd(r): e=np.cumprod(1+np.asarray(r)); return 100*float((1-e/np.maximum.accumulate(np.r_[1,e])[1:]).max())
def cagr(r,py=365): return 100*float(np.expm1(np.log1p(r).mean()*py))
def bse(x,L=91,B=2000,seed=5):
    """error of the mean, blocks"""
    x=np.asarray(x); n=len(x); c=np.r_[0,np.cumsum(x)]; i=np.random.default_rng(seed).integers(0,n-L+1,(B,n//L)); return float(((c[i+L]-c[i]).sum(1)/(n//L*L)).std())
if __name__=='__main__':
    for rule in(1.,.5):
        for gk in('gcf','gld'):
            D=build(rule,goldk=gk); r=pd.Series(day(account(D)),D['days']); a,b=r['2020':'2025-06-26'],r['2015-10':]; ex=a-D['T'][(D['days']>='2020')&(D['days']<='2025-06-26')]
            print(rule,gk,cagr(a),mdd(a),cagr(b),mdd(b),'Sharpe',a.mean()/a.std()*365**.5,ex.mean()/ex.std()*365**.5, 'vol',b.std()*365**.5)
