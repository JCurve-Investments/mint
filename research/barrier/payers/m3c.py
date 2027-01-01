import pandas as pd,numpy as np
exec(open('m3b.py').read().split("E=dict")[0])
def slope(fut,spot,name):
    b=np.log(A[fut]/spot).dropna()*100; b=b[b.index.day<=24]; med=b.groupby(b.index.to_period('M')).transform('median'); o=[]
    for m,q in b.groupby(b.index.to_period('M')):
        if len(q)<12: continue
        dd=q.index.day.values.astype(float); res=q.values; 
        for _ in range(3): c=np.polyfit(dd,res,1); e=res-np.polyval(c,dd); k=abs(e)<=3*np.median(abs(e))+1e-9; dd,res=dd[k],res[k]
        o.append((m,-c[0]*365,100*R.DTB3.loc[:str(m)].iloc[-1]))
    x=pd.DataFrame(o,columns='m imp tb'.split()).set_index('m'); x['ex']=x.imp-x.tb; g=x.groupby(x.index.year); print(name,'implied less 3-month bill by year: mean (error)',{y:(round(q.ex.mean(),2),round(q.ex.std()/len(q)**.5,2)) for y,q in g}); 
    for a,z in(('2010','2017'),('2018','2025'),('2022','2025')): q=x[a:z].ex; print('   ',a,z,'%.2f (%.2f)'%(q.mean(),q.std()/len(q)**.5),'net of fund fee .10 and futures cost .05: %.2f'%(q.mean()-.15))
    return x
x=slope('GC=F',S,'GOLD front'); x.to_csv('m3_monthly.csv')
# one-year-apart forwards settled at the same minute, near year only when under 1.5 years away
P=pd.concat([100*np.log(A['GCZ26.CMX']/A['GCZ25.CMX']),100*np.log(A['GCZ27.CMX']/A['GCZ26.CMX']),100*np.log(A['GCZ28.CMX']/A['GCZ27.CMX'])],axis=1); P.columns=['26/25','27/26','28/27']; print(P.groupby(P.index.year).median().round(2))
# events: 1-year-plus contract (Dec 2025) over spot less Treasury, weekly extremes
z=pd.read_parquet('/tmp/payers/m3.parquet'); z=z[z.c=='GCZ25.CMX'].set_index('t').ex.rolling(5).median(); print('best weeks',z.resample('QE').max().round(2).tail(12).to_dict())
