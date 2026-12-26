from c4 import *
u=U[U.kind=='same event'];t=go('same event').set_index('s')
def nm(s):
    for q in(s+'USDT','1000'+s.lstrip('k')+'USDT','1000000'+s.lstrip('k')+'USDT',s.lstrip('k')+'USDT'):
        if q in g.index: return q
r=[]
for s in t.index:
    x=path(nm(s),U.b0[s],stop=2.);r.append(np.nan if x is None else x.sum())
t['bin']=r;t['lead']=U.lead.reindex(t.index);R={}
for l,q in(('all',t),('Hyperliquid 3 or more days before',t[t.lead>=3]),('within 2 days',t[t.lead.abs()<=2]),('3 or more days after',t[t.lead<=-3])): R[l]=dict(n=len(q),hyper=100*q.net.mean(),hyper_se=cl(q)['se'],binance=100*q.bin.mean());print(l,R[l])
d2=run(EV,stop=2.)[0];L2=d2[d2.d0>='2023-06-01'];on=set(nm(s) for s in U.index);print('Binance events since June 2023, coin also on Hyperliquid',cl(L2[L2.s.isin(on)]),'\nnot there',cl(L2[~L2.s.isin(on)]))
for q in(L2[L2.s.isin(on)],L2[~L2.s.isin(on)]): R['binance '+str(len(q))]=cl(q)
json.dump(clean(R),open(OUT+'t5b_same.json','w'),indent=1,default=float)
