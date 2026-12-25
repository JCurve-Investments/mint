from port import *
from strict import prep,book
for k in sys.argv[1]:
    for dep in map(float,sys.argv[2].split(',')):
        r=prep(k,dep);cp,op,bp,brp=paths(r);ref=(r.ref/r.e-1).values;c=cost(r,k)
        for n,kw in(('half',{}),('full',dict(frac=1.))):
            J,px=exit_rule(cp,op,brp,ref,**kw);y=np.asarray(px-c);ex=r.ts.values+J*60000
            for w in(.001,.005,.01):
                z=book(r,ex,w,key='nears');x=ser(r.ts[z],w*y[z]);q=st(x);h=[st(x,a,b)['pts'] for a,b in(('2018','2020-12-31'),('2021','2022-12-31'),('2023','2025-06-30'))];show(f'{k} {dep} {n} {100*w:.1f}% fills {z.sum()} net {100*y[z].mean():.2f} win {(y[z]>0).mean():.2f} low {100*np.nanmin(cp[z],1).mean():.1f} parts '+'/'.join(f'{v:.1f}' for v in h),q)
