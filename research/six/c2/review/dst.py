from my import *
# mismatch weeks: US summer time and UK not. In those, does daily break (17:00 NY) show at label 16 or 17; does news sit at 08:30 or 07:30
g={s:ny(s) for s in('xauusd','eurusd','spxusd','wtiusd')}
ev=pd.read_csv('/home/user/mint/research/six/c2/gold/events.csv'); ev['t']=pd.to_datetime(ev.t)
off=lambda t,z: pd.Timestamp(t).tz_localize(z).utcoffset().total_seconds()/3600
D=pd.bdate_range('2009-03-16','2025-03-20'); mm=[d for d in D if off(d+pd.Timedelta(hours=12),'Europe/London')-off(d+pd.Timedelta(hours=12),'America/New_York')!=5]
mm=pd.DatetimeIndex(mm); print(len(mm),'mismatch days of',len(D))
def cnt(d,h): i=d.index; k=i.hour==h; return pd.Series(1,i[k].normalize()).groupby(level=0).sum().reindex(mm).fillna(0)
T=pd.DataFrame({'au16':cnt(g['xauusd'],16),'au17':cnt(g['xauusd'],17)}); key=[(d.year,'spring' if d.month<6 else 'autumn') for d in mm]; T=T.groupby(pd.MultiIndex.from_tuples(key)).mean().round(0)
for s,(h,m) in dict(spxusd=(15,59),wtiusd=(14,28)).items():
    d=g[s]; r=np.log(d.h/d.l)*1e4
    for o in(-1,0): 
        v=pd.concat([r.reindex(mm+pd.Timedelta(minutes=(h+o)*60+m+k)).set_axis(mm) for k in(0,1)],axis=1).max(axis=1); T[f'{s}{o}']=v.groupby(pd.MultiIndex.from_tuples(key)).mean().round(1)
r=np.log(g['eurusd'].h/g['eurusd'].l)*1e4; e=ev[(ev.k!='fed')&ev.t.dt.normalize().isin(mm)]
for o in(-1,0): T[f'eur news{o}']=pd.Series(r.reindex(e.t+pd.Timedelta(hours=o)).values,[ (t.year,'spring' if t.month<6 else 'autumn') for t in e.t]).groupby(level=0).mean().rename_axis(None).reindex(list(T.index)).round(0).values
print(T.to_string())
