"""BLIND power only: how large is the error of 'part of the Bitcoin half on the five most traded other contracts of last month' against E1? No mean return is printed."""
import sys; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']
import numpy as np,pandas as pd; from spec import *
d=pd.read_pickle('/tmp/bk/um/d.pkl').astype(float)[:'2025-06-29']; dv=pd.read_pickle('/tmp/bk/um/dv.pkl').astype(float)[:'2025-06-29']; print('daily table',d.shape,d.index[0].date(),d.index[-1].date(),'ended before the close',int((d.iloc[-1].isna()).sum()))
B=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True); G=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True)
bad=('BTC','USDC','BUSD','TUSD','DEFI','BTCDOM','PAXG','XAU','EUR','FOOTBALL','BLUEBIRD'); C=[c for c in d if not c.startswith(bad)]
R={}
for s in C:
    q=d[s].dropna()
    if len(q)<60: continue
    v=evol(q.values); m=mean(q.values,200); lo=np.where(m==m,np.where(q.values<m,1,2),0); w0=np.minimum(.4/(np.fmax(v,1e-5)*365**.5),1.); h=np.mean([book(q.values,soft(mv(q.values,np.fmax(v,1e-5),L)),w0,lo,.15) for L in(20,25,30,35,40)],0); h=pd.Series(h,q.index).shift(1).fillna(0); R[s]=h*(q.shift(-1)/q-1).fillna(0)-h.diff().abs().fillna(0)*.0015
R=pd.DataFrame(R); mo=dv[R.columns].groupby(dv.index.to_period('M')).sum(); 
def port(k):
    o=pd.Series(0.,R.index)
    for p in mo.index[1:]:
        top=mo.loc[p-1].sort_values()[::-1].index[:k]; i=R.index.to_period('M')==p; o[i]=R.loc[i,top].fillna(0).mean(axis=1)
    return o
E=(B.e1-B.tb)
for k in(3,5,10):
    x=port(k); j=pd.concat([E,x],axis=1,keys=['b','c']).dropna()['2020-07':]; j-=j.mean(); s=[j[c].std()*365**.5*100 for c in j]
    for w in(.25,.5):
        m=(1-w)*j.b+w*j.c; m2=m*j.b.std()/m.std(); z=(m2-j.b); g=z.groupby(z.index.to_period('Q')).sum(); print(f'{k} coins, weight {w}: swing Bitcoin {s[0]:.0f}, coins {s[1]:.0f}, link {j.corr().iloc[0,1]:.2f}, swing of mix/E1 {m.std()/j.b.std():.2f}, error of the gain on the Bitcoin half {100*365*g.std()*len(g)**.5/len(z):.1f} a year, on MINT about half; {len(g)} quarters')
