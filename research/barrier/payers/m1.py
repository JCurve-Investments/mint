"""M1: gaps of trusts, rule, holder's switch and hedged pair. Gap g at close t; signal t, traded at close t+1."""
import numpy as np,pandas as pd
Y=pd.read_parquet('/tmp/payers/yh.parquet'); A=Y.pivot_table(index=Y.index,columns='s',values='c')   # close is split-corrected, pays no dividends except CEF (.01 a year, ignored)
R2='/home/user/mint/research/bottle2/'
COST=dict(PHYS=.0005,CEF=.0008,PSLV=.0010,SPPP=.0030,GBTC=.004,ETHE=.004,ETCG=.004,LTCN=.004,BCHG=.004)
def coin16(f,c):   # price at 16:00 New York = opening of that hour
    t=pd.to_datetime(f.t,unit='s').dt.tz_localize('UTC').dt.tz_convert('America/New_York'); k=t.dt.hour==16; return pd.Series(f.o.values[k],t[k].dt.normalize().dt.tz_localize(None).values)
def refs():
    R={'PHYS':A.GLD,'PSLV':A.SLV}
    au,ag=A.GLD/A.GLD['2015-06-01']*1190,A.SLV/A.SLV['2015-06-01']*16.7; R['CEF']=au+45.4*ag
    # SPPP: weight of platinum from the past 250 days of daily returns, one day before
    p,q,s=[np.log(A[c]).diff() for c in('PPLT','PALL','SPPP')]; y=s-q; x=p-q; w=((x*y).rolling(250).mean()/(x*x).rolling(250).mean()).clip(0,1).shift(1); R['SPPP']=np.exp((w*p+(1-w)*q).cumsum()).where(w.notna())
    return R
def coins():
    b=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv'); return b
def gap(s,ref):
    g=np.log(A[s]/ref).dropna(); return g
def rule(g,W,k,c):
    m=g.rolling(W,min_periods=int(.8*W)).median().shift(1); s=g.rolling(W,min_periods=int(.8*W)).std().shift(1); en=g<m-np.maximum(k*s,3*c); ex=g>=m; h=np.zeros(len(g)); on=0
    for i in range(len(g)):
        if on and ex.iloc[i]: on=0
        elif not on and en.iloc[i]: on=1
        h[i]=on
    return pd.Series(h,g.index)   # wish at close t
def switch(s,ref,W,k,c,lag=1,start=None,end=None):
    """gain per day of the holder who sits in the trust when wished; return of day t is from close t-1 to t; position set at close t+lag"""
    g=gap(s,ref); h=rule(g,W,k,c).shift(lag).fillna(0); d=(A[s].reindex(g.index).pct_change()-ref.reindex(g.index).pct_change()); r=h.shift(1)*d; co=h.diff().abs().fillna(0); x=pd.DataFrame(dict(g=g,h=h.shift(1),gross=r,turn=co)).dropna(); return x.loc[start:end]
def st(x,y=252,per='Q'):   # points a year and error from calendar quarters
    q=x.groupby(x.index.to_period(per)).agg(['sum','size']); q=q[q['size']>=10]['sum']; n=4 if per=='Q' else 12; return 100*n*q.mean(),100*n*q.std()/len(q)**.5
if __name__=='__main__':
    R=refs(); g=gap('PHYS',R['PHYS'])[:'2017-12-31']
    print('PHYS gap dev by year: mean, sd around 60d median, %'); print((100*pd.DataFrame(dict(m=g.groupby(g.index.year).mean()-g.mean(),mn=g.groupby(g.index.year).min()-g.mean(),mx=g.groupby(g.index.year).max()-g.mean(),sd=(g-g.rolling(60).median()).groupby(g.index.year).std()))).round(2).T.to_string())
    d=g.diff(); print('daily change sd %',round(100*d.std(),2),'autocorr 1',round(d.autocorr(1),2)); T={}
    for W in(60,120,250):
        for k in(.5,1,1.5):
            for lag in(1,0):
                x=switch('PHYS',R['PHYS'],W,k,.0005,lag,end='2017-12-31'); n=x.gross-x.turn*.0005; a,e=st(n); T[W,k,lag]=a; print(f'W{W} k{k} lag{lag}: gross {st(x.gross)[0]:+.2f} net {a:+.2f} ({e:.2f}) double {st(n-x.turn*.0005)[0]:+.2f} | time in {x.h.mean():.2f} switches a year {x.turn.mean()*252:.1f}')
