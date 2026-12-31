from y import *; import y as Y0
# links and swings imposed on gold; redrawn records
def alt(rho,k=1.):
    a=rho-np.corrcoef(xb,xg)[0,1]; return k*(a*xg.std()/xb.std()*(xb-xb.mean())+(1-a*a)**.5*(xg-xg.mean()))+k*xg.mean()
for rho in(0,.1,.2,.3,.5):
    for gold in(.06,.045):
        w=W(xg=alt(rho),gold=gold); c,d=w.match(.5,.5); c,e=w.match(.23,.41); print('link',rho,'gold',gold,'fused',round(d['lose'],1),'split',round(e['lose'],1),'gain',round(e['lose']-d['lose'],1),'fall',round(d['fall'],1),round(e['fall'],1))
for gold in (.05,.04,.03):
    w=W(gold=gold); c,d=w.match(.5,.5); c,e=w.match(.23,.41); print('gold',gold,round(d['lose'],1),round(e['lose'],1),'fall',round(d['fall'],1),round(e['fall'],1))
rng=np.random.default_rng(3); G=[]
for j in range(40):
    ix=[]
    while len(ix)<L: s=rng.integers(L); ix+=[(s+q)%L for q in range(rng.geometric(1/91))]
    ix=np.array(ix[:L]); w=W(xb=xb[ix],xg=xg[ix],ib=ib[ix],ig=ig[ix],n=5000,seed=j*9999); _,d=w.match(.5,.5); _,e=w.match(.23,.41); G.append((e['lose']-d['lose'],d['lose'],w.run(.5,.5)['lose'],w.run(.5,.5)['fall']))
G=np.array(G); print('redrawn: split gain, fused chance at 10, full chance, full fall: mean',G.mean(0).round(1),'sd',G.std(0).round(1),'10-90',np.quantile(G,[.1,.9],0).round(1).tolist())
