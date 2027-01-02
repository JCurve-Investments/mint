import sys; sys.path=[p for p in sys.path if p!='']; import numpy as np,pandas as pd
F='/tmp/solve_fund/yh/'; END=pd.Timestamp('2025-07-01')
Y=lambda s,c='adj':(lambda d:d[d.index<END][c])(pd.read_csv(F+s+'.csv',parse_dates=['date']).drop_duplicates('date').set_index('date'))
h=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',parse_dates=['open_time']); h=h[h.open_time<END].drop_duplicates('open_time').set_index('open_time').close; h.index=(h.index+pd.Timedelta(hours=1)).tz_localize('UTC').tz_convert('America/New_York')
def spot(hr): x=h[h.index.hour==hr]; x=x.copy(); x.index=pd.DatetimeIndex(x.index.date); return x[~x.index.duplicated()]
t=pd.read_csv('/tmp/core/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; TB=(pd.to_numeric(t,errors='coerce').dropna()/100)[:'2025-06-30']
fut=Y('BTC_F','close'); biti=Y('BITI'); ibit=Y('IBIT')
def lastfri(y,m): d=pd.Timestamp(y,m,1)+pd.offsets.MonthEnd(0); return d-pd.Timedelta(days=(d.dayofweek-4)%7)
def expiry(d):
    e=lastfri(d.year,d.month); 
    if d>e: n=d+pd.offsets.MonthBegin(1); e=lastfri(n.year,n.month)
    return e
def run(hr=16,lag=1,cost=.0005,fixed=0.,acct=10000.,share=.4,sig=None,real='2024-01-12',always=False,hi=.10,lo=0.,spothr_trade=None,basis_hr=None,full=False,tbmiss=False):
    s=spot(hr); ix=fut.index.intersection(s.index); ix=ix[ix>=pd.Timestamp('2017-12-18')]; f=fut[ix]; sb=spot(basis_hr)[ix.intersection(spot(basis_hr).index)].reindex(ix).ffill() if basis_hr else s[ix]; S=s[ix]; tb=TB.reindex(ix,method='ffill')
    d=np.array([max((expiry(x)-x).days,1) for x in ix]); bas=pd.Series((f.values/sb.values-1)*365/d,ix); bas=bas.where(d>=5); m=bas.dropna().rolling(5).median().reindex(ix).ffill()
    dt=np.r_[0,np.diff(ix.values)/np.timedelta64(1,'D')]/365
    # future return with roll: on the expiry pass the change is taken on spot+basis; approximate by same-contract return
    ex=np.array([expiry(x) for x in ix]); rf=np.r_[0,f.values[1:]/f.values[:-1]-1]; roll=np.r_[False,ex[1:]!=ex[:-1]]; rs=np.r_[0,S.values[1:]/S.values[:-1]-1]
    k=np.flatnonzero(roll); b0=f.values/S.values-1; rf[k]=S.values[k]/S.values[k-1]-1-b0[k]*dt[k]*365/d[k]; e0=(ix.values==ex.astype(ix.values.dtype)); z0=np.flatnonzero(e0[1:])+1; rf[z0]=S.values[z0]/f.values[z0-1]-1
    rs_f=rs-.0025*dt; 
    if real: q=ix>=pd.Timestamp(real); z=ibit.reindex(ix).pct_change().values; rs_f=np.where(q&np.isfinite(z),z,rs_f)
    b=biti.reindex(ix).pct_change().values; rb=np.where(np.isfinite(b)&(ix>pd.Timestamp('2022-06-21')),b,-rf+(tb.shift(1).fillna(0).values-.0095)*dt)
    if sig is None:
        st=0; z=[]
        for x,y in zip(m.values,tb.values):
            if always or x>hi: st=1
            elif x<y+lo: st=0
            z.append(st)
        sig=np.array(z)
    pos=np.r_[np.zeros(lag+0),sig[:len(sig)-lag]]  # decided at close t, traded at close t+lag
    hold=np.r_[0,pos[:-1]]                         # earns from the next close on
    carry=hold*(.5*rs_f+.5*rb-np.r_[0,tb.values[:-1]]*dt)
    # cost of the real band
    a=b_=0.; c=np.zeros(len(ix)); n=0; real_x=np.zeros(len(ix))
    for i in range(len(ix)):
        v0=a+b_
        if v0: a*=1+rs_f[i]; b_*=1+rb[i]; real_x[i]=(a+b_)/v0-1-tb.values[i-1]*dt[i]
        v=a+b_; o=0
        if pos[i] and not v: a=b_=.5; c[i]=cost; o=2; v=1.
        elif not pos[i] and v: c[i]=cost; a=b_=0.; o=2
        elif v and abs(a-b_)/v>.05: c[i]=abs(a-b_)/v*cost; a=b_=v/2; o=2
        if v: a/=v; b_/=v
        c[i]+=o*fixed/(acct*share); n+=o>0
    out=pd.DataFrame(dict(x=carry-c,drift=real_x-c,hold=hold,carry=carry,dt=dt,basis=m,tb=tb),ix); out.attrs['sig']=sig; out.attrs['n']=n; return out
def sm(o,a='2022-01-01',b='2025-07-01',share=.4,col='x'):
    x=o[(o.index>=a)&(o.index<b)]; yrs=x.dt.sum(); g=(np.arange(len(x))*91/365*1)//(len(x)/(yrs*365/91))  # 91-day blocks
    g=((x.index-x.index[0]).days//91).values; z=x[col].groupby(g).sum(); k=len(z); m=x[col].sum()/yrs; e=(z-z.mean()).std(ddof=1)*k**.5/yrs; return m*100*share,e*100*share
if __name__=='__main__':
    q=lambda n,o,**k:print(f'{n.replace(chr(37),' pct'):46s} 2022 on %+.3f (%.3f) | 2023 on %+.3f (%.3f)'%tuple(sm(o)+sm(o,'2023-01-01')),'| with drift %+.2f'%sm(o,col='drift')[0],flush=True)
    base=run(); q('base',base); x=base['2022':]; print('in',round(x.hold.mean(),2),'of sessions; 2025',round(base['2025':].hold.mean(),2),'pay while in, above bills %.1f'%(x.carry.sum()/(x.dt*x.hold).sum()*100),'trades since start',base.attrs['n'])
    for l in(0,2,3,5): q(f'act {l} closes later',run(lag=l))
    for hr in(15,17): q(f'spot price of {hr}:00 everywhere',run(hr=hr)); q(f'spot of {hr}:00 in the signal only',run(basis_hr=hr))
    q('double cost',run(cost=.001)); q('$1 an order, $10,000',run(fixed=1.)); q('$1 an order, $50,000',run(fixed=1.,acct=50000.)); q('always in',run(always=True)); q('model spot fund all the way',run(real=None))
    for nm,a,b in(('in above 8%',.08,0),('in above 12%',.12,0),('out at bill+2',.10,.02),('out at bill-2',.10,-.02)): q(nm,run(hi=a,lo=b))
    print('by year',{y:round(sm(base,f'{y}-01-01',f'{y+1}-01-01')[0],2) for y in range(2018,2026)})
    for y in range(2022,2026):
        o=base[(base.index>='2022')&(base.index.year!=y)]; print('without',y,round(o.x.sum()/o.dt.sum()*40,2),end='; ')
    r=base['2024-01-12':]; print('\nreal funds both sides, 12 Jan 2024 on %+.2f (%.2f)'%sm(base,'2024-01-16'),'| mixed: real BITI, 22 Jun 2022 on %+.2f (%.2f)'%sm(base,'2022-06-23'))
    s0=base.attrs['sig']; rng=np.random.default_rng(2); z=[sm(run(sig=np.roll(s0,int(k))))[0] for k in rng.integers(60,len(s0)-60,200)]; print('200 shifted signals: mean %.2f, q95 %.2f, max %.2f, share as good %.3f'%(np.mean(z),np.quantile(z,.95),max(z),np.mean(np.array(z)>=sm(base)[0])))
    mo=base.x['2022':].resample('ME').sum()*40; print('worst month %.2f; yearly swing on account %.2f'%(mo.min(),mo.std()*12**.5))
    base.to_csv('/tmp/devil3/pair6.csv')
