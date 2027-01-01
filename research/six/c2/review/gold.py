from my import *
import sys
def settle(d,end,tag,lo=None,hi=None):
    D=pd.bdate_range(d.index[0].normalize(),d.index[-1].normalize()); start=shift(end,-30)
    c=px(d,D,end); ok=c.notna()
    s1=px(d,D,shift(end,-31)); a=px(d,D,start); D2=D[(c.notna()&a.notna()&s1.notna())]
    c,s1,a=c[D2],s1[D2],a[D2]; sig=np.log(s1/c.shift()); gap=pd.Series(D2,D2).diff().dt.days; sig[gap>5]=np.nan
    sw=((sig**2).shift().rolling(60,min_periods=40).mean())**.5
    p=np.sign(sig)*np.log(c/a)*1e4; z=sig.abs()/sw
    return pd.DataFrame(dict(p=p,z=z,sig=sig))
def rep(t,x):
    f=x.p[x.z>=2]; print(t,'z>=2',st(f),'| >=1.5',st(x.p[x.z>=1.5]),'| >=2.5',st(x.p[x.z>=2.5]),'| 1-2',st(x.p[(x.z>=1)&(x.z<2)]),'| all',st(x.p[x.z.notna()]))
    k=np.polyfit(np.minimum(x.z.dropna(),3),x.p[x.z.notna()],1); return f
g=ny('xauusd'); x=settle(g,'13:30','g')
A=rep('gold 09-16',x[:'2016']);B=rep('gold 17-25',x['2017':]);rep('gold all',x)
s=ny('xagusd'); y=settle(s,'13:25','s'); rep('silver 09-16',y[:'2016']);rep('silver 17-25',y['2017':]);rep('silver all',y)
o=pd.read_parquet('/tmp/g7/old/raw.parquet')
i=o.index.as_unit('ns')
t=i.tz_localize('Europe/Berlin',ambiguous='NaT',nonexistent='NaT').tz_convert('America/New_York').tz_localize(None); ok=t.notna(); o=o[ok]; o.index=pd.DatetimeIndex(t[ok]).as_unit('ns'); o=o[~o.index.duplicated()].sort_index()
# only before 15 March 2009 as test; show also overlap
print('old last',o.index[-1])
z=settle(o[:'2009-03-13'],'13:30','o'); C=rep('old',z)
print(C.groupby(C.index.year).agg(['count','mean']).round(1).T)
print('old median',C.median(),'top3 removed', C.sort_values()[3:-3].mean(), 'by sign', C.sort_values().round(0).tolist()[:5], C.sort_values().round(0).tolist()[-5:])
# scaled by own 13:00-13:30 swing to compare across eras
if str(o.index[-1].date())>'2009-04':
    w=settle(o['2009-01':],'13:30','o'); j=pd.concat([w.p,x.p],axis=1).dropna(); print('overlap corr',j.corr().iloc[0,1],len(j)); rep('old file after 2009-03',w['2009-03-16':])
# time shifts of +-1h of the old clock
for h in (-60,60):
    q=o[:'2009-03-13'].copy(); q.index=q.index+pd.Timedelta(minutes=h); print('old shifted',h,end=' '); rep('',settle(q,'13:30','q'))
# scan all half hours, old and new
for nm,d in (('new<=16',g[:'2016']),('new>=17',g['2017':]),('old',o[:'2009-03-13'])):
    L=[]
    for k in range(60,16*60+31,30):
        v=settle(d,shift('0:00',k),''); f=v.p[v.z>=2]; n,m,a,b=st(f); L.append((m/max(a,b),m,shift('0:00',k),n))
    L.sort(reverse=True); print(nm,len(L),[(c,round(t,1),m,n) for t,m,c,n in L[:5]],'bottom',[(c,round(t,1)) for t,m,c,n in L[-3:]])
