from lib import *
M0=real(); rows=[]
for s in range(6):
    M=copy.copy(M0); f=lambda a:np.r_[a[s:],np.full(s,M0.p[-1])]
    M.p,M.H,M.L=f(M0.p),f(M0.H),f(M0.L); I=targets(M,XR,'E1',{}); b=ex(M,I)
    for n,k in {'band .02 centre':dict(band=.02),'band .02 edge':dict(band=.02,edge=1.),'band .05 centre':dict(band=.05),'band .05 edge':dict(band=.05,edge=1.),'band .10 centre':dict(band=.10),'late 1 h':dict(dl=1),'late 6 h':dict(dl=6),'late 12 h':dict(dl=12),'late 24 h':dict(dl=24),'slice 3 h':dict(ns=3),'slice 6 h':dict(ns=6),'confirm 1 day':dict(wb=conf(I.wb,4)),'confirm 12 h':dict(wb=conf(I.wb,2))}.items():
        t=ex(M,I,**k); rows+=[judge(t[0],b[0],M.ir,n,a,t[2],b[2])|dict(shift=s,base=cagr(b[0][won(a)])) for a in WINS]
d=pd.DataFrame(rows); d.to_csv('out_hours.csv',index=False,float_format='%.3f'); g=d.groupby(['name','start'],sort=False); print(g[['eq','eqfall','saved','timing','err']].mean().join(g['eq'].agg(['min','max'])).round(2).to_string()); print(d.groupby(['shift','start']).base.first().unstack().round(2))
