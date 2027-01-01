from my import *
from gold_lib import settle
o=settle(ny('xauusd'),'13:30'); s=settle(ny('xagusd'),'13:25')
for n,x in(('gold',o),('silver',s)):
    for a,b in(('2009','2016'),('2017','2025'),('2009','2025')): print(n,a,b,st(x.p[a:b][x.z[a:b]>=2]),end=' ')
    print()
f=o.p[o.z>=2]; print('gold by year',f.groupby(f.index.year).mean().round(1).to_dict(), 'median',f.median())
f=f['2017':]; print('less cost2 17-25 t',(f.mean()-2)/max(st(f)[2:]))
f=ev=None
ev=pd.read_csv('/home/user/mint/research/six/c2/gold/events.csv'); f=pd.DatetimeIndex(pd.to_datetime(ev[ev.k=='fed'].t))
for m in('xauusd','xagusd','eurusd','usdjpy'):
    d=ny(m); I=d.index.values
    def q(k): # open of first minute at or after, else last close: authors' convention carries last close
        t=(f+pd.Timedelta(minutes=k)).as_unit('ns').values; i=np.searchsorted(I,t); hit=(i<len(I))&(I[np.minimum(i,len(I)-1)]==t); return np.where(hit,d.o.values[np.minimum(i,len(I)-1)],d.c.values[i-1])
    r=pd.Series(np.sign(q(5)-q(-1))*np.log(q(90)/q(6))*1e4,f); print('fed',m,st(r[:'2016']),st(r['2017':'2025-03-21']),r['2017':'2025-03-21'].median().round(1))
def half(d,end,tz):
    D=pd.bdate_range(d.index[0].normalize(),d.index[-1].normalize())
    def P(hm):
        h,m=map(int,hm.split(':')); t=(D+pd.Timedelta(minutes=60*h+m)).tz_localize(tz).tz_convert('America/New_York').tz_localize(None).as_unit('ns').values
        i=np.searchsorted(I,t);k=np.minimum(i,len(I)-1);ok=(i<len(I))&((I[k]-t)<=np.timedelta64(5,'m')); return pd.Series(np.where(ok,d.o.values[k],np.nan),D)
    I=d.index.values; c,a,s1=P(end),P(shift(end,-30)),P(shift(end,-31)); k=c.notna()&a.notna()&s1.notna(); c,a,s1=c[k],a[k],s1[k]
    sig=np.log(s1/c.shift()); sig[pd.Series(c.index,c.index).diff().dt.days>5]=np.nan; r=np.log(c/a)*1e4; sw=((sig**2).shift().rolling(60,min_periods=40).mean())**.5; p=(sig/sw).clip(-2,2); return pd.DataFrame(dict(r=r,p=p,s=np.sign(sig))).dropna()
def pool(L,c,a,b):
    X=pd.concat(L)[lambda x:(x.index>=a)&(x.index<=b)]; R=X[c]*X.r; W=X[c].abs(); mu=R.sum()/W.sum(); e=R-mu*W; k=e.groupby(e.index.to_period('M')).sum(); dd=e.groupby(e.index).sum(); return round(mu,2),round(max((k**2).sum(),(dd**2).sum())**.5/W.sum(),2),len(X)
NY='America/New_York'; O=[half(ny('wtiusd'),'14:30',NY),half(ny('bcousd'),'19:30','Europe/London')]
U=ny('udxusd')[:'2018-12-13']; X=[half(ny('spxusd'),'16:00',NY),half(ny('nsxusd'),'16:00',NY),half(U,'16:00',NY)]
for n,L in(('oil',O),('US index',X)):
    for c in('p','s'): print(n,c,pool(L,c,'2009','2016-12-31'),pool(L,c,'2017-01-01','2025-12-31'),'ex Mar-May 2020',pool([x[(x.index<'2020-03')|(x.index>='2020-06')] for x in L],c,'2017-01-01','2025-12-31'))
