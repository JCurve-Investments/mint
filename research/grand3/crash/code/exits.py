from port import *
for k in sys.argv[1]:
    r=L(k);cp,op,bp,brp=paths(r);ref=(r.ref/r.e-1).values;c=cost(r,k);print(k,'check registered exit',np.abs(op[np.arange(len(r)),r.j0]-r.raw).mean(),len(r))
    H1,H2=(r.m<'2023'),(r.m>='2023')
    for n,kw in [('half 4h',{}),('70%',dict(frac=.7)),('full',dict(frac=1.)),('time 4h',dict(mode='time')),('time 2h',dict(mode='time',H=120)),('time 1h',dict(mode='time',H=60)),('time 15',dict(mode='time',H=15)),('calm 10%',dict(mode='calm')),('calm 25%',dict(mode='calm',bout=.25)),('calm 10% hold 60',dict(mode='calm',h0=60)),('half&calm',dict(mode='both')),('30%',dict(frac=.3))]:
        J,px=exit_rule(cp,op,brp,ref,**kw);x=px-c;s=ser(r.ts,r.w*x);q=st(s);b=[f'{100*x[h].mean():.2f}' for h in(H1,H2)];show(f'{k} {n} hold {J.mean():.0f} net {100*x.mean():.2f} {b}',q)
