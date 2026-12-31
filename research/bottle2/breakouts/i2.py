"""I2, I5: breakouts. usage: i2.py dev|exam"""
import sys,numpy as np,pandas as pd,hashlib,os; MODE=sys.argv[1]; rng=np.random.default_rng(0); U='/tmp/bk/um/'
P,d,d1,dv,tb=[pd.read_pickle(U+f'{n}.pkl').astype(float) for n in('P','d','d1','dv','tb')]; E=pd.read_parquet(U+'ev.parquet'); d1.index=d1.index-pd.Timedelta(hours=1)
F=pd.read_parquet('/tmp/refraw/e8/raw/mind/funding.parquet'); F['t']=pd.to_datetime(F.t,unit='s'); F=F[F.t<'2025-07-01']; F=F[F.s.isin(E.s.unique())]; F['day']=F.t.dt.ceil('D'); fd=F.groupby(['day','s']).f.sum().unstack() # funding paid up to and including 00:00 of the day
lr=np.log(d).diff(); sd=lr.rolling(30,min_periods=20).std(); H=np.log(P).diff(); hr=H.index.hour
part={k:H.fillna(0).mul(np.isin(hr,h).astype(float),axis=0).resample('1D',closed='right',label='right').sum().rolling(20).sum() for k,h in dict(asia=[1,2,3,4,5,6,7],eu=[8,9,10,11,12,13],us=[14,15,16,17,18,19,20,21]).items()} # stamps are closing hours
btc=d.BTCUSDT; b200=btc/btc.rolling(200).mean()-1; b60=np.log(btc).diff(60)/(lr.BTCUSDT.rolling(60).std()*60**.5)
def oi(s,t):
    f=U+f'm/{s}_{t:%Y-%m-%d}.csv'
    if not os.path.exists(f): return np.nan
    x=pd.read_csv(f); return float(x.sum_open_interest.iloc[-1])
rows=[]; D=pd.Timedelta(days=1)
for t,s in zip(E.t,E.s):
    if t+21*D>pd.Timestamp('2025-06-30'): continue
    v=sd.at[t,s]; e=d1.at[t,s] if t in d1.index else np.nan
    if not(v>0 and e>0): continue
    # a coin that stops trading: last price seen
    q=d1[s].loc[t:t+20*D].dropna(); o0,o1=oi(s,t-D),oi(s,t-11*D); f=fd[s] if s in fd else pd.Series(dtype=float)
    if len(q)<2: continue
    q1=d1[s].loc[t+D:t+21*D].dropna()
    fl=f.loc[t-2*D:t].mean() if len(f) else np.nan; fb=f.loc[t-60*D:t].mean() if len(f) else np.nan
    vv=dv[s].loc[t-4*D:t].sum(); up=part['us'].at[t,s],part['asia'].at[t,s],part['eu'].at[t,s]; tot=np.log(d.at[t,s]/d.at[t-20*D,s]) if d.at[t-20*D,s]>0 else np.nan
    rows.append(dict(t=t,s=s,h=int(hashlib.md5(s.encode()).hexdigest(),16)%2,r20=np.log(q.iloc[-1]/e)/v/20**.5,r5=np.log(q.loc[:t+5*D].iloc[-1]/e)/v/5**.5,r20d=np.log(q1.iloc[-1]/q1.iloc[0])/v/20**.5 if len(q1)>1 else np.nan,raw=q.iloc[-1]/e-1,v=v,dOI=np.log(o0/o1) if o0>0 and o1>0 else np.nan,fund=-(fl-fb),taker=2*tb[s].loc[t-4*D:t].sum()/vv-1,rise=np.log(d.at[t,s]/d.at[t-10*D,s])/v/10**.5,vol=np.log(vv/5/dv[s].loc[t-60*D:t].median()),dv=np.log(v/sd[s].loc[t-60*D:t].median()),usas=(up[0]-up[1])/(v*20**.5),b200=b200[t],side=abs(b60[t])<.5,viol=(abs(o0-o1)*d.at[t,s]>dv[s].loc[t-9*D:t].sum())))
X=pd.DataFrame(rows); X.to_parquet(U+'X.parquet'); 
