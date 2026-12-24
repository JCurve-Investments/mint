import pandas as pd,numpy as np,json,re
from sklearn.feature_extraction.text import TfidfVectorizer
exec(open(__file__.replace('clock2','clock')).read().split("res={'all'")[0])
P=x.title.str.contains(r'crash|plunge|plummet|tumbl|surge|soar|spike|skyrocket|liquidat|dump|flash|jumps|drops|falls|slump|rall(?:y|ies)|breaking|shoots|hits \$|tops \$|above \$|below \$',case=False)&x.title.str.contains('bitcoin|btc|crypto|market',case=False)
def prof(d,n=100):
    if len(d)<n:return None
    a=pd.Series(profile(d.ts,lags),lags).rolling(5,center=True).mean();j=a.idxmax();o=a[(a.index<j-90)|(a.index>j+90)]
    return len(d),int(j),round((a.max()-o.mean())/o.std(),1)
print('price-linked all',prof(x[P]));print('iran summer 20-22',prof(x[P&iran]))
for a,b in(('2019-10','2020-03-20'),('2020-03-21','2020-09-21'),('2020-09-22','2021-03-21'),('2021-03-22','2021-09-21'),('2021-09-22','2022-03-21'),('2022-03-22','2022-09-21'),('2022-09-22','2023-06'),('2023-06','2023-12-31'),('2024-01','2024-07'),('2024-07','2025-02')):
    d=x[P&x.ts.between(a,b)];print(a,prof(d))
print({g:prof(x[P&(x.source==g)],150) for g in x.source.value_counts().index[:45]})
cpi={12.5:'2020-07-14 2020-08-12 2020-09-11 2021-04-13 2021-05-12 2021-06-10 2021-07-13 2021-08-11 2021-09-14 2022-04-12 2022-05-11 2022-06-10 2022-07-13 2022-08-10 2022-09-13|2022-10-13 2023-03-14 2023-04-12 2023-05-10 2023-06-13 2023-07-12 2023-08-10 2023-09-13 2023-10-12 2024-03-12 2024-04-10 2024-05-15 2024-06-12 2024-07-11 2024-08-14 2024-09-11 2024-10-10',
13.5:'|2021-11-10 2021-12-10 2022-01-12 2022-02-10 2022-11-10 2022-12-13 2023-01-12 2023-02-14 2023-11-14 2023-12-12 2024-01-11 2024-02-13 2024-11-13 2024-12-11 2025-01-15'}
for gi,nm in enumerate(('iran summer','other')):
    D=[]
    for h,sx in cpi.items():
        for dt in sx.split('|')[gi].split():
            t=pd.Timestamp(dt)+pd.Timedelta(hours=h);w=x[x.ts.between(t-pd.Timedelta('5h'),t+pd.Timedelta('10h'))&x.title.str.contains('CPI|inflation',case=False)]
            D+=list(((w.ts-t).dt.total_seconds()/3600))
    print('CPI',nm,len(D),np.histogram(D,np.arange(-5,10.1,.5))[0].tolist())
# cross-source: same story
x=x.reset_index(drop=True);x['mon']=x.ts.dt.to_period('M');rows=[]
from sklearn.preprocessing import normalize
for mth,d in x.groupby('mon'):
    M=TfidfVectorizer(min_df=2,ngram_range=(1,1),sublinear_tf=True).fit_transform(d.title.fillna(''));S=(M@M.T).tocoo()
    k=(S.data>.6)&(S.row<S.col);t=d.ts.values;s=d.source.values
    df=(t[S.col[k]]-t[S.row[k]]).astype('timedelta64[s]').astype(float)/3600;ok=(np.abs(df)<12)&(s[S.row[k]]!=s[S.col[k]])
    rows.append(pd.DataFrame(dict(a=s[S.row[k]][ok],b=s[S.col[k]][ok],d=df[ok],m=str(mth))))
R=pd.concat(rows);R=pd.concat([R,R.rename(columns={'a':'b','b':'a'}).assign(d=-R.d)])
g=R.groupby('b').d.agg(['size','median',lambda v:np.histogram(v,np.arange(-6,6.01,.25))[0].argmax()*.25-5.875]);g=g[g['size']>60];g.columns=['pairs','median','mode'];print(g.sort_values('median').round(2).to_string())
R.to_parquet('pairs.parquet')
