"""T3 gold futures against spot at the settlement minute. usage: t3.py clock | dev | exam"""
from lib import *
def spot(s):
    d=pd.read_parquet(f'/tmp/binfo/hd/{s}.parquet',columns=['ts','open','close']); d.ts=pd.to_datetime(d.ts).dt.tz_localize(None); d=d[(d.ts<'2025-06-30')&(d.open>0)].set_index('ts')
    k=d.index>='2019-01-01'; w=(d.index[~k]-pd.Timedelta(hours=5)).tz_localize('America/New_York',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC'); v=d.index[k].tz_localize('Europe/London',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')
    d.index=w.append(v).tz_convert('America/New_York').tz_localize(None); return d[~d.index.duplicated()].sort_index().close
def at(x,D,mins):
    t=(D+pd.Timedelta(minutes=mins)).as_unit('us').values; i=np.searchsorted(x.index.as_unit('us').values,t,side='right')-1; ok=(i>=0); g=x.index.as_unit('us').values[np.maximum(i,0)]; ok&=(t-g)<np.timedelta64(5,'m'); return pd.Series(np.where(ok,x.values[np.maximum(i,0)],np.nan),D)
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj']); y=y[y.date<END]
F={m:y[y.m==m].set_index('date').c for m in('GC=F','SI=F')}
tb=pd.read_csv('/tmp/ext/dtb3.csv',parse_dates=['date']).set_index('date').DTB3.apply(pd.to_numeric,errors='coerce').ffill()/100
if __name__=='__main__' and sys.argv[1]=='clock':
    for m,s in(('GC=F','xauusd'),('SI=F','xagusd')):
        x=spot(s); f=F[m]; f=f[(f.index>='2009-03-16')&(f.index<'2025-03-21')]; O=range(11*60,16*60,5); R={}
        for o in list(O)+[13*60+29,13*60+24]:
            b=np.log(f/at(x,f.index,o))*1e4; b=b-b.rolling(11,center=True,min_periods=5).median(); R[o]=b.abs().groupby(b.index.year).median()
        R=pd.DataFrame(R); print(m); 
        for yr,v in R.iterrows(): k=v.nsmallest(4); print(yr,[(f'{a//60}:{a%60:02d}',round(b,1)) for a,b in k.items()])
RM={"GC=F":(2,4,6,8,12),"SI=F":(3,5,7,9,12)}
def front_end(dates,m):
    """last business day before the next contract-change month"""
    o=[]
    for d in dates:
        q=d.to_period('M')+1
        while q.month not in RM[m]: q+=1
        o.append(q.to_timestamp()-pd.offsets.BDay(1))
    return pd.DatetimeIndex(o)
def basis(m,s,mins):
    x=spot(s); f=F[m]; f=f[(f.index>='2009-03-16')&(f.index<'2025-01-01')&(f.index.weekday<5)]; S=at(x,f.index,mins); b=np.log(f/S)*1e4; e=front_end(f.index,m); tau=(e-f.index).days.values; return pd.DataFrame(dict(b=b,tau=tau,S=S,tb=tb.reindex(f.index,method='ffill').values*1e4*tau/365),f.index)
if __name__=='__main__' and sys.argv[1]=='look':
    for a in(('GC=F','xauusd',13*60+29),('SI=F','xagusd',13*60+24)):
        d=basis(*a); d['x']=d.b-d.tb; d=d.dropna(); print(a[0],len(d)); print(d.groupby(d.index.year)[['b','tb','x']].median().round(1).T.to_string()); dd=d.b.diff(); print('mean b by business days to month end, 2022-24 (rate 2 to 5%):'); q=d['2022-07':'2024']; n=[np.busday_count(t.date(),(t+pd.offsets.BMonthEnd(0)).date()) for t in q.index]; print(q.b.groupby(n).median().round(1).to_dict())

def clue(a):
    d=basis(*a); e=front_end(d.index,a[0]); new=np.r_[True,e[1:]!=e[:-1]]; x=(d.b-d.tb).where(~new); x=x.where((x-x.rolling(11,min_periods=5,center=False).median()).abs()<150); g=x.rolling(5,min_periods=3).mean(); g=g-g.rolling(60,min_periods=40).median().shift(5); return (g/g.rolling(250,min_periods=120).std().shift(1)).clip(-4,4),x
if __name__=='__main__' and sys.argv[1] in('dev','exam'):
    mode=sys.argv[1]; cut=lambda v:v['2009':'2016-12-31'] if mode=='dev' else v['2017':'2024-12-31']; P,_=prices(); Z=[]
    for a,fund,name in((('GC=F','xauusd',13*60+29),'GLD','gold'),(('SI=F','xagusd',13*60+24),'SLV','silver')):
        g,x=clue(a); p=y[y.m==fund].set_index('date').adj if (y.m==fund).any() else pd.read_csv('/tmp/e8/raw/y_GLD.csv',parse_dates=['t']).set_index('t').adj if fund=='GLD' else y[y.m=='SI=F'].set_index('date').c
        r=np.log(p).diff(); Y,past=fwd(r.to_frame(fund),(1,5,20)); g=g.reindex(r.index).shift(1); u=cut(g); f=lambda v:cut(v[fund]).values[:,None]; lo=60
        print('##',mode,name,'clue from',u.first_valid_index(),'premium over interest, bp: median',round(cut(x).median(),1),'middle half',cut(x).quantile([.25,.75]).round(1).tolist())
        led('T3',('MAIN ' if name=='gold' else '')+name+' clue > 5 days',plink(u.values[:,None],f(Y[5]),lo=lo))
        for k in(1,20): led('T3',f'{name} > {k}',plink(u.values[:,None],f(Y[k]),lo=lo))
        led('T3',f'{name} > 5 net of past 5 and 20 day moves',plink(u.values[:,None],f(Y[5]),[f(past[5]),f(past[20])],lo=lo)); led('T3',f'{name}: link with the past 5 days',plink(u.values[:,None],f(past[5]),lo=lo))
        s=breaks(p.to_frame(fund),r.to_frame(fund))[fund]; e=pd.DataFrame(dict(D=r.index,s=s.values,g=g.values,y20=Y[20][fund].values,y5=Y[5][fund].values)); e=e[e.s!=0]; e=e[(e.D<'2017')] if mode=='dev' else e[(e.D>='2017')&(e.D<'2025')]
        for c in('g','y20','y5'): e[c]*=e.s
        e['name']=name; Z.append(e); led('T3b',('MAIN ' if name=='gold' else '')+name+' signed clue at breaks > 20',blink(e,'g','y20')); led('T3b',f'{name} at breaks > 5',blink(e,'g','y5'))
