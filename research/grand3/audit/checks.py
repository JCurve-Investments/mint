"""Timing of returns against the raw panel; planted future; link of FROZEN with the rule whose loss was already known; share of loss that is cost."""
import numpy as np,pandas as pd,json
from attack import *
O={}
P='/home/user/w/data/r2/intraday/panel/'
p=pd.concat([pd.read_parquet(P+m+'.parquet',columns=['ts','sym','close','prem']) for m in ('2024-02','2024-03','2024-04')]);C=p.pivot_table(index='ts',columns='sym',values='close');PR=p.pivot_table(index='ts',columns='sym',values='prem')
q=np.load('/home/user/w/data/r2/intraday/feat/2024-03.npz',allow_pickle=True);R=np.random.default_rng(3);bad=0;n=0;dif=[];best=[]
T0=pd.Timestamp; s=1
for _ in range(3000):
    k=R.integers(0,len(q['ts'])-2);j=R.integers(0,len(q['syms']));y=q['syms'][j];t=int(q['ts'][k])*s;st=300*s
    if y not in C or not q['can'][k,j]: continue
    try:pa=C.at[T0(t+st,unit='s'),y];pb=C.at[T0(t+13*st,unit='s'),y]
    except KeyError: continue
    r=pb/pa-1;dif.append(abs(r-q['retp'][k,j]));n+=1
# premium rank: recompute PREM12 from bars that end at or before the decision
rk=[]
for k in R.integers(300,len(q['ts']),200):
    t=int(q['ts'][k])*s;v=PR.loc[T0(t-3300,unit='s'):T0(t,unit='s')].mean();x=pd.Series(q['X'][k,:,18],index=q['syms']);v=-v.reindex(x.index);ok=x.notna()&v.notna();rk.append(x[ok].rank().corr(v[ok].rank()))
O['returns: cells checked, largest gap']=[n,float(np.max(dif))];O['premium rank from finished bars, link with table']=[float(np.mean(rk)),float(np.min(rk))]
i=pd.read_csv('/home/user/w/r/research/grand2/intraday/out/daily_frozen_rule_net.csv',index_col=0,parse_dates=True).net
fs=pd.Series(f*U,index=d);j=pd.concat([fs,i],axis=1).dropna();O['FROZEN against the rule whose loss was known: link 2021-23, 2024 on']=[round(float(j[:'2023'].corr().iloc[0,1]),2),round(float(j['2024':].corr().iloc[0,1]),2)]
u=j['2024':];x=u.iloc[:,1]*(u.iloc[:,0].std()/u.iloc[:,1].std());O['known rule at the same swing, 2024 on']=stat(x.values);O['cash less known rule']=stat(-x.values)
# block length and shuffle p of the difference
dd=(b-f)[L0:]*U;O['error by block length']={B:stat(dd,B)['se'] for B in (1,5,15,30,60,91)}
sr=pd.Series(dd,index=d[L0:]);m=sr.groupby([sr.index.year,sr.index.month]).sum()*100;O['months']=[int((m>0).sum()),len(m),round(float(m.mean()/m.std()*np.sqrt(len(m))),2)];O['best 3 months share']=round(float(m.sort_values()[-3:].sum()/m.sum()),2)
# own rebuild, expert returns against the team's
do,eo=load(0,.0003);com=do.intersection(d);A1=eo[do.isin(com)];A2=E[d.isin(com)];c=[np.corrcoef(A1[:,k],A2[:,k])[0,1] for k in range(32)];O['expert days, link of mine with the team']=[round(float(np.min(c)),3),round(float(np.median(c)),3)]
O['turnover a day mine / team (mean)']=[round(float(np.load('/home/user/w/run/r3/audit/experts_lag0.npz')['turn'].mean()),2),round(float(z['t'].mean()),2)]
print(json.dumps(O,indent=0,default=float));json.dump(O,open('out/checks.json','w'),indent=1,default=float)
