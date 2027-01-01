from my import *
ev=pd.read_csv('/home/user/mint/research/six/c2/gold/events.csv'); f=pd.DatetimeIndex(pd.to_datetime(ev[ev.k=='fed'].t)).sort_values(); print(len(f),f.groupby(f.year).size() if hasattr(f,'groupby') and False else pd.Series(1,f).groupby(f.year).sum().to_dict()); print([str(a) for a in f if a.year in(2012,2013,2020)])
def pay(d,f,a=-1,b=6,c=90,src='o'):
    D=f.normalize(); m=(f-D)
    def q(k,col='o'):
        I=d.index.values; t=(f+pd.Timedelta(minutes=k)).as_unit('ns').values; i=np.searchsorted(I,t); ok=(i<len(I)); i=np.minimum(i,len(I)-1); ok&=(I[i]-t)<=np.timedelta64(5,'m'); return np.where(ok,d[col].values[i],np.nan)
    s=np.sign(np.log(q(b-1,'c')/q(a,src))); return pd.Series(s*np.log(q(c)/q(b))*1e4,f)
for s in ['xauusd','xagusd','eurusd','usdjpy']:
    d=ny(s)
    for nm,kw in dict(main={},closebefore=dict(src='c'),four=dict(b=5)).items():
        r=pay(d,f,**kw); print(s,nm,'<=16',st(r[:'2016']),'>=17',st(r['2017':]),'all',st(r), 'median',r[:'2016'].median().round(1),r['2017':].median().round(1))
    if s=='xauusd': 
        print(r.groupby(r.index.year).mean().round(0).to_dict()); q=pay(d,f); print('no18Mar09',st(q['2009-04':'2016']))
        for c in (30,60,120): print(c,st(pay(d,f,c=c)[:'2016']),st(pay(d,f,c=c)['2017':]))
# oil and index
def half(d,end,tz='America/New_York'):
    if tz!='America/New_York':
        D=pd.bdate_range(d.index[0].normalize(),d.index[-1].normalize())
        def P(hm):
            h,m=map(int,hm.split(':')); t=(D+pd.Timedelta(minutes=60*h+m)).tz_localize(tz).tz_convert('America/New_York').tz_localize(None).as_unit('ns').values
            I=d.index.values;i=np.searchsorted(I,t);k=np.minimum(i,len(I)-1);ok=(i<len(I))&((I[k]-t)<=np.timedelta64(5,'m')); return pd.Series(np.where(ok,d.o.values[k],np.nan),D)
    else: 
        D=pd.bdate_range(d.index[0].normalize(),d.index[-1].normalize()); P=lambda hm:px(d,D,hm)
    c,a,s1=P(end),P(shift(end,-30)),P(shift(end,-31)); k=c.notna()&a.notna()&s1.notna(); c,a,s1=c[k],a[k],s1[k]
    sig=np.log(s1/c.shift()); sig[pd.Series(c.index,c.index).diff().dt.days>5]=np.nan
    r=np.log(c/a)*1e4; sw=((sig**2).shift().rolling(60,min_periods=40).mean())**.5; v=(r**2).shift().rolling(60,min_periods=40).mean()**.5
    return pd.DataFrame(dict(f1=np.sign(sig)*r,f3=(sig/sw).clip(-2,2)*r,v=v)).dropna()
W=half(ny('wtiusd'),'14:30'); B=half(ny('bcousd'),'19:30','Europe/London')
def grp(L,c): return pd.concat([x[c] for x in L],axis=1,sort=True).mean(axis=1)
def grpv(L,c): # equal risk, rescaled to bp of average position
    a=pd.concat([x[c]/x.v for x in L],axis=1,sort=True).mean(axis=1); b=pd.concat([1/x.v for x in L],axis=1,sort=True).mean(axis=1); return a,b
for c in('f1','f3'):
    r=grp([W,B],c); a,b=grpv([W,B],c); print('oil',c,'bp <=16',st(r[:'2016']),'>=17',st(r['2017':]),'| riskwt t',[round(a[s].mean()/max(st(a[s]*100)[2:])*100,2) for s in(slice(None,'2016'),slice('2017',None))],'bp per pos',[round(a[s].mean()/b[s].mean(),2) for s in(slice(None,'2016'),slice('2017',None))])
    r2=r['2017':]; print('  ex Mar-May20',st(r2[(r2.index<'2020-03')|(r2.index>='2020-06')]),r.groupby(r.index.year).mean().round(1).to_dict())
S=half(ny('spxusd'),'16:00');N=half(ny('nsxusd'),'16:00');U=half(ny('udxusd')[:'2018-12-13'],'16:00')
for nm,L in(('US3',[S,N,U]),('SP',[S])):
    for c in('f1','f3'): r=grp(L,c); print('index',nm,c,st(r[:'2016']),st(r['2017':]))
