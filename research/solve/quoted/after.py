"""After the looks: causes only"""
from design2 import *
tw,ht,_=book(q); Sl,C=learner(); le,hl,_=book(Sl); nc=lambda S:book(S,0.)[0]
show('learner less twin BEFORE cost',nc(Sl)-nc(q)); show('cost paid by twin',nc(q)-tw); show('cost paid by learner',nc(Sl)-le)
fz=book(np.where(A,.86*q,np.nan))[0]; show('fixed .86 x quote less twin (nothing learnt)',fz-tw); show('learner less fixed .86',le-fz)
for h in(.03,.04,.065,.08,.1): show(f'  twin with hurdle {h} less twin',book(q,h=h)[0]-tw)
print('learner less twin, best 5 months',(100*(le-tw).groupby((le-tw).index.to_period('M')).sum()).nlargest(5).round(1).to_dict())
al,_=pool(D,MAIN,part('always')); ru,_=pool(D,MAIN,part('rule')); hs,_=pool(D,MAIN,share()); g=(ru-al).dropna(); o=(hs.reindex(g.index).shift(1).fillna(0)<=.5); s=(o!=o.shift()).cumsum(); G=pd.DataFrame(dict(g=100*g,o=o,s=s)).groupby('s').agg(g=('g','sum'),o=('o','first'),n=('g','size'),a=('g',lambda x:x.index[0].date())); print('gain by spell (percent, not a year)\n',G.round(2).to_string()); z=G[G.o].g; print('out spells: %d, positive %d, mean %.2f (%.2f)'%(len(z),(z>0).sum(),z.mean(),z.std()/len(z)**.5),'longer than 20 sessions',(G[G.o].n>20).sum())
e=[pd.read_csv(f'/home/user/mint/research/bottle2/base_{k}.csv',index_col=0,parse_dates=True).e1 for k in('btc','gold')]; mm=(e[0]/2+e[1].reindex(e[0].index).fillna(0)/2); mo=lambda x:x.groupby(x.index.to_period('M')).sum(); z=pd.concat([mo(mm),mo(ru.dropna()),mo(g)],axis=1,keys=['mint','rule','gain']).dropna(); print('monthly link with MINT',z.corr().round(2).iloc[0].to_dict(),'rule in the worst ten MINT months %.1f'%(100*z.nsmallest(10,'mint').rule.sum()))
eq=(1+ru.dropna()).cumprod(); print('worst fall of rule %.1f%%, of always %.1f%%'%tuple(100*(1-(e/e.cummax())).max() for e in(eq,(1+al.dropna()).cumprod())))
pd.DataFrame(dict(twin=tw,learner=le)).round(7).to_csv('/home/user/mint/research/solve/quoted/daily_design2.csv')
