"""Design years only: what separates good from bad fills, 5% orders, 4 h and 1 h."""
from an import *
import sys
r=get('2020-02','2022-12',[('s','==',1.0),('ex','in',['h1','h4']),('v','in',['A0.05','B0.03'])])
r['drop']=r.i15+r.own0            # index move of the coin, last 15 min and the fill minute
r['excess']=(1+r['own0'])*0+r.mark # contract mark at the end of the fill minute
for v in('A0.05','B0.03'):
    for ex in('h1','h4'):
        g=r[(r.v==v)&(r.ex==ex)].copy();g['n']=net(g)*100;W=g.groupby('day').n.transform('size');print('\n##',v,ex,'n',len(g),'fill mean',g.n.mean().round(2),'day mean',g.groupby('day').n.mean().mean().round(2))
        for f in('b15','b60','m15','m60','breadth','i15','own0','drop','c60','c1440','pm','tsell','burst','sig','npr'):
            try: b=pd.qcut(g[f],5,duplicates='drop')
            except Exception as e: print(f,e);continue
            z=g.groupby(b,observed=True).apply(lambda h:pd.Series(dict(m=h.groupby('day').n.mean().mean(),se=h.groupby('day').n.mean().std()/h.day.nunique()**.5,f=h.n.mean(),p1=h.n.quantile(.01))))
            print(f'{f:8s}','  '.join(f'[{float(i.right):.3g}] {a.m:.2f}({a.se:.2f})/{a.f:.1f}/{a.p1:.0f}' for i,a in z.iterrows()))
