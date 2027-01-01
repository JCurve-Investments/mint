import m2; from m2 import *
D['um']=load('um'); D['cm']=load('cm'); CO='ADA BCH BNB DOT LINK LTC XRP SOL'.split()
U={c:series('um',c) for c in('BTC','ETH')}; C={c:series('cm',c) for c in CO}; B={c:series('cm',c) for c in('BTC','ETH')}
import pickle; pickle.dump((U,C,B),open('/tmp/payers/m2.pkl','wb'))
def rep(nm,X,a=None,b=None):
    print('==',nm); xs={c:x[a:b] for c,x in X.items()}; z=pd.concat(xs.values()); print('  fixed/floating by year',{y:(round(100*g.fix.median(),1),round(36500*g.f.mean(),1)) for y,g in z.groupby(z.index.year)},'worst day of the gap %.1f%%'%(100*(z.b-z.a).abs().max()))
    for form in('M2a pay fixed','M2b'):
        r=[]
        for x in xs.values():
            if len(x)<60: continue
            if form=='M2b': q=run(x,7,.08)
            else: y=x.copy(); y['A']=-y.A; q=run(y)
            r.append(q)
        m=lambda k:pd.concat([q[k] for q in r],axis=1).mean(axis=1).fillna(0); print('  ',form,'gross %+.2f (%.2f)'%st(m('gross')),'NET %+.2f (%.2f)'%st(m('net')),'double %+.2f'%st(m('net2'))[0],'resting %+.2f (%.2f)'%st(m('rest')),'in %.2f'%m('pos').abs().mean(),'each',[round(st(q.net)[0],1) for q in r],'years',(100*m('net').groupby(lambda i:i.year).sum()).round(1).to_dict(),'fall %.1f'%(100*(m('net').cumsum().cummax()-m('net').cumsum()).max()))
rep('BTC ETH dollar contracts, exam 2023 on',U,'2023-01-01'); rep('eight coins fresh, all years',C); rep('eight coins 2023 on',C,'2023-01-01'); rep('BTC ETH coin contracts, all years (side)',B); rep('BTC ETH coin contracts 2023 on (side)',B,'2023-01-01')
