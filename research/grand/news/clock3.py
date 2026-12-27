import pandas as pd,numpy as np,re
x=pd.read_parquet('/tmp/e8/raw/grand_news/heads_raw.parquet')
E=[('2020-07-15 20:15',r'twitter.*(hack|breach|compromis)|hack.*twitter'),('2021-02-08 12:35',r'tesla.*(buy|bought|invest|purchase|\$1\.5)'),('2021-05-12 22:06',r'(tesla|musk).*(suspend|stop|halt|no longer|drop|environment)'),
('2021-09-24 09:20',r'china.*(ban|illegal)|pboc.*(ban|illegal)'),('2022-06-13 02:10',r'celsius.*(paus|halt|freez|suspend)'),('2022-08-08 14:50',r'tornado cash.*(sanction|blacklist|ban)|(treasury|ofac|sanction).*tornado'),
('2022-11-08 16:03',r'binance.*(acqui|buy|bail).*ftx|ftx.*(sold|acquired|acquisition).*binance'),('2022-11-11 14:15',r'ftx.*(files|filed|filing|file) .*(bankrupt|chapter)'),
('2023-06-05 15:10',r'sec .*(su(es|ed|it)|charges|lawsuit).*binance|binance.*sued'),('2023-06-06 12:25',r'sec .*(su(es|ed|it)|charges|lawsuit).*coinbase|coinbase.*sued'),
('2023-07-13 15:00',r'(xrp|ripple).*(not a security|wins|win |victory|ruling|ruled|surge|soar)'),('2023-08-29 14:15',r'grayscale.*(win|victory|won|court)|court.*grayscale'),
('2023-10-16 13:24',r'(false|fake|erroneous|misinform).*(etf|approv)|cointelegraph.*etf'),('2024-01-09 21:11',r'sec.*(hack|fake|compromis)|fake.*etf'),('2024-01-10 20:40',r'sec (officially )?(approves|approved|greenlight).*etf'),
('2024-04-20 00:09',r'halving (is )?(complete|done|has|happen|arriv|here)|completes.*halving|fourth.*halving'),('2024-07-13 22:11',r'trump.*(shot|attack|assassin|shooting|rally shoot)'),('2024-09-18 18:00',r'(fed|fomc|powell).*(cuts|cut |slash).*(50|half|rate)')]
R=[]
for t,w in E:
    t0=pd.Timestamp(t);d=x[x.ts.between(t0-pd.Timedelta('1h'),t0+pd.Timedelta('16h'))&x.title.str.contains('(?i)'+w)];h=((d.ts-t0).dt.total_seconds()/3600)
    print(t,len(d),h.sort_values().round(2).head(9).tolist(), d.source[h.sort_values().index].head(4).tolist() if d.index.is_unique else '')
    R.append(pd.DataFrame(dict(s=d.source,h=h,e=t,title=d.title)))
R=pd.concat(R);R['off']=np.where(R.e.str[:4].isin(['2020','2021','2022'])&R.e.str[5:7].isin(['04','05','06','07','08']),4.5,3.5);R.loc[R.e=='2021-09-24 09:20','off']=3.5
R['c']=R.h-R.off;b=R[R.c<-.02];print('early after correction',len(b),'of',len(R));print(b.groupby('s').size().to_dict());print(b[['e','s','h','title']].to_string(max_colwidth=80,index=False)[:3500])
# CPI
C={'2020':'2020-07-14 2020-08-12 2020-09-11','2021S':'2021-04-13 2021-05-12 2021-06-10 2021-07-13 2021-08-11 2021-09-14','2022S':'2022-04-12 2022-05-11 2022-06-10 2022-07-13 2022-08-10 2022-09-13','2022O':'2022-10-13','2023S':'2023-04-12 2023-05-10 2023-06-13 2023-07-12 2023-08-10 2023-09-13','2024S':'2024-04-10 2024-05-15 2024-06-12 2024-07-11 2024-08-14 2024-09-11'}
al=[]
for k,v in C.items():
    for dt in v.split():
        t=pd.Timestamp(dt+' 12:30');w=x[x.ts.between(t+pd.Timedelta('3h'),t+pd.Timedelta('8h'))&x.title.str.contains('CPI|inflation',case=False)];al.append(pd.DataFrame(dict(k=k,s=w.source,m=(w.ts-t).dt.total_seconds()/60)))
al=pd.concat(al);print(al.groupby('k').m.apply(lambda v:np.histogram(v,np.arange(180,361,15))[0].tolist()).to_string())
