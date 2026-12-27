"""Own rebuild from raw prices. Clock: 16:00 New York each calendar day."""
import pandas as pd,numpy as np,calendar,datetime as dt
T=pd.Timestamp;DD='/home/user/w/data/r2/reserves/';RW='/tmp/e8/raw/'
c=pd.read_csv(RW+'grand_reg/cb_BTC-USD.csv');c['tc']=pd.to_datetime(c.t+3600,unit='s',utc=True);c=c.drop_duplicates('tc').set_index('tc').sort_index();c=c[c.index<=T('2025-07-01',tz='UTC')]
CAL=pd.date_range('2017-12-12','2025-06-30')
CB=c
def at(h):
    ix=pd.DatetimeIndex(CAL+pd.Timedelta(hours=h)).tz_localize('America/New_York').tz_convert('UTC');return CB.c.reindex(ix,method='ffill',tolerance=pd.Timedelta('6h')).set_axis(CAL).ffill()
t3=pd.read_csv(RW+'t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0];t3=pd.to_numeric(t3,errors='coerce').dropna()/100;t3=t3[t3.index<T('2025-07-01')]
rate=t3.reindex(CAL,method='ffill');bill=rate.shift(1).fillna(0)/365       # rate known yesterday, earned today
gd=pd.read_csv(RW+'y_GLD.csv',parse_dates=['t']).set_index('t').close;gd=gd[gd.index<T('2025-07-01')]
SES=gd.index[gd.index>=CAL[0]]
def ewv(p,hl=20):
    r=p.pct_change();return np.sqrt((r**2).ewm(halflife=hl,adjust=False).mean())
def hol():
    H={dt.date(2018,3,30),dt.date(2020,12,25),dt.date(2024,3,29)};return H
def exp_of(d):
    def lf(y,m):
        x=dt.date(y,m,calendar.monthrange(y,m)[1])
        while x.weekday()!=4 or False:x-=dt.timedelta(1)
        while x in hol():x-=dt.timedelta(1)
        return T(x)
    e=lf(d.year,d.month)
    if d>e:e=lf(d.year+(d.month==12),d.month%12+1)
    return e
# ---------- Bitcoin book
def book(sig,fill,days,ma=0):
    v=(ewv(sig)*365**.5).values;m=sig.rolling(ma).mean().values if ma else None;s=sig.values;f=fill.values;H=np.zeros(len(s));h=0;eq=pk=1.;was=False
    for i in range(len(s)):
        if i:eq*=1+h*(f[i]/f[i-1]-1);pk=max(pk,eq)
        if days[i] and i>=30:
            low=bool(ma) and m[i]==m[i] and s[i]<m[i];w=0.
            if s[i]>s[i-30]:w=min(min(1,.4/v[i])*(.5 if low else 1)*(.5 if eq<.85*pk else 1),.85)
            if (w==0 and h>0) or abs(w-h)>.2 or (ma and low!=was and w!=h):h=w
            was=low
        H[i]=h
    return pd.Series(H,sig.index)
# ---------- gold half (50/200 calendar averages, decision at yesterday's close, fill at today's)
def gold():
    cal=gd.reindex(pd.date_range(gd.index[0],CAL[-1])).ffill();on=(cal.rolling(50).mean()>cal.rolling(200).mean()).reindex(gd.index);r=gd.pct_change();v=ewv(gd)*252**.5
    wish=held=0.;eq=pk=1.;out={}
    for d in gd.index[gd.index>=T('2015-07-21')]:
        eq*=1+held*r[d];pk=max(pk,eq);held=wish;w=min(min(1,.12/v[d])*(.5 if eq<.85*pk else 1),.85) if on[d] else 0.
        if (w==0 and wish>0) or abs(w-wish)>.2:wish=w
        out[d]=held
    return pd.Series(out).reindex(CAL,method='ffill').fillna(0)
# ---------- reserve
def fut():
    f=pd.read_csv(RW+'b1/BTCF.csv',parse_dates=['date']).drop_duplicates('date').set_index('date').close.dropna();f=f[f>0];return f
def reserve(lag=1,k=1.,band=.05,clock=16,enter=.10,realonly=False,own_futret=True,money=20000.,idle_daily=False):
    F=fut();ix=F.index[(F.index>=CAL[0])&(F.index<=CAL[-1])];F=F[ix];S=at(clock).reindex(ix);E=pd.DatetimeIndex([exp_of(d) for d in ix]);dte=np.array((E-ix).days);n=len(ix);gap=np.r_[0,np.diff(ix).astype('timedelta64[D]').astype(int)]
    b=pd.Series((F/S-1).values*365/np.where(dte>=5,dte,np.nan),ix);b5=b.dropna().rolling(5).median().reindex(ix,method='ffill');rf=rate.reindex(ix)
    st=[];s=0
    for x,q in zip(b5,rf):
        if x==x:s=1 if (s==0 and x>enter) else (0 if (s and x<q) else s)
        st.append(s)
    want=pd.Series(st,ix).shift(lag).fillna(0).values
    # short futures fund: rolls on expiry day into the next contract at next session's close (no own price known on expiry day)
    fr=np.zeros(n)
    for i in range(1,n):
        if dte[i-1]==0:                                 # first day of new contract: coin's move less the basis that ran off
            fr[i]=S.iloc[i]/S.iloc[i-1]-1-(F.iloc[i]/S.iloc[i]-1)*gap[i]/max(dte[i],1)
        elif dte[i]==0:fr[i]=S.iloc[i]/F.iloc[i-1]-1
        else:fr[i]=F.iloc[i]/F.iloc[i-1]-1
    y=rate.reindex(ix).shift(1).fillna(0).values*gap/365;mod=-fr+y-.0095*gap/365
    B=pd.read_csv(DD+'BITI.csv',index_col=0,parse_dates=True);rb=((B.close+B['div'])/B.close.shift(1)-1).reindex(ix);I=pd.read_csv(DD+'IBIT.csv',index_col=0,parse_dates=True).close.pct_change().reindex(ix)
    sh=np.where(rb.notna(),rb,mod);lo=np.where(I.notna(),I,S.pct_change().fillna(0).values-.0025*gap/365)
    A=a=q=0.;cash=money;ex=np.zeros(n);w=0;cost=0
    val=money;cu=np.zeros(n);na=np.zeros(n)
    for i in range(1,n):
        v0=a+q+cash;a*=1+lo[i];q*=1+sh[i];cash*=1+y[i];v=a+q+cash;co=0
        g=want[i] if i<n-1 else 0
        fee=lambda x:k*max(1.,x*5e-4) if x>1e-9 else 0
        if g and a==0:co=2*fee(v/2);v-=co;a=q=v/2;cash=0
        elif not g and a>0:co=fee(a)+fee(q);cash=v-co;a=q=0;v=cash
        elif g and abs(a-q)/v>band:co=2*fee(abs(a-q)/2);v-=co;a=q=v/2;cash=0
        ex[i]=v/v0-1-y[i];cu[i]=co/v0;na[i]=(a-q)/v
    r=pd.DataFrame(dict(ex=ex,cost=cu,want=want,sh=sh,mod=mod,rb=rb.values,lo=lo,y=y,basis=b5.values,net=na),ix)
    r['pure']=np.where(np.r_[0,want[:-1]]>0,.5*(lo+sh)-y,0.)-cu
    return r
def yr(x):return 100*x.sum()/((x.index[-1]-x.index[0]).days+1)*365.25
def blk(x,L=91):
    g=(x.index-x.index[0]).days//L;b=x.groupby(g).sum();return 100*b.std()/len(b)**.5*365.25/L
# ---------- account
def account(w,wg,idle,px,mult=1.,ibit=False,ma=0,sigv=None):
    r=px.pct_change().fillna(0).copy()
    if ibit:
        I=pd.read_csv(DD+'IBIT.csv',index_col=0,parse_dates=True).close.reindex(CAL).ffill();x=I.pct_change();u=CAL>T('2024-01-12');r[u]=x[u]
    v=ewv(sigv if sigv is not None else px).fillna(.04);hp=w.shift(1).fillna(0);cb=(.0005+.02*v)*mult
    bh=hp*r-(0 if ibit else 1)*hp*.0025/365-(w-hp).abs()*cb-(hp*r*(1-hp)).abs()*cb+(1-hp)*idle
    g=gd.reindex(CAL,method='ffill');rg=g.pct_change().fillna(0);wp=wg.shift(1).fillna(0);cg=(.0032+.02*ewv(gd).reindex(CAL,method='ffill'))*mult
    gh=wp*rg-(wg-wp).abs()*cg-(wp*rg*(1-wp)).abs()*cg+(1-wp)*(bill-.0025/365).clip(lower=0)
    return .5*bh+.5*gh-.25*(bh-gh).abs()*(cb*hp+cg*wp)
def stats(x,t=None):
    x=x['2020':'2025-06-30'];t=bill.reindex(x.index) if t is None else t;e=(1+x).cumprod();pk=np.maximum(e.cummax(),1);d=x-t
    return dict(ret=round(100*(e.iloc[-1]**(365/len(x))-1),2),fall=round(100*(1-e/pk).max(),2),sh=round(d.mean()/d.std()*365**.5,2),since22=round(100*((1+x['2022':]).prod()**(365/len(x['2022':]))-1),2),worst=round(100*x.min(),2))
