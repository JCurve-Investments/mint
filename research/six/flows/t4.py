import sys; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']
import spec,real
from t1 import *
W=real.btc(); w,V=spec.weights(W); h=w['E1']; t=pd.DatetimeIndex(W['days'][:1]).as_unit('ns')[0]+pd.to_timedelta(np.arange(len(h))*6,unit='h'); H=pd.Series(h,t); p=pd.Series(W['p'][:len(h)],t); dw=H.diff().fillna(0)
S='2023-06-27'
def P(ix,mi): return b.o.reindex(ix+pd.Timedelta(minutes=mi),method='ffill').values
print('align: engine price over minute price, middle',np.nanmedian(np.abs(p['2018':].values/P(p['2018':].index,0)-1)))
A=dw[(dw.abs()>1e-9)&(dw.index>='2017-08-18')&(dw.index<'2025-06-30')]; use=A[(A.index<S)|odd(A.index)]; yrs=((pd.Timestamp(S)-pd.Timestamp('2017-08-18')).days+(pd.Timestamp('2025-06-30')-pd.Timestamp(S)).days/2)/365.25
def sv(q,mi,y=yrs):
    s=pd.Series(-q.values*np.log(P(q.index,mi)/P(q.index,0)),q.index); k=s.groupby(s.index.date).sum(); return '%+.2f (%.2f)'%(100*s.sum()/y,100*(k**2).sum()**.5/y)
if __name__=='__main__':
    print('orders',len(use),'a year',round(len(use)/yrs),'turnover a year',round(use.abs().sum()/yrs,1)); print('O1 MAIN wait 1 h, points a year on the Bitcoin half',sv(use,60))
    for c in (0,6,12,18): q=use[use.index.hour==c]; print(c,'UTC n',len(q),{f'{k}h':sv(q,k*60) for k in (1,2,3)})
    print('all',{f'{k} min':sv(use,k) for k in (5,15,30,60,120,180,360)}); big=use[use.abs()>.1]; print('orders over 10%%: %d'%len(big),{f'{k}h':sv(big,k*60) for k in (1,2,3)})
    # path of the fund hour on odd weeks: 10-minute steps, and by size of the day's move
    d=D[(D>=S)&odd(D)]; x=pd.Series(np.log(at(b.o,D,900)/pd.Series(at(b.o,D,960),D).shift().values),D).reindex(d); sd=x.std()
    st=[900,910,920,930,940,950,955,960,965,970,980,990,1020]; print('path bp',{f'{a//60}:{a%60:02d}':(m(pd.Series(np.sign(x.values)*np.log(at(b.o,d,c)/at(b.o,d,a)),d))) for a,c in zip(st,st[1:])})
    for lo,hi in ((0,.5),(.5,1),(1,9)):
        k=(x.abs()/sd>=lo)&(x.abs()/sd<hi); f=lambda a,c: m(pd.Series(np.sign(x.values)*np.log(at(b.o,d,c)/at(b.o,d,a)),d)[k]); print('day move',lo,hi,'swings, n',k.sum(),'15-16',f(901,960),'16-17',f(961,1020))
    v=b.v; z=pd.Series([v[a:a+pd.Timedelta('59min')].sum() for a in pd.DatetimeIndex(d+pd.Timedelta(hours=15)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)],d); print('Binance spot dollars in the hour 15-16, middle %.0fm; middle absolute day move %.2f%%'%(z.median()/1e6,100*x.abs().median()))
