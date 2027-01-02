"""T6: coins in a fund, only the margin at an exchange. Hourly. Everything per unit of the account; one exchange simulated, k of them equal."""
from core import *
h=pd.read_csv('/tmp/ext/binance_btcusdt_1h.csv',parse_dates=['open_time'],index_col='open_time')['2019-12-20':]; f=pd.read_csv('/tmp/ext/binance_btcusdt_funding.csv',parse_dates=['time'],index_col='time').last_funding_rate; f.index=f.index.floor('h')
hi=h.index+pd.Timedelta(hours=1); C=pd.Series(h.close.values,hi); H=pd.Series(h.high.values,hi); i=pd.date_range('2020-02-01','2025-06-30 23:00',freq='h'); C=C.reindex(i).ffill(); H=H.reindex(i).ffill().clip(lower=C); F=f.reindex(i).fillna(0).values
rf=bill(pd.date_range('2019-12-01','2025-06-30')).ffill(); rh=rf.reindex(i.floor('D')).values
fd=f.groupby(f.index.floor('D')).sum().rolling(30).mean()*365; sig=state(fd,rf.reindex(fd.index),.04,0.).shift(1); on=sig.reindex(i.floor('D')).fillna(0).values
ny=i.tz_localize('UTC').tz_convert('America/New_York'); ses=set(pd.DatetimeIndex(yh('SPY').index) if False else yh('GLD').index); S16=np.array([(t.hour==16 and pd.Timestamp(t.date()) in ses) for t in ny])
c,hh=C.values,H.values; f24=np.array([c[t:t+25].min()/c[t]-1 for t in range(len(c))]); f1=np.array([c[t:t+2].min()/c[t]-1 for t in range(len(c))]); gap72=None
# hours until the next session close: coins in a fund can be sold only then
nxt=np.full(len(i),len(i)-1); last=len(i)-1
for t in range(len(i)-1,-1,-1):
    nxt[t]=last if not S16[t] else t
    if S16[t]: last=t
fse=c[nxt]/c-1
def sim(n=.05,m=.2,cost=1.,wallet=.01,a='2022'):
    q=0.;M=0.;W=wallet;pend=0.; x=np.zeros(len(i)); L=np.zeros((len(i),4)); liq=0;em=0;cc=np.zeros(len(i)); q0=0
    for t in range(1,len(i)):
        g=0.
        if q>0:
            if M-q*(hh[t]-c[t-1])<.01*q*hh[t]: liq+=1
            M-=q*(c[t]-c[t-1]); pay=q*c[t]*F[t]; M+=pay; g+=pay; g-=(q*c[t]*(rh[t]+.0025)+(m*q*c[t]+wallet)*rh[t])/8760
            need=q*c[t]
            if M<.5*m*need and W>0: d=min(W,m*need-M); M+=d; W-=d; em+=1; g-=cost*1e-4*wallet
        if S16[t]:
            M+=pend*(q>0); pend=0.
            if on[t] and q==0: q=n/c[t]; M=m*n; W=wallet; g-=cost*n*(5e-4+5e-4+2e-4)
            elif not on[t] and q>0: g-=cost*q*c[t]*(1.2e-3); q=0.;M=0.
            elif q>0:
                if q*c[t]>1.15*n or q*c[t]<.85*n: g-=cost*abs(n-q*c[t])*1.2e-3; q=n/c[t]
                W=wallet; d=m*q*c[t]-M; 
                if d<0: M+=d            # gains leave at once at the daily sweep
                else: pend=d            # refill arrives next session
        x[t]=g
        if q>0: L[t]=[max(M,0),max(M,0)-q*c[t]*f24[t],max(M,0)-q*c[t]*f1[t],max(M,0)-q*c[t]*min(fse[t],0)]
    return pd.Series(x,i),L,dict(liquidated=liq,emergency=em)
for n,m,k in((.05,.2,3),(.05,.3,3),(.1,.2,3),(.03,.3,5)):
    x,L,o=sim(n,m); d=k*x.groupby(x.index.floor('D')).sum(); x2,_,_=sim(n,m,2.); d2=k*x2.groupby(x2.index.floor('D')).sum()
    print(f'{k} exchanges, short {n:.0%} each, margin {m:.0%} of it: account',stat(d),'2022',stat(d,'2022'),'2023',stat(d,'2023'),'x2 2022',stat(d2,'2022')[:2],o,'money used %.2f'%(k*(n*(1+m)+.01)),years(d))
    on_=L[:,0]>0; print('   loss if one exchange vanishes, pct of account: margin+gains only worst %.2f | short back in 1h worst %.2f, 99%% %.2f | bare 24h worst %.2f, 99%% %.2f | until the fund can be sold worst %.2f'%(100*L[:,0].max(),100*L[:,2].max(),100*np.quantile(L[on_,2],.99),100*L[:,1].max(),100*np.quantile(L[on_,1],.99),100*L[:,3].max()), 'worst hour',i[L[:,1].argmax()])
    if (n,m,k)==(.05,.2,3): d.to_csv('daily_t6.csv')
on_=on>0; print('on share since 2022 %.2f'%on_[i>='2022'].mean(),'funding less bills when on, since 2022 %.1f'%(100*(F.reshape(-1)[(i>='2022')&on_].mean()*8760-rh[(i>='2022')&on_].mean())))
