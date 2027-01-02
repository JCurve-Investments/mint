"""same question split: target may only fall / only rise; and markets by how far their normal swing moved"""
from d5a import *
D=dev(); R={}; cnt={}
for y0 in(1,3):
    for m,M in D.items():
        M=prep(M); a,T,n0=targets(M,y0); n=len(M['p'])
        if n<n0+M['ppy']*1.5: continue
        M['s0']=n0; vy=np.fmax(M['v']*M['ppy']**.5,1e-4); w=lambda t:np.minimum(t/vy,1.); M['u']=np.nan_to_num(M['u']*M['tg']/a); M['cs']=np.nan_to_num(M['cs']*M['tg']/a); y=years(M)
        for f in 'BG':
            H0=hold(M,f,w(a))
            for k in('expanding','last 3y'):
                t=T[k]
                for lab,z in(('down',np.fmin(t,a)),('up',np.fmax(t,a))): R.setdefault((y0,k+' '+lab,f),[]).append((M['kind'],y,compare(M,hold(M,f,w(z)),H0)))
for (q,k,f),r in R.items():
    g=pool(r,'n',FAM); iv=pool(r,'n',FAM,'iv'); print(f"start {q}y {k:16s} {f} net {g[0]:+.3f} ({g[1]:.3f}) inv.var {iv[0]:+.3f} ({iv[1]:.3f}) | "+' '.join(f"{z} {x[0]:+.3f}({x[1]:.3f})" for z,x in g[2].items())+' fall '+' '.join(f"{np.mean([x[2]['fall'][0]/x[2]['fall'][1] for x in r if x[0]==z and x[2] and x[2]['fall'][1]>0]):.3f}" for z in FAM))
