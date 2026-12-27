"""R3 account with whole contracts, maker fee rounded up a fill, cash check; writes out/daily.csv"""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from r3b import *
H=__file__.rsplit('/',1)[0]; S=[];R=[]
weeks=[pd.Timestamp(os.path.basename(f)[:10]) for f in glob.glob(D+'trades/*.parquet')]
cov=lambda d: any(w<=d<w+pd.Timedelta('7D') for w in weeks if w>=d-pd.Timedelta('7D'))
for which,a,b in(('design','2021-07-12','2024-06-30'),('late','2024-07-01','2025-06-30')):
    f=frozenR3(cached(which)); 
    for cap in(20,100,400,1000):
        for fee in('real','stress'):
            k=np.floor(np.minimum(f['size'],cap)); v=f[k>=1]; k=k[k>=1]; fe=np.ceil(k*1.75*.02*.98*(2 if fee=='stress' else 1)-1e-9)/100*((v.ts>=MK0) if fee=='real' else 1)
            pl=(k*v.g/100-fe-(k*.01 if fee=='stress' else 0)); d=pl.groupby(v.day.dt.tz_localize(None)).sum().reindex(pd.date_range(a,b),fill_value=0.); n=pd.Series([cov(x) for x in d.index],index=d.index); w=n.sum()/365.25
            for A0 in(10000,100000):
                e=A0+d.cumsum(); top=np.maximum(A0,e.cummax()); R.append(dict(block=which,cap=cap,fee=fee,account=A0,fills=len(v),paid=(k*.02).sum(),profit=d.sum(),covered_years=w,profit_a_year=d.sum()/w,pct_a_year=d.sum()/w/A0*100,swing=d[n].std()*365**.5/A0*100,worst_fall=((e/top-1).min())*100,worst_day=d.min()/A0*100,less5=d.sort_values()[:-5].sum()/w,t=d[n].mean()/d[n].std()*n.sum()**.5))
            if cap==100 and fee=='real': S.append(pd.DataFrame(dict(date=d.index.date,pnl_per_10000=d.values.round(2),block=which,tape_covers_day=n.values.astype(int))))
R=pd.DataFrame(R);R.to_csv(H+'/out/r3_final.csv',index=False,float_format='%.3f');pd.set_option('display.width',250);print(R.round(2).to_string(index=False)); pd.concat(S).to_csv(H+'/out/daily.csv',index=False)
