"""Summary of the factorial (full table in /tmp/eng_exec/factorial.csv, too large for the repository)."""
import pandas as pd,numpy as np
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',300); Q=pd.read_csv('/tmp/eng_exec/factorial.csv',dtype=dict(candidate=str,funding=str)); K='funding fees slippage late missed transfers'.split(); O='/home/user/mint/research/engineer/exec/out/'
W=Q.pivot_table(index=K,columns='candidate',values=['growth','fall','planned'],sort=False); print(W.shape)
W['growth'].describe().round(2).to_csv(O+'factorial_describe.csv')
d=W['growth']['2']-W['growth']['1']; print('refined less record: cells, min, median, max, below zero',len(d),d.min(),d.median(),d.max(),(d<0).sum(),d.idxmin()); BILL=2.48
for k in K: print(k); print(pd.concat({c:Q.groupby([k,'candidate'],sort=False)[c].mean().unstack() for c in('growth','fall')},axis=1).round(2).to_string())
m={k:Q.groupby([k,'candidate'],sort=False).growth.mean().unstack().round(3) for k in K}; pd.concat(m).to_csv(O+'factorial_marginals.csv')
print('closed cells',int((Q.closed>0).sum()),'lowest cover',Q.cover[Q.candidate.isin(list('2456'))].min())
rows=[]
C={'base':('3%',1,'1',0,'none',24),'moderate: fees x2, slippage x2, 6 h late, 5% missed at random, transfers 72 h, funding 3%':('3%',2,'2',6,'5% random',72),'bad: fees x2, slippage x4, 12 h late, 10% missed at random, transfers 168 h, funding 0%':('0%',2,'4',12,'10% random',168),'bad without hindsight, all at worst: fees x3, slippage x4 (x10 storm), 24 h late, 10% missed at random, 168 h, funding 0%':('0%',3,'4+storm',24,'10% random',168),'everything: the same with the worst 5% missed':('0%',3,'4+storm',24,'worst 5%',168),'the same at real funding':('real',3,'4+storm',24,'worst 5%',168)}
for nm,c in C.items():
    for n in '123456': r=W.loc[c]; rows.append(dict(combination=nm,candidate=n,growth=r['growth'][n],fall=r['fall'][n],planned=r['planned'][n]))
R=pd.DataFrame(rows); R.to_csv(O+'combinations.csv',index=False,float_format='%.2f'); print(R.pivot_table(index='combination',columns='candidate',values=['growth','fall','planned'],sort=False).round(1).to_string())
print('worst cell per candidate'); w=[]
for n in '123456':
    q=Q[Q.candidate==n]; b=q.loc[q.growth.idxmin()]; z=q.loc[q.fall.idxmax()]; w.append(dict(candidate=n,lowest=b.growth,where=' / '.join(map(str,b[K])),planned=b.planned,deepest=z.fall,where_fall=' / '.join(map(str,z[K])),below_bills=100*(q.growth<BILL).mean(),planned_below_bills=100*(q.planned<BILL).mean())); 
w=pd.DataFrame(w); w.to_csv(O+'worst_cells.csv',index=False,float_format='%.2f'); print(w.round(2).to_string())
print('planned below bills by missed'); q=Q.assign(b=Q.planned<BILL); print((100*q.groupby(['missed','candidate'],sort=False).b.mean().unstack()).round(1))
# do the harms add up?  sum of single losses against the joint loss
base=W.loc[('3%',1,'1',0,'none',24)]['growth']; s=0
for i,v in enumerate(('0%',3,'4+storm',24,'10% random',168)):
    c=['3%',1,'1',0,'none',24]; c[i]=v; s=s+(base-W.loc[tuple(c)]['growth'])
print('sum of single losses',s.round(2).to_dict(),'joint',(base-W.loc[('0%',3,'4+storm',24,'10% random',168)]['growth']).round(2).to_dict())
