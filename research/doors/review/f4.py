"""Own rebuild of F4: local gold funds at their own closing minute against world gold in local money -> next 5 days of GLD."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/doors/review')
from f5 import *
def hd(s):
    d=pd.read_parquet(f'/tmp/facts/hd/{s}.parquet').set_index('ts').open.sort_index(); d=d[~d.index.duplicated()]
    # stamps are wall clock + 5 h (New York to 2018, seen in the constant Sunday opening at 23:00); from 2019 London wall clock (checked below). My first run read them as UTC.
    k=d.index<'2019-01-01'; a=(d.index[k]-pd.Timedelta(hours=5)).tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT').tz_convert('UTC').tz_localize(None); b=d.index[~k].tz_localize('Europe/London',ambiguous='NaT',nonexistent='NaT').tz_convert('UTC').tz_localize(None); d.index=a.append(b); d=d[d.index.notna()].sort_index(); return d[~d.index.duplicated()][:'2025-06-30']
def at(d,days,tz,f,tol=15):
    t=pd.DatetimeIndex([x+f(x) for x in days]).tz_localize(tz).tz_convert('UTC').tz_localize(None); i=d.index.searchsorted(t,side='right')-1; ok=(i>=0)&((t-d.index[np.maximum(i,0)])<=pd.Timedelta(minutes=tol)); return pd.Series(np.where(ok,d.values[np.maximum(i,0)],np.nan),days)
xau=hd('xauusd'); print('XAU hours first rows',xau.index[:2].tolist(), 'weekly open hours Jan/Jul 2015',xau['2015-01-04'].index[:1].tolist(),xau['2015-07-05'].index[:1].tolist())
H=lambda h,m:(lambda x:pd.Timedelta(hours=h,minutes=m)); tok=lambda x:pd.Timedelta(hours=15,minutes=30 if x>=pd.Timestamp('2024-11-05') else 0)
PL=dict(jp=('1540.T','Asia/Tokyo',tok,'usdjpy',1),cn=('518880.SS','Asia/Shanghai',H(15,0),None,1),de=('4GLD.DE','Europe/Berlin',H(17,35),'eurusd',-1),uk=('PHAU.L','Europe/London',H(16,35),0,0),au=('GOLD.AX','Australia/Sydney',H(16,10),'audusd',-1),hk=('2840.HK','Asia/Hong_Kong',H(16,0),'usdhkd',1))
Z={};Pm={}
for k,(s,tz,f,fx,sg) in PL.items():
    a=Y(s).close; w=np.log(at(xau,a.index,tz,f))
    if fx is None: w=w+np.log(on(Y('CNY_X').close,a.index,5))
    elif fx: w=w+sg*np.log(at(hd(fx),a.index,tz,f))
    p=(np.log(a)-w).dropna(); j=p.diff(); j=j.where(j.abs()>.25,0).cumsum(); p=p-j; Pm[k]=p
    z=((p.rolling(5).mean()-p.rolling(250,min_periods=120).median())/p.rolling(250,min_periods=120).std()).clip(-6,6); Z[k]=on(z,ix,4)      # same calendar date: every local close is before the New York close
Z=pd.DataFrame(Z); u4=Z.mean(axis=1).where(Z.notna().sum(axis=1)>=3)
if __name__=='__main__':
    F=lambda t:'%+.3f (%.3f)'%t; y=fwd(); a='2010'
    print({k:(str(p.index[0].date()),round(p.diff().abs().median()*1e4,1),round(100*p.std(),2)) for k,p in Pm.items()})
    print('F4',F(link(u4,y,a)),'3m',F(link(u4,y,a,mon=3)),'6m',F(link(u4,y,a,mon=6)),'shift',shift_sd(u4,y,a),'n',u4['2010':].notna().sum())
    for lag in(0,1,2,3,5): print(' lag',lag,F(link(u4,fwd(5,lag),a)),end='')
    print('\n halves',F(link(u4,y,'2010','2017-06-30')),F(link(u4,y,'2017-07-01')),'2016 on',F(link(u4,y,'2016'))); print(' single',{k:F(link(Z[k],y,a)) for k in Z})
    print(' drop one',{k:F(link(Z.drop(columns=k).mean(axis=1).where(Z.drop(columns=k).notna().sum(axis=1)>=3),y,a)) for k in Z}); print(' same days, Tokyo out',F(link(Z.drop(columns='jp').mean(axis=1).where(u4.notna()),y,a)))
    print(' years',{yr:round(rl(u4[str(yr)],y[str(yr)]),2) for yr in range(2011,2026)})
    d=pd.DataFrame(dict(u=u4,y=y,a=l.diff(),b=l.diff(5),c=l.diff(20)))['2010':].dropna(); A=np.c_[np.ones(len(d)),d[['a','b','c']].rank()]; q=lambda s:s.rank()-A@np.linalg.lstsq(A,s.rank(),rcond=None)[0]; print(' net of past',round(np.corrcoef(q(d.u),q(d.y))[0,1],3)); print(Z.corr(method='spearman').round(2).to_string())
    A_=pd.read_csv('/home/user/mint/research/doors/facts/f4_daily.csv',index_col=0,parse_dates=True); print({k:round(A_[k].corr(u4.reindex(A_.index)),3) for k in A_.columns})
    UU=pd.read_pickle('/tmp/rv/f5.pkl'); print(' link F4-F5',round(u4.corr(UU.pool,method='spearman'),2)); u4.to_pickle('/tmp/rv/f4.pkl')
    # worth
    B=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True); BT=pd.read_csv('/home/user/mint/research/bottle2/base_btc.csv',index_col=0,parse_dates=True)
    bt=(np.log1p(BT.e1-BT.tb)).groupby(B.index[np.clip(B.index.searchsorted(BT.index,side='right')-1,0,None)]).sum()
    def worth(u,cost,a,center):
        x=(u-u.expanding(250).mean() if center else u).clip(-1.5,1.5).shift(1).reindex(B.index); m=(1+.5*x).where(x.notna(),1.); h=np.minimum(B.held*m,1.); r=B.close.shift(-1)/B.close-1-B.tb; d=(h-B.held)*r-cost*(h.diff().abs()-B.held.diff().abs()); E0=(B.e1-B.tb); E1=E0+d; O=[]
        for X0,X1,n in((E0[a:],E1[a:],'gold half'),((.5*E0+.5*bt)['2015-10-01':],(.5*E1+.5*bt)['2015-10-01':],'MINT')):
            X=pd.concat([X0,X1],axis=1).dropna(); k=((X.index.year*12+X.index.month)//3); S=X.groupby(k).agg(['sum',lambda s:(s**2).sum(),'size']).values; R=np.random.default_rng(1); 
            def g(s): n_=s[...,2]; m0=s[...,0]/n_;m1=s[...,3]/n_; s0=np.sqrt(s[...,1]/n_-m0**2); s1=np.sqrt(s[...,4]/n_-m1**2); return 25200*(m1*s0/s1-m0)
            O.append(f"{n} {g(S.sum(0)):+.2f} ({g(S[R.integers(0,len(S),(2000,len(S)))].sum(1)).std():.2f})")
        return O
    def book(u,cost,a,center=True):
        x=(u-u.expanding(250).mean() if center else u); s=x/x.expanding(250).std(); vol=l.diff().ewm(halflife=20).std()*252**.5; h=(s.clip(-2,2)/vol*.1).rolling(5).mean().shift(1); r=(l.diff().shift(-1)); p=(h*r-cost*h.diff().abs())[a:].dropna(); k=(p.index.year*2+p.index.month//7); b=p.groupby(k).mean(); return f'{p.mean()/p.std()*252**.5:+.2f} ({1/(len(p)/252)**.5:.2f}) turnover {h.diff().abs().mean()*252:.0f}'
    for n,u_,a,cn in(('F5',UU.pool,'2006',False),('F5 centred',UU.pool,'2006',True),('F4',u4,'2010',True)):
        print(n,'worth',worth(u_,.0005,a,cn),'double',worth(u_,.001,a,cn)); print('   own book all',book(u_,.0005,a),'2016 on',book(u_,.0005,'2016'),'gross 2016',book(u_,0,'2016'))
