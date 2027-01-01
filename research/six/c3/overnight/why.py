# description after the main result: where in time the Tokyo pay comes, its cost, and what the signal adds
from lib import *; import pickle
TT=pickle.load(open('/tmp/ovn.pkl','rb')); P=pickle.load(open('/tmp/ovn_p.pkl','rb')); x=fixed.load('jpxjpy'); T=TT['jpxjpy']; p=pos(T); f=lambda s:'%+.2f (t %+.1f)'%tuple(s)
def e(y,w): mu=y.sum()/w.sum(); q=(y-mu*w); q=q.groupby(q.index.to_period('M')).sum(); return '%+.2f (%.2f)'%(mu,(q**2).sum()**.5/w.sum())
c=np.where(D>='2024-11-05',930,900); pts={'in':px(x,c+5,TK),'15:10':px(x,c+10,TK),'Frankfurt 08:00':px(x,480,BE),'London 08:00':px(x,480,LN),'London 08:30':px(x,510,LN),'London 09:30':px(x,570,LN),'London 12:00':px(x,720,LN),'New York 09:30':px(x,570,NY)}
k=list(pts); base=pd.DataFrame(pts).reindex(T.index)
for a,b in zip(k,k[1:]): r=(1e4*np.log(base[b]/base[a])).dropna(); q=p.reindex(r.index); print('Tokyo',a,'->',b,'after fall',e((q*r)[q>0],q[q>0]),'after rise (buy)',e((pos(T,'rise').reindex(r.index)*r)[pos(T,'rise').reindex(r.index)>0],pos(T,'rise').reindex(r.index)[pos(T,'rise').reindex(r.index)>0]),'n',len(r))
su=pd.Series([t.tz_localize(LN).dst()!=pd.Timedelta(0) for t in T.index+pd.Timedelta(hours=12)],T.index)
for n,m in(('summer, 1 h',su),('winter, 2 h',~su)): print(n,'%+.2f (%.2f) n %d'%bp(TT,ms=['jpxjpy'],mask={'jpxjpy':m}))
for nm,z in(('without March 2020',~((T.index>='2020-03')&(T.index<'2020-04'))),('without 10 best days',~(p*T.ret).index.isin((p*T.ret).nlargest(10).index))): print(nm,'%+.2f (%.2f) n %d'%bp(TT,ms=['jpxjpy'],mask={'jpxjpy':pd.Series(z,T.index)}))
d=(p*T.ret); print('worst Tokyo holds',d.nsmallest(3).round(0).to_dict(),'best',d.nlargest(3).round(0).to_dict())
for tick in(5,10):
    T2=T.copy(); T2['cost']=1e4*tick/px(x,905,TK).reindex(T.index).ffill()+.3; print('Tokyo one tick of',tick,'+.3: mean cost %.1f'%T2.cost.mean(),'net',f(st(one(T2))),'2017 on, cost %.1f'%T2.cost['2017':].mean(),f(st(one(T2)['2017':])),'2021 on, cost %.1f'%T2.cost['2021':].mean(),f(st(one(T2)['2021':])))
print('Tokyo over long, over rise (gross)',f(st(one(T,'fall',0)-one(T,'long',0))),f(st(one(T,'fall',0)-one(T,'rise',0))))
G={s:group(TT,s,0) for s in('fall','long','rise')}; print('group gross',{s:f(st(v)) for s,v in G.items()},'fall-long',f(st(G['fall']-G['long'])),'fall-rise',f(st(G['fall']-G['rise'])))
print('break-even cost of the group, bp: fee that makes net 0 =',round(bp(TT)[0],2),bp(TT)[1].round(2))
print('Hong Kong buy after rise, net',f(st(one(TT['hkxhkd'],'rise'))),'to 2016',f(st(one(TT['hkxhkd'],'rise')[:'2016'])),'2017 on',f(st(one(TT['hkxhkd'],'rise')['2017':])))
b=group(TT); s=.02/(b.std()*252**.5); n={m:(pos(T)/T.sr*1e4*s/3/(1 if M[m][7]!='Europe' else 3.5)) for m,T in TT.items()}; print('size, share of account on days held, at a 2% swing',{m:round(v[v>0].mean(),3) for m,v in n.items()})
