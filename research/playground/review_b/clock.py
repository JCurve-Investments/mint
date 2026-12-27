"""Claim 1 with own markets: legs up/down, net zero, Student noise of 3.3% a day at 6-hour steps; Bitcoin half + T-bills 2.4%; 1092 days, 420 warm up."""
from v import *
WU,N=420,1092; TB=.024/365
def lens(g,m,kind,fac=None):
    if kind=='regular': return max(g.uniform(.65,1.35)*m,1)
    if kind=='exact': return m
    if kind=='irregular': return max(np.exp(g.uniform(np.log(m/4.7),np.log(m*3.4))),1)
    if kind=='own clock': return max(fac*m*g.uniform(.65,1.35),1)      # each market has its own steady cycle, drawn from the irregular spread
def market(g,up,dn,kind,size='root',amp=1.,vol=.033,mean_scale=None):
    n=(WU+N)*4+1; X=np.zeros(n-1); t=0.; q=g.random()<.5; fac=np.exp(g.uniform(np.log(1/4.7),np.log(3.4)))
    z=g.standard_t(4,n-1)*(.5)**.5*vol/2
    while t<n-1:
        m=up if q else dn; d=lens(g,m,kind,fac); a=int(t); e=min(int(round(t+4*d)),n-1); e=max(e,a+1); y=.035*d**.5 if size=='root' else .15; y*=amp*g.uniform(.75,1.25)*(1 if q else -1)
        k=e-a; full=max(int(round(4*d)),1); X[a:e]=z[a:e]-z[a:e].mean()+y/full; t=e; q=not q
    X[4*WU:]-=X[4*WU:].mean(); return 20000*np.exp(np.r_[0,np.cumsum(X)])
def run(ps,**k):
    c=k.pop('cost',1.); fu=k.pop('fund',.03); a=[]
    for p in ps: W,V=four(p,**k); a.append(TB+btc_excess(p,W,V,fu,c)[WU:])
    return np.array(a)
def rep(r): c=cagr(r); return f'{c.mean():6.1f} ({c.std()/len(c)**.5:.1f}) / {np.median(fall(r)):4.1f}'
if __name__=='__main__':
    B=60; mk=lambda *a,**k:[market(np.random.default_rng([77,h,int(a[0])]),*a,**k) for h in range(B)]
    print('A. return (error) / fall by cycle; root-of-length sizes'); 
    for up,dn in((5,4),(9,7),(13,9),(18,13),(25,18),(35,26),(50,37),(70,52),(140,104)): print(f'{up}+{dn}',*[k+' '+rep(run(mk(up,dn,k))) for k in('exact','regular','irregular','own clock')],sep=' | ',flush=True)
    print('B. fixed 15% legs'); 
    for up,dn in((9,7),(18,13),(35,26),(70,52)): print(f'{up}+{dn}',*[k+' '+rep(run(mk(up,dn,k,size='fixed'))) for k in('regular','irregular','own clock')],sep=' | ',flush=True)
    print('C. 18+13, amplitude')
    for amp in(0.,.5,1.,1.5): print(amp,*[k+' '+rep(run(mk(18,13,k,amp=amp))) for k in('regular','irregular','own clock')],sep=' | ',flush=True)
    print('D. look-back moved, 18+13 regular / irregular')
    for lb in(5,10,15,20,30,45,60,90): print(lb,rep(run(mk(18,13,'regular'),look=lb)),'|',rep(run(mk(18,13,'irregular'),look=lb)),flush=True)
