"""after the exam, explains only: why does R gain on the books of other markets?"""
import sys; sys.argv=['final.py','none']; from final import *; import collections
YA=pickle.load(open('/tmp/six_learner.pkl','rb')); K_=YA[4]; D={m:(x.F-x.C).replace([np.inf,-np.inf],np.nan).dropna() for m,x in YA[3].items() if K_[m]!='share'}; Hd={m:2*(x.H-x.C) for m,x in YA[3].items() if K_[m]!='share'}
print(collections.Counter(K_[m] for m in D)); G={}; GH={}
for s in ALL: r,_,ir,ix,Q=goldset(s,'oracle'); G[s]=pd.Series(r-ir,ix).loc['2009-10':]; p=Q[0]; GH[s]=pd.Series(p[1:]/p[:-1]-1,ix).loc['2009-10':]
def go(D,names,a,b,lab,src=None,K=.314,static=False,cap=True):
    mk=lambda X: pd.DataFrame({m:X[m].groupby(X[m].index.year).mean()/X[m].groupby(X[m].index.year).std()*252**.5 for m in names})
    Z=mk(src or D); past=Z.expanding().mean().shift(1).where(Z.notna().cumsum().shift(1)>=3); 
    if static: past=past*0+past.loc[int(a):int(a)].values
    W=((.35+K*(past-.35))/.35).clip(.5,1.5).fillna(1.); E=pd.DataFrame({m:D[m]/D[m].std() for m in names}).loc[a:b]; w=pd.DataFrame(W.reindex(E.index.year).values,E.index,E.columns); on=E.notna(); w=w.where(on,0); E0=E.fillna(0).sum(axis=1)/on.sum(axis=1).clip(lower=1); E1=(E.fillna(0)*w).sum(axis=1)/w.sum(axis=1).clip(lower=1e-9); x=(E1*E0.std()/E1.std()-E0)*.10/(E0.std()*252**.5); e=er(x.values,E.index,'M',252); print(f'{lab:60s} {a}: {len(names)} markets, gain {e[0]:+.2f} ({e[1]:.2f}), ratio {E0.mean()/E0.std()*252**.5:.2f} -> {E1.mean()/E1.std()*252**.5:.2f}'); return W
for a,b in(('1990','2009'),('2010','2025')):
    go(D,list(D),a,b,'Yahoo others, as frozen')
    for k in sorted(set(K_[m] for m in D)):
        n=[m for m in D if K_[m]==k]
        if len(n)>4: go(D,n,a,b,'  only '+str(k))
    go(D,list(D),a,b,'  trust from past of plain HOLDING, not of the trend',Hd); go(D,list(D),a,b,'  weights set at the start and never learnt again',static=True)
nt=[s for s in ALL if s!='usdtry']; fx='eurusd gbpusd usdjpy usdchf usdcad audusd nzdusd usdsek usdnok usdsgd'.split(); EM='usdmxn usdzar usdpln usdhuf usdtry'.split(); ot=[s for s in ALL if s not in fx+EM]
for n,l in((ALL,'minute markets, as frozen'),(nt,'  without the Turkish lira'),([s for s in ALL if s not in EM],'  without the five high-interest currencies'),(ot,'  only metals, oil, indexes'),(fx,'  only ten large currencies')): go(G,n,'2017','2025-03-21',l)
go(G,nt,'2017','2025-03-21','  no lira, trust from past of HOLDING',GH); go(G,ALL,'2017','2025-03-21','  weights of 2017 held still',static=True)
Z=pd.DataFrame({m:G[m].groupby(G[m].index.year).mean()/G[m].groupby(G[m].index.year).std()*252**.5 for m in ALL}); print('mean yearly ratio of the gold rule by market 2010-16, 2017-24:',{m:(round(Z[m].loc[2010:2016].mean(),2),round(Z[m].loc[2017:2024].mean(),2)) for m in('usdtry','usdmxn','usdzar','xauusd','nsxusd')})
# own long-run mean taken off: does health CHANGE in a lasting way?
def change(Zy,lab):
    c=[]
    Zy=Zy.sub(Zy.mean(axis=1),axis=0)
    for L in range(1,9): q=(Zy*Zy.shift(L)).mean(axis=1).dropna(); c.append((q.mean(),q.std()/len(q)**.5))
    q=pd.Series({L+1:v[0] for L,v in enumerate(c)}); near=(Zy*Zy.shift(1)+Zy*Zy.shift(2)).mean(axis=1)/2; far=sum((Zy*Zy.shift(L)).mean(axis=1) for L in(6,7,8,9,10))/5; d=(near-far).dropna(); print(lab,'products by years apart',q.round(3).to_dict(),f'| near less far (the part that changes) {d.mean():+.3f} ({d.std()/len(d)**.5*2**.5:.3f})')
zy=pd.read_pickle('/tmp/c2learn/zy.pkl'); nf=[m for m in zy if K_[m]!='share']; sh=[m for m in zy if K_[m]=='share']; change(zy.loc[1986:2024,nf],'Yahoo others'); change(zy.loc[1986:2024,sh],'Yahoo shares')
# MINT itself: R moves money between the halves
B_=YA[0]; Gd=YA[1]; e=pd.concat([(B_.F-B_.C).rename('b'),(Gd.F-Gd.C).rename('g')],axis=1).loc['2015-10':]; yz=pd.DataFrame({'b':(B_.F-B_.C).groupby(B_.index.year).agg(lambda x:x.mean()/x.std()*365**.5),'g':(Gd.F-Gd.C).groupby(Gd.index.year).agg(lambda x:x.mean()/x.std()*252**.5)}); pa=yz.expanding().mean().shift(1).where(yz.notna().cumsum().shift(1)>=3); W=((.35+.314*(pa-.35))/.35).clip(.5,1.5).fillna(1.)
for a in('2018','2022'):
    E=e.loc[a:].fillna(0); w=pd.DataFrame(W.reindex(E.index.year).values,E.index,E.columns); w=w.div(w.sum(axis=1),axis=0); x0=E.mean(axis=1); x1=(E*w).sum(axis=1); x=x1*x0.std()/x1.std()-x0; z=er(x.values,E.index,'M',365); print('MINT, R between the halves from',a,f'gain {z[0]:+.2f} ({z[1]:.2f})','Bitcoin share by year',w.b.groupby(w.index.year).mean().round(2).to_dict())
