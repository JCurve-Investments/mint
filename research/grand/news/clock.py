import pandas as pd,numpy as np,json
x=pd.read_parquet('/tmp/e8/raw/grand_news/heads_raw.parquet')
p=pd.read_parquet('/tmp/e8/raw/t3/btc1m.parquet');p=p[p.t<29188800].set_index('t').c
T0=int(p.index[0]);T1=int(p.index[-1]);s=p.reindex(range(T0,T1+1)).ffill();l=np.log(s.values)
r=np.abs(np.r_[np.zeros(5),l[5:]-l[:-5]])           # last 5 min move
v=pd.Series(r).rolling(10080,min_periods=1000).mean().shift(5).values
# remove minute-of-day x weekend pattern so shared daily rhythm can't set the lag
z=np.clip(r/v,0,15);z=np.nan_to_num(z,nan=1)
m=np.arange(T0,T1+1);
def profile(ts,lags):
    k=(ts.values.astype('datetime64[m]').astype('int64'))-T0
    out=[]
    for L in lags:
        i=k-L;i=i[(i>=0)&(i<len(z))];out.append((z[i]-base[m[i]%1440]).mean())
    return np.array(out)
base=pd.Series(z).groupby(m%1440).mean().values
lags=np.arange(-480,481,5)
def best(d,n=200):
    if len(d)<n: return None
    a=profile(d.ts,lags);a=pd.Series(a,lags).rolling(3,center=True).mean();j=a.idxmax();sd=a.std()
    o=a[(a.index<j-60)|(a.index>j+60)]
    return dict(n=len(d),lag=int(j),z=round((a.max()-o.mean())/o.std(),1))
print('ALL',best(x))
q=x.ts.dt
iran=x.ts.between('2020-03-21','2020-09-21')|x.ts.between('2021-03-22','2021-09-22')|x.ts.between('2022-03-22','2022-09-22')
res={'all':best(x)}
for nm,per in(('half',x.ts.dt.to_period('Q').astype(str)),):
    for g,d in x.groupby(per): res[g]=best(d);print(g,res[g], 'headline-hour argmin',d.ts.dt.hour.value_counts().idxmin())
print('IranDST',best(x[iran]));res['iran_dst']=best(x[iran])
for g in x.source.value_counts().index[:60]:
    d=x[x.source==g];res['src_'+g]=best(d,800);print(g,res['src_'+g],end=' | ')
json.dump(res,open('clock.json','w'))
ev={'halving2024 2024-04-20 00:09':('2024-04-19 18','2024-04-20 10','halv'),'halving2020 05-11 19:23':('2020-05-11 12','2020-05-12 08','halv'),
'ETF 2024-01-10 ~20:45':('2024-01-10 20','2024-01-11 03','approv'),'fake SEC 2024-01-09 21:11':('2024-01-09 20','2024-01-10 04','SEC.*(hack|fake|compromis|account)'),
'Merge 2022-09-15 06:43':('2022-09-15 04','2022-09-15 15','merge'),'FTX ch11 2022-11-11 14:15':('2022-11-11 12','2022-11-11 22','bankrup'),
'Trump shot 2024-07-13 22:11':('2024-07-13 20','2024-07-14 06','trump|shoot'),'fake ETF 2023-10-16 13:24':('2023-10-16 12','2023-10-16 21','blackrock|approv'),
'FTX halt 2022-11-08 16:03 Binance buys FTX':('2022-11-08 13','2022-11-08 23','binance.*(acqui|buy)'),
'Tesla buys 2021-02-08 12:30':('2021-02-08 10','2021-02-08 19','tesla')}
for k,(a,b,w) in ev.items():
    d=x[x.ts.between(a,b)&x.title.str.contains(w,case=False)].head(6)
    print('\n#',k);[print('  ',str(t)[:16],s,h[:75]) for t,s,h in zip(d.ts,d.source,d.title)]
