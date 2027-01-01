from p3 import *
import p3
p2=lambda a:P['P2'][a]; f=lambda n,o:run(n,o,150,15)
for n,w in(('2014-18',('2013-01-01','2018-12-31')),('2019-22',('2019-01-01','2022-06-18'))):
    for net in(False,True):
        p3.cal=pd.date_range(*w); f(f'{n} {"B" if net else "A"}',build(U,p1,net=net))
p3.cal=cal
for net in(False,True):
    t='B' if net else 'A'
    f('P2 '+t,build(U,p2,net=net)); f('16 coins '+t,build(U+AC,p1,net=net)); f('large 8 '+t,build(BIG,p1,net=net))
f('A after Bitcoin W',build(U,p1,extra=lambda a:dict(w=WB.shift(1)))); f('A after young coins',build(U,p1,extra=lambda a:dict(w=young(a).shift(1))))
f('B after young coins',build(U,p1,net=True,extra=lambda a:dict(w=young(a).shift(1))))
for h in(1,3,10,20): f(f'A horizon {h}',build(U,p1,h=h))
f('A two-year border',build(U,lambda a:z2(a,'SplyAct2yr'))); f('A half-year border',build(U,lambda a:z2(a,'SplyAct180d')))
f("other coins' next 5 days on Bitcoin's W",build(U,lambda a:WB)); f("the same less Bitcoin",build(U,lambda a:WB,net=True))
LP2=LP; f('BRIDGE Bitcoin with P1',build(['btc'],p1))
avg=pd.concat([P['P1'][a].reindex(pd.date_range('2012','2022-06-23')) for a in U],axis=1).mean(axis=1)
f("Bitcoin on other coins' average P1",build(['btc'],lambda a:avg)); f("... after Bitcoin's own W",build(['btc'],lambda a:avg,extra=lambda a:dict(w=WB.shift(1))))
