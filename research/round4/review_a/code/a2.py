"""Claim 1: costs and trading band; theory; PF2 in the simulator; frontier of floors for five portfolios"""
from sim import *; import sys
PP=pools(); O={}; what=sys.argv[1]
def line(nm,o,ks,C):
    f=summ(o); g={k:match(f,ks,C,k) for k in('f95','fmid','f99','avgfall','size')}; z={k:(f['mid']-m[1]['mid'] if m else None) for k,m in g.items()}; z2={k:(f['p5']-m[1]['p5'] if m else None) for k,m in g.items()}
    print(f"{nm:34s} mid {f['mid']:5.1f} p5 {f['p5']:5.1f} mean {f['meanW']:5.1f} fall {f['fmid']:4.1f}/{f['f95']:4.1f}/{f['f99']:4.1f} size {f['size']:.2f} cost {f['cost']:.2f} | gain at same "+' '.join(f"{k} {v:+.2f}" if v is not None else k+' -' for k,v in z.items()),flush=True); return dict(f=f,gain=z,gain_p5=z2,k={k:(m[0] if m else None) for k,m in g.items()})
if what=='cost':
    S=Sim('MINT',2000,PP=PP); ks,C=S.curve(); C0=[S.go(0,k,cm=0.) for k in ks]
    O['no cost at all']=line('no cost',S.go(1,.1,5.5,cm=0.),ks,C0)
    for ev,b in((1,.02),(4,.02),(4,.05),(4,.1),(28,.02),(28,.05),(120,.02)): O[f'check every {ev/4} days, band {b}']=line(f'every {ev/4:g} d band {b}',S.go(1,.1,5.5,every=ev,band=b),ks,C)
    O['half cost (pair left alone)']=line('half cost',S.go(1,.1,5.5,cm=.5,every=4),ks,[S.go(0,k,cm=.5) for k in ks])
    G=Sim('GROWTH',2000,PP=PP); ks,C=G.curve()
    O['PF2 on GROWTH (2 x (8% - fall)/8%, 180-day high)']=line('PF2 on GROWTH',G.go(2,.08,every=4),ks,C); O['PF2 no cost']=line('PF2 no cost',G.go(2,.08,every=4,cm=0.),ks,[G.go(0,k,cm=0.) for k in ks]); O['same floor 8%, m=Kelly, on GROWTH']=line(f'floor 8% m={G.kelly:.1f} GROWTH',G.go(1,.08,G.kelly,every=4),ks,C); O['floor 8% m 25']=line('floor 8% m=25 GROWTH',G.go(1,.08,25.,every=4),ks,C)
if what=='theory':
    # Brownian, constant volatility, own Kelly m; closed form growth over T-bills = L*theta^2/2 for ever, + finite-time term
    rng=np.random.default_rng(3); n=14600; 
    for nm,mu in(('14%',.119),('12%',.101)):
        sig=.147; th=mu/sig; m=mu/sig**2; P=1500; r=None; out={}
        def mc(rule,x):
            W=np.ones(P); H=W.copy(); mx=np.zeros(P); g=np.random.default_rng(4); r=.026/1460
            for i in range(n):
                z=g.standard_normal(P)*sig/1460**.5+mu/1460; k=x if rule=='c' else np.minimum(1,m*(W-(1-x)*H)/W); W=W*(1+r+k*z); H=np.maximum(H,W); mx=np.maximum(mx,1-W/H)
            return 100*(np.median(W)**.1-1),100*np.quantile(mx,.95),100*np.median(mx)
        ks=np.array([.1,.15,.2,.25,.3,.35,.4,.5,.6,.8]); C=np.array([mc('c',k) for k in ks])
        for L in(.05,.1,.15,.2):
            a=mc('f',L); cf=100*L*th*th/2; b=np.interp(a[1],C[:,1],C[:,0]); c=np.interp(a[2],C[:,2],C[:,0]); print(nm,'theta',round(th,2),'m',round(m,1),'L',L,'floor',np.round(a,2),'eternal excess growth',round(cf,2),'const same bad',round(b,2),'same middle',round(c,2),'gain',round(a[0]-b,2),round(a[0]-c,2),flush=True); O[f'{nm} L{L}']=dict(floor=a,eternal=cf,gain_bad=a[0]-b,gain_mid=a[0]-c)
if what=='front':
    for sc,kw in(('plan 14, clean',dict()),('plan 12, halving day, trend dies 3%',dict(mu=12,sd=4.7,pj=.01,death=.03))):
        O[sc]={}
        for port in('MINT','MINT+200','GROWTH','CORE','FULL+CRASH'):
            S=Sim(port,1200,PP=PP,**kw); ks,C=S.curve(); o={}; print('==',sc,port,'kelly',round(S.kelly,1)); o['const']={str(k):summ(c) for k,c in zip(ks,C)}
            for L in(.05,.075,.10,.15):
                for mm in(.5,1.,2.): o[f'{L},{mm}']=line(f'{L} x{mm}',S.go(1,L,S.kelly*mm,every=4),ks,C)
            O[sc][port]=o
json.dump(O,open(OUT+f'a2_{what}.json','w'),indent=0,default=float)
