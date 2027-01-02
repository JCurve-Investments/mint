import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine'); import exam2; from d1lib import err; import pandas as pd
S=exam2.S; f=lambda x:'%.2f (%.2f) n %d'%(S(x),err(x,6),len(x))
g,Gm=exam2.groups(); U=pd.DataFrame(Gm['us_old']).sort_index()
for c in U: print(c,'to 1985',f(U[c][:'1985'].dropna()) if U[c][:'1985'].notna().sum()>20 else '-','| 1986 on',f(U[c]['1986':].dropna()), 'mean %.3f sd %.3f'%(100*U[c]['1986':].mean(),100*U[c]['1986':].std()), 'worst',(100*U[c]).nsmallest(3).round(1).to_dict())
g0=g.copy(); g0.loc[:'1985','us_old']=float('nan'); g0=g0.dropna(how='all'); print('planned window 1986 on, all five funds: US',f(g0.us_old.dropna()),' T3',f(g0.mean(axis=1)))
g1=g0.copy(); g1['us_old']=U.drop(columns='WHOSX').mean(axis=1)['1986':].reindex(g1.index); g1=g1.dropna(how='all'); print('and without WHOSX: US',f(g1.us_old.dropna()),' T3',f(g1.mean(axis=1)),' since 2015',f(g1.mean(axis=1)['2015':]))
from exam2 import *
def grp(mult): 
    a,Gq=groups(mult=mult); a['us_old']=pd.DataFrame(Gq['us_old']).drop(columns='WHOSX').mean(axis=1)['1986':].reindex(a.index); return a.dropna(how='all')['1986':]
print('doubled cost',f(grp(2).mean(axis=1)),'before cost',f(grp(0).mean(axis=1)))
print('other days', {o:round(S((lambda q:(q[0].assign(us_old=pd.DataFrame(q[1]['us_old']).drop(columns='WHOSX').mean(axis=1)).loc['1986':].mean(axis=1)))(groups(off=o)).dropna()),2) for o in range(-13,8)})
g1.to_csv(E0+'monthly_T3_mended.csv')
# check of every foreign fund: link with own group, share of zero days
for a in Gm:
    if a=='us_old': continue
    q=pd.DataFrame(Gm[a]); print(a,{c:(round(S(q[c].dropna()),2),round(q[c].corr(q.drop(columns=c).mean(axis=1)),2)) for c in q})
