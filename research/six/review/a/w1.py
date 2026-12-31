# conditional use for MINT: 18 UTC orders; engine weights as raw input
import sys; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']
import spec,real,numpy as np,pandas as pd; from f2 import O,ts,px,S
W=real.btc(); w,V=spec.weights(W); h=w['E1']; t=pd.DatetimeIndex(W['days'][:1])[0]+pd.to_timedelta(np.arange(len(h))*6,unit='h'); H=pd.Series(h,t); d=H.diff(); d=d[(d.abs()>1e-9)&(d.index>='2017-08-19')&(d.index<'2025-06-29')]
sec=lambda x:int((x-pd.Timestamp('1970-01-01')).total_seconds())
def P(x):
    for k in range(10):
        if x-60*k in O: return O[x-60*k]
    return np.nan
R=[]
for x,q in d.items():
    a=P(sec(x)); day=x.normalize(); t16=ts(day,960); t17=ts(day,1020)
    # move from the previous day's 16:00 to now
    m=np.log(a/P(ts(day-pd.Timedelta('1D'),960))); R.append((x,x.hour,q,m,-q*np.log(P(t17)/a) if x.hour==18 else np.nan,-q*np.log(P(t16)/a) if x.hour==18 else np.nan))
R=pd.DataFrame(R,columns='t h q m w17 w16'.split()).set_index('t'); wd=R.index.dayofweek<5
for lab,a,b in(('before','2017','2023-06-26'),('after',S,'2025')):
    z=R[a:b]; z=z[z.h==18]; y=(z.index[-1]-z.index[0]).days/365.25; f=lambda s:f'{100*s.sum()/y:+.2f} ({100*(s**2).sum()**.5/y:.2f})'
    k=(np.sign(z.q)==np.sign(z.m))&(z.index.dayofweek<5); print(lab,'n',len(z),'turnover',round(z.q.abs().sum()/y,1),'wait to 17:00',f(z.w17),'to 16:00',f(z.w16),'only orders with the move, weekdays: n',k.sum(),f(z.w17[k]),'step 16-17 only',f((z.w17-z.w16)[k]),'turnover',round(z.q[k].abs().sum()/y,1))
