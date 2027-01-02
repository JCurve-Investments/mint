import sys,pickle; sys.path.insert(0,'/home/user/mint/research/doors/facts'); from worth import *
print('-----'); u=C['LOCAL']; z=scale(u).reindex(g.index).clip(-1.5,1.5); I=(g.index>='2011-01-03')&(g.index<='2025-03-14'); print(z[I].describe().round(2).to_dict(),'days missing',z[I].isna().mean().round(3)); w=np.minimum(pos*(1+.5*np.nan_to_num(z.shift(1).values)),1.); print('trade a year',np.abs(np.diff(w[I])).sum()/I.sum()*252,np.abs(np.diff(pos[I])).sum()/I.sum()*252)
for nm,uu,a in(('F4',C['LOCAL'],'2011-01-01'),('F5',u5,'2007-01-01')):
    D=pd.DataFrame(dict(u=uu.reindex(g.index),y5=fwd(g.close),y1=ret.shift(-1),h=pos)).dropna()[a:]
    for k,q in(('all',D),('E1 holds (>.05)',D[D.h>.05]),('E1 flat',D[D.h<=.05]),('E1 near cap >.6',D[D.h>.6])): print(nm,k,len(q),'link 5d %+.3f (%.3f)'%panel([q.rename(columns=dict(y5='y'))[['u','y']]],n=300)[:2],'next day %+.3f'%rc(q.u,q.y1),'ordinary link 5d %+.3f'%np.corrcoef(q.u.clip(-3,3),q.y5)[0,1])
    print('  by year',{y:round(rc(q.u,q.y5),2) for y,q in D.groupby(D.index.year)})
