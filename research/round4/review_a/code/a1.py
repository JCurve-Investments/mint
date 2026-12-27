"""Claim 1, first numbers: 10% floor, m 5.5, on MINT, against constant sizes; attacks one at a time"""
from sim import *; import sys
PP=pools(); O={}
cases={'base, 14 (4.6)':{},'base, 12 (4.7)':dict(mu=12,sd=4.7),'halving day 1% a year':dict(pj=.01),'dies 5% a year to zero':dict(death=.05),'dies 5% a year to -5 a year':dict(death=.05,dead=-5),'income zero from start':dict(mu=2.68,sd=.001),'income -5 from start':dict(mu=-2.4,sd=.001),'income 20 certain':dict(mu=20,sd=.001),
'7-day blocks':dict(LBd=7),'independent 6h steps':dict(LBd=.25),'T-bills 0':dict(T=0.),'T-bills 4.3':dict(T=4.3),'costs x3':dict(cm=3.),'honest: 12, halving, dies 3%':dict(mu=12,sd=4.7,pj=.01,death=.03)}
for nm,k in cases.items():
    S=Sim('MINT',2000,PP=PP,**k); ks,C=S.curve(); r={}
    for lab,par in(('floor10',(1,.10,5.5)),('floor10 daily',(1,.10,5.5))):
        o=S.go(*par,every=1 if lab=='floor10' else 4); f=summ(o); r[lab]=f
        for key in('f95','fmid','f99','avgfall','size','mid'):
            m=match(f,ks,C,key)
            if m: i=int(np.argmin(abs(ks-m[0]))); r[lab+' vs same '+key]=dict(k=m[0],gain_mid=f['mid']-m[1]['mid'],gain_p5=f['p5']-m[1]['p5'],gain_mean=f['meanW']-m[1]['meanW'],fall_gain=m[1]['f95']-f['f95'],rival_mid=m[1]['mid'],rival_f95=m[1]['f95'],rival_fmid=m[1]['fmid'],poorer=100*float((o[:,0]<S.go(0,m[0])[:,0]).mean()))
    r['full']=summ(C[-1]); r['kelly']=S.kelly; O[nm]=r; f=r['floor10']; g=lambda q:r.get('floor10 vs same '+q,{}).get('gain_mid',np.nan)
    print(f"{nm:30s} K{S.kelly:5.1f} full {r['full']['mid']:.1f}/{r['full']['fmid']:.0f}/{r['full']['f95']:.0f} | floor {f['mid']:.1f} ({f['p5']:.1f}..{f['p95']:.1f}) mean {f['meanW']:.1f} fall {f['fmid']:.1f}/{f['f95']:.1f}/{f['f99']:.1f} in {f['in95']:.1f} size {f['size']:.2f} stuck {f['stuck']:.0f} cost {f['cost']:.2f} | same f95 {g('f95'):+.2f} fmid {g('fmid'):+.2f} f99 {g('f99'):+.2f} avgfall {g('avgfall'):+.2f} size {g('size'):+.2f} | p5 {r['floor10 vs same f95']['gain_p5']:+.2f} poorer {r['floor10 vs same f95']['poorer']:.0f}% k {r['floor10 vs same f95']['k']:.2f}",flush=True)
json.dump(O,open(OUT+'a1_floor.json','w'),indent=0,default=float)
