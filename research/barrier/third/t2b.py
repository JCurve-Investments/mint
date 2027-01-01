"""Break-even of the joint disaster; F4 (gold half dropped); other engine forms."""
from joint import *
g=np.random.default_rng(77); EV=np.argwhere(g.random((N,D),dtype=np.float32)<1/3650); O=[]
def cmp(E,F,Eb,ratio,lab,X=None,hitm=.10):
    """Eb: fused baseline; E: what stands beside shares"""
    def put(A,l): A=A.copy(); A[EV[:,0],EV[:,1]]-=l; return A
    if X is not None: same=E is Eb; Eb=put(Eb,hitm); E=Eb if same else put(E,hitm); F=put(F,X*.10)
    tg=med(T/365+.52*Eb); b=meas(T/365+.52*Eb); s=ratio*.52
    for _ in range(3): m=solve(E,F,s,tg); s=ratio*m
    x=meas(T/365+m*E+s*F); d=dict(case=lab,X=X,mint=round(m,3),shares=round(s,3),ret=round(b['ret'],1),base_fall=round(b['fall'],1),fall=round(float(x['fall']),1),fall_chg=round(float(100*(x['fall']/b['fall']-1)),1),fall20_chg=round(float(100*(x['fall20']/b['fall20']-1)),1),base_lose=round(b['lose'],1),lose_chg=round(float(x['lose']-b['lose']),2)); O.append(d); print(d,flush=True)
S=share(); M10=MINT(.10); M14=MINT(.14); which=sys.argv[1]
if which=='be':
    for M,Sm,w in((M10,.657,'10%'),(M14,.85,'14%')):
        for R in((.26,.3,.4) if w=='10%' else (.4,)):
            E,F=join(M,S,R); 
            for X in(0,.5,1,2,3,4): cmp(E,F,E,size(Sm,R),f'{w} plan, reward before disaster {R}',X)
else:
    for M,Sm,w in((M14,.85,'14%'),(M10,.657,'10%')):
        both=dict(zip(('14%','10%'),(.14,.10)))[w]; Mb=MINT(both,(1.,0.)); Eb,F=join(M,S,.26)
        E,_=join(Mb,S,.26)
        for r in(.05,.25,.5,1.): cmp(E,F,Eb,r,f'{w} F4 Bitcoin half + F1, s/m {r}')
        for f in('F2','F3'):
            S2=share(f); E2,F2=join(M,S2,.26); q=.107/S2['sw']
            cmp(E2,F2,E2,size(Sm,.26)*q,f'{w} {f} reward .26'); E3,F3=join(M,S2,.4); cmp(E3,F3,E3,size(Sm,.4)*q,f'{w} {f} reward .4')
pd.DataFrame(O).to_csv(HERE+f'out_t2b_{which}.csv',index=False)
