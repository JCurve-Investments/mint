"""Ability table of P1 and D in the playground's own worlds (no protections), new seeds 24000+; and the largest one-day move of belief"""
from two import *
lab.ready(); lab.soft=soft2; O={'today':None,'P1':P1,'D':P1|dict(dl=1)}
D=pd.concat([lab.bank(b,range(24000,24250),O,opt=False,extra_none=250,kinds=KINDS+(['warned'] if b=='C' else [])) for b in 'ABC']); T=lab.table(D); T=T[[c for c in 'b rule ALL none strong weak mislea fading revers weak10 none10 str10 notR notM falseP kept'.split()]]; print(T.round(2).to_string())
J=[]
for b in 'ABC':
    for s in range(24000,24100):
        r=lab.world(b,'none',s)[0]
        J.append([b]+[100*np.abs(np.diff(soft2.run(r,**o)[4],axis=0)).max() for o in (O['P1'],O['D'])])
J=pd.DataFrame(J,columns=['b','P1','D']); q=J.groupby('b').agg(['median','max']); print(q.round(1)); T=T.merge(J.groupby('b').max().rename(columns=dict(P1='jumpP1',D='jumpD')).reset_index()); T.round(3).to_csv(H2+'/out/old_worlds.csv',index=False)
q=D.pivot_table(index=['b','w','seed'],columns='rule',values='money'); d=(q.D-q.P1).groupby(['b','w']).agg(['mean','sem']); print('D less P1',d.groupby('b')['mean'].mean().round(3).to_dict(),d.groupby('b')['sem'].apply(lambda x:(x**2).sum()**.5/len(x)).round(3).to_dict())
