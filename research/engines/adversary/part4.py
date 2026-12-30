"""size held when the largest one-day fall came, and what that day cost"""
from run6 import *
for m in adv6.WORLDS+['real btc','real gold']:
    O=[]
    for h in range(40 if 'real' not in m else 1):
        W=adv6.make(m,h) if 'real' not in m else (real.btc() if 'btc' in m else real.gold()); k=PPD[W['asset']]; w,V=e1(W); S=W['S0']*k; o=one(W,w,V)[0]; d=day(np.diff(W['p'])/W['p'][:-1],k)
        for j in (W['S0']+np.argsort(d[W['S0']:])[:1 if 'real' not in m else 5]): O.append((100*d[j],w[j*k],100*o[j],w[S:].mean()))
    O=np.array(O); print(m,'worst day %.0f%%, size then %.2f, share of worlds with any size %.2f, day result %.1f%%, usual size %.2f'%(O[:,0].mean(),O[:,1].mean(),(O[:,1]>.05).mean(),O[:,2].mean(),O[:,3].mean()), '' if 'real' not in m else O.round(2).tolist())
