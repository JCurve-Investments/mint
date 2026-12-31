import os,json,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from scipy.special import ndtr as N
from scipy.optimize import brentq
R='/tmp/opt6/'; B2='/home/user/mint/research/bottle2/'; HERE='/home/user/mint/research/six/options/'; END=pd.Timestamp('2025-06-30'); LAM=.5**(1/20)
def fred(s): d=pd.read_csv(R+s+'.csv'); s=pd.Series(pd.to_numeric(d.iloc[:,1],errors='coerce').values,pd.to_datetime(d.iloc[:,0])).dropna(); return s[:END]
def px(m): return pd.read_csv(R+f'y_{m}.csv',index_col=0,parse_dates=True)[:END]
def base(a): return pd.read_csv(B2+f'base_{a}.csv',index_col=0,parse_dates=True)
def ewv(c,yr): r=np.log(c).diff(); return (r**2).ewm(alpha=1-LAM,min_periods=20,adjust=False).mean()**.5*yr**.5
def bs(F,K,s,t,cp='C'):
    """forward price, not discounted"""
    v=max(s,1e-4)*max(t,1e-9)**.5; d=np.log(F/K)/v+v/2; c=F*N(d)-K*N(d-v); return c if cp=='C' else c-F+K
def vega(F,K,s,t): v=max(s,1e-4)*max(t,1e-9)**.5; d=np.log(F/K)/v+v/2; return F*np.exp(-d*d/2)/np.sqrt(2*np.pi)*max(t,0)**.5
def spot_h():
    h=pd.read_csv('/tmp/ext/binance_btcusdt_1h.csv'); return h
def fall(x): e=np.r_[1,np.cumprod(1+np.asarray(x))]; return 100*float((1-e/np.maximum.accumulate(e)).max())
def growth(x,yr): return 100*yr*float(np.log1p(np.maximum(x,-.99)).mean())
