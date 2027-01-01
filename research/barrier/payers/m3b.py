import m3; from m3 import *
i=(d.index-pd.Timedelta(hours=7)); k=(i.hour==13)&(i.minute==30); ny=pd.Series(d.Open.values[k],i[k].normalize()); S0=spot('Europe/Athens'); g=np.log(A['GC=F']).diff()
def cy(s): z=pd.concat([np.log(s).diff(),g],axis=1,sort=True).dropna(); return {y:round(float(q.corr().iloc[0,1]),3) for y,q in z.groupby(z.index.year)}
print('NY+7',cy(ny)); print('Athens',cy(S0))
S=ny.copy(); c1,c2=cy(ny),cy(S0); S=pd.concat([ny[ny.index.year==y] if c1.get(y,0)>=c2.get(y,0) else S0[S0.index.year==y] for y in range(2009,2026)])
R=pd.concat({c:pd.to_numeric(pd.read_csv(f'/tmp/payers/hf/{c}.csv',index_col=0,parse_dates=True).iloc[:,0],errors='coerce') for c in('DTB3','DGS6MO','DGS1','DGS2','DGS3','DGS5')},axis=1).ffill()/100; M=[.25,.5,1,2,3,5]
def bond(day,T): r=R.loc[:day].iloc[-1].values; return np.log(1+np.interp(T,M,r))
E=dict(zip('GCZ25.CMX GCZ26.CMX GCZ27.CMX GCZ28.CMX'.split(),pd.to_datetime(['2025-12-29','2026-12-29','2027-12-29','2028-12-27']))); o=[]
for c,e in E.items():
    f=A[c].dropna(); f=f[f.index.isin(S.dropna().index)]
    for t in f.index: T=(e-t).days/365; o.append((t,c,T,np.log(f[t]/S[t])/T,bond(t,T)))
x=pd.DataFrame(o,columns='t c T imp bond'.split()); x['ex']=100*(x.imp-x.bond); print('implied less Treasury of equal length, points a year'); print(x.pivot_table(index=x.t.dt.year,columns='c',values='ex',aggfunc=['median','std']).round(2).to_string()); print((100*x.pivot_table(index=x.t.dt.year,columns='c',values='imp',aggfunc='median')).round(2).to_string())
# front month against spot: basis by days to the month's end, raw
b=100*np.log(A['GC=F']/S).dropna(); print('front less spot %, by year, mean, 5th, 95th'); print(pd.DataFrame(dict(m=b.groupby(b.index.year).mean(),lo=b.groupby(b.index.year).quantile(.05),hi=b.groupby(b.index.year).quantile(.95),tb=100*R.DTB3.groupby(R.index.year).mean())).round(2).T.to_string()); x.to_parquet('/tmp/payers/m3.parquet'); b.to_frame('b').to_parquet('/tmp/payers/m3b.parquet')
z=b['2024-01-01':'2024-12-31']; print(z.groupby([z.index.month,z.index.day//6]).mean().unstack().round(2).to_string())
