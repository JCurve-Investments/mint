"""Cycle 2: several levels, sibling guard, event as the unit of risk. First-second volume, then cancel."""
import pandas as pd,numpy as np,json
import eng
def L(k):
    d=pd.read_parquet(eng.MY+f'panel_kalshi{k}.parquet');a=d[d.bid>=1];f=d[(d.fill==1)&d.v.notna()].copy();f['day']=f.close.dt.date;f['event']=f.event.astype(str);return a,f
per=lambda h:np.where(h<1719792000,'A to Jun24',np.where(h<1735689600,'B Jul-Dec24','C Jan-Jun25'))
O=[];FF={}
for k in('25','30','','50','60'):
    a,f=L(k);a=a[['h','bid']];f['per']=per(f.h);FF[k or '40']=f
    cash=(a.bid.groupby(per(a.h)).sum()/pd.Series(a.h.values).groupby(per(a.h)).nunique())
    for p,r in f.groupby('per'):
        for cap in(100,1000):
            s=np.minimum(cap,.5*r.vs);x=eng.two(r,s);e=eng.two(r);O.append(dict(dist=k or '40',per=p,cap=cap,n=len(r),count=round(e[0],1),size=round(x[0],1),se=round(x[1],1),usd=round((s*r.pnl).sum()/100),mean_cash=round(cash[p]*cap/100)))
print(pd.DataFrame(O).to_string(index=False));pd.DataFrame(O).to_csv('out/cyc2_levels.csv',index=False)
f=FF['40'];G=[]
for nm,c in(('sibling moved 10+ in the last hour',f.smv>=10),('sibling still, has siblings',(f.smv<10)&(f.nsib>0)),('no sibling with a trade',f.nsib==0),('own price moved 10+ last hour',(f['last']-f.p1).abs()>=10),('3 h or less to end',f.toend<=3),('over 3 h',f.toend>3),('names sum over 115',(f.sump>115)&(f.nsib>=2)),('names sum 85-115',f.sump.between(85,115)&(f.nsib>=2)),('sum under 85',(f.sump<85)&(f.nsib>=2)),('bid under 20',f.bid<20),('bid 20-39',f.bid.between(20,39)),('bid 40+',f.bid>=40),('spread wide 10+',f.spr>=10),('spread under 5',f.spr.abs()<5)):
    for p,r in f[c].groupby('per'):
        if len(r)<20: continue
        s=np.minimum(1000,.5*r.vs);x=eng.two(r,s);e=eng.two(r);G.append(dict(group=nm,per=p,n=len(r),count=round(e[0],1),cse=round(e[1],1),size1000=round(x[0],1),se=round(x[1],1),usd=round((s*r.pnl).sum()/100)))
print(pd.DataFrame(G).to_string(index=False));pd.DataFrame(G).to_csv('out/cyc2_groups.csv',index=False)
