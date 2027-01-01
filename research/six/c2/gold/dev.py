from lib import *
for s in ('xauusd','xagusd'):
    w=world(s); print('==',s,w.n,w.d[0].date(),w.d[-1].date())
    for k,f in FORMS.items():
        r,t=f(w); led(k,'dev',s,r,t,0 if k=='D3' else w.cost)
