import m2; from m2 import *
D['um']=load('um'); X={c:series('um',c) for c in('BTC','ETH')}
for c,x in X.items(): y=x[:'2022-12-31']; print(c,y.index[0].date(),len(y),'contracts',y.c.nunique(),'fixed %.1f floating %.1f'%(100*y.fix.mean(),36500*y.f.mean()),y.groupby(y.index.year).apply(lambda z:(round(100*z.fix.mean(),1),round(36500*z.f.mean(),1))).to_dict(),'daily sd of ratio %.2f%% worst day %.1f%%'%(100*(y.b-y.a).std(),100*(y.b-y.a).abs().max()))
for N,h in((None,None),(7,.04),(7,.08),(30,.04),(30,.08)):
    r=[run(x[:'2022-12-31'],N,h) for x in X.values()]; m=lambda k:pd.concat([a[k] for a in r],axis=1).fillna(0).mean(axis=1); print(N,h,'gross %+.2f (%.2f)'%st(m('gross')),'net %+.2f (%.2f)'%st(m('net')),'double %+.2f'%st(m('net2'))[0],'resting %+.2f'%st(m('rest'))[0],'time in %.2f'%m('pos').abs().mean(),'per coin',[round(st(a.net)[0],1) for a in r],'years',(100*m('net').groupby(lambda i:i.year).sum()).round(1).to_dict())
