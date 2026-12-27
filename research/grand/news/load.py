import pandas as pd,json,glob,numpy as np
CUT=pd.Timestamp('2025-07-01',tz='UTC')
D='/mnt/project-files/news_test/'
a=pd.read_parquet(D+'news_cd.parquet');a['org']='a'
b=pd.read_parquet(D+'news_cd_part2.parquet');b['org']='b'
r=[]
for f in glob.glob('/tmp/e8/raw/p226/news/cd/*.json'):
    p=int(f.split('/')[-1][:-5])
    for x in json.load(open(f)): r.append((x[0],x[1],x[2],p))
c=pd.DataFrame(r,columns=['t','title','source','page']);c['org']='c'
for d in(b,c): d['t']=pd.to_datetime(d.t,utc=True)
for n,d in zip('abc',(a,b,c)): print(n,len(d),d.t.min(),d.t.max(),d.page.min(),d.page.max(),d.source.nunique())
x=pd.concat([a,b,c]);x['ts']=x.t.dt.tz_convert(None)
# duplicates across origins with same title/source: stamp differences
k=x.groupby(['title','source']).agg(n=('ts','size'),o=('org','nunique'),lo=('ts','min'),hi=('ts','max'))
z=k[k.o>1];print('cross-origin dups',len(z),((z.hi-z.lo).dt.total_seconds()/3600).round(2).value_counts().head())
x=x.sort_values('ts').drop_duplicates(['title','source','ts']);x=x[x.t<CUT]
print(len(x),x.groupby(x.ts.dt.to_period('Q')).size().to_dict())
print(x.source.value_counts().head(25).to_dict())
x[['ts','title','source','org','cat']].to_parquet('/tmp/e8/raw/grand_news/heads_raw.parquet')
