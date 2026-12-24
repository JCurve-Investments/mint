"""Compare own fills with the old study's saved fills and figures."""
from replicate import *
P='/home/user/w/run/r2/forced/final/';PARTS=[('2020-02','2022-12'),('2023-01','2023-12'),('2024-01','2025-06')];O={}
g=pd.concat([pd.read_parquet(RUN+f'rep/{m}.parquet') for m in sorted(U) if os.path.exists(RUN+f'rep/{m}.parquet')],ignore_index=True);g['m']=pd.to_datetime(g.ts,unit='ms').dt.strftime('%Y-%m')
def their(v,a,b): return pd.concat([pd.read_parquet(P+m+'.parquet',filters=[('v','==',v),('ex','==','half4h'),('s','==',1.)]) for m in sorted(U) if a<=m<=b and os.path.exists(P+m+'.parquet')],ignore_index=True)
def pts(x,w,tx,a,b,mu=1):
    s=(w*x).groupby(day(tx)).sum();n=(pd.Period(b).end_time-pd.Timestamp(a+'-01')).days+1;s=s.reindex(pd.date_range(a+'-01',periods=n),fill_value=0.);return round(100*s.sum()/n*365.25,2),round(s.mean()/s.std()*n**.5,1)
for a,b in (PARTS if __name__=="__main__" else []):
    o={}
    for lag in(0,1):
        q=g[(g.m>=a)&(g.m<=b)&(g.lag==lag)];d=q[q.depth==.08].reset_index(drop=True);f=q[q.depth==.05].reset_index(drop=True)
        for mu in(1,2):
            k=book(f,F(f,mu));o[f'F lag{lag} x{mu}']=pts(k.net,.005,k.tx,a,b);o[f'deep lag{lag} x{mu}']=pts(deep(d,mu),.001,d.tx,a,b)
        o[f'fills F,deep lag{lag}']=(len(k),len(d))
        if lag==0:
            for v,x in(('A0.08|br25live',d),('A0.05|br25live',f)):
                t=their(v,a,b)[['sym','ts','raw','btc','late']];j=x.merge(t,on=['sym','ts'],how='outer',suffixes=('','_o'),indicator=True);c=j._merge.value_counts();z=j[j._merge=='both'];o['match '+v]=dict(both=int(c['both']),mine_only=int(c['left_only']),theirs_only=int(c['right_only']),max_diff_raw=float((z.raw-z.raw_o).abs().max()),max_diff_btc=float((z.btc-z.btc_o).abs().max()))
    O[a+' '+b]=o;print(a,b);[print('  ',k,v) for k,v in o.items()]
if __name__=="__main__": json.dump(O,open(OUT+'replication_full.json','w'),indent=1)
