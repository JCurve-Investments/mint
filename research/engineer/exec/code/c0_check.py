from led import *
O={}
for fu in(.03,'real'):
    M=world(fu); I=allin(M); P=past(M,I,only=list('123456'))
    for n in '123456':
        x=go(M,I,n); gap=np.abs(x.r.values-P[n].r.values).max(); O[f'{n} {fu}']=dict(gap=float(gap)); assert gap<1e-9,(n,gap)
        if n in '2456':
            un=x.audit; O[f'{n} {fu}']|=dict(unexplained=float(un),jobs=float(x.jm[:,3].max()),cover=float(x.cov)); print(n,fu,gap,un,x.jm[:,3].max(),round(cagr(x.r[A:Z]),2),round(fall(x.r[A:Z]),2),x.cov,x.closed); assert un<1e-9
        else: print(n,fu,gap,round(cagr(x.r[A:Z]),2),round(fall(x.r[A:Z]),2))
json.dump(O,open(OUTX+'c0_check.json','w'),indent=1)
