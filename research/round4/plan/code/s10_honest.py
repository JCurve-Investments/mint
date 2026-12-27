import sys; part=sys.argv[1]; sys.argv=['x','0']; from s7_assume import *; import s7_assume as S7
def both(t,n=6,**kw):
    """joint case: the swing itself is uncertain by 12% (redrawn records), trend dies at 3% a year, a -50% day at 1% a year"""
    rng=np.random.default_rng(4); Z=[go(B=1000,chunk=500,seed=100+i,vol=float(np.exp(.12*z)),dead=.03,crash=(.01,.139),**kw) for i,z in enumerate(np.linspace(-1.4,1.4,n))]; line(t,{k:np.concatenate([z[k] for z in Z]) for k in NL})
if part=='1':
    line('published reading, 14 (4.6)',go(B=6000)); line('own middle 12 (4.7), nothing else',go(mid=12,sd=4.7,B=6000)); line('low case 8 (4.7)',go(mid=8,sd=4.7)); line('high case 15 (4.7)',go(mid=15,sd=4.7))
    both('own middle 12 (4.7) with all doubts, closes',mid=12,sd=4.7); both('the same, inside the day',mid=12,sd=4.7,intraday=True)
    pd.DataFrame(ROW).round(2).to_csv(OUT+'honest.csv',index=False)
else:   # frontier after tracing: blocks wrap, 14 (or 12) also for the 200-day form, crash orders' own low counts
    O=[]; pub=pd.read_csv(REP+'refine/final/out/frontier_final.csv').set_index('target_fall')
    for mid,sd in((14.,4.6),(12.,4.7)):
        rng=np.random.default_rng(3); B=1500; b=beliefs(rng,B,mid,sd); X=X0; late=rng.random(B)<.5; a=(rng.integers(0,10**9,(B,23))[...,None]+np.arange(91)).reshape(B,-1)[:,:2008]; ix=np.where(late[:,None],I+a%(N-I),a%N); f=np.float32; tr=np.empty((B,2008),f)
        for t in(0,1):
            j=np.flatnonzero(late==t); w=np.r_[np.zeros(I),np.full(N-I,1/(N-I))] if t else np.full(N,1/N); e=X['l']-X['tb']; mu=(w*e).sum(); s2=((w*e*e).sum()-mu**2)*365; want=(np.log1p(np.maximum(b['m'][j],-50)/100)+s2/2)/365-(w*X['tb']).sum(); tr[j]=e[ix[j]]-(mu-want)[:,None]*(X['rl']/(w*X['rl']).sum())[ix[j]]+b['cheap'][j][:,None]/36500
        cr=((X['crash'][ix]+b['crash'][:,None]/36500)*10).astype(f); re=(X['res'][ix]+b['res'][:,None]/36500).astype(f); tb=X['tb'][ix].astype(f); G=[]
        for r in(0,.2,.4):
            for c in(0,.04,.08,.1):
                for i in range(0,101,2):
                    t=i/100
                    if .9*t+c+r>1.0001: continue
                    e=np.cumsum(np.log1p(t*tr+c*cr+r*re+tb),1); u=np.maximum(np.maximum.accumulate(e,1),0); A_=100*np.expm1(e[:,-1]*365/2008); D=100*-np.expm1(-(u-e).max(1)); G.append((t,c,r,np.median(A_),np.quantile(A_,.05),np.quantile(A_,.95),np.median(D),*[100*(D<=z).mean() for z in(1,2,3,5,7.5,10)]))
        G=pd.DataFrame(G,columns=['trend','crash','reserve','ret','lo','hi','fall5','u1','u2','u3','u5','u7.5','u10'])
        for z in(1,2,3,5,7.5,10): g=G[(G.fall5<=z)&(23*G.crash<=z)]; x=g.loc[g.ret.idxmax()]; h=g[g.reserve==0]; y=h.loc[h.ret.idxmax()]; k=G[(G[f'u{z}']>=80)&(23*G.crash<=z)]; q_=k.loc[k.ret.idxmax()]; O.append(dict(middle=mid,target=z,trend=x.trend,crash=x.crash,reserve=x.reserve,ret=x.ret,lo=x.lo,hi=x.hi,under=x[f'u{z}'],no_reserve=y.ret,careful=q_.ret,published=pub.loc[z].planned_return,pub_trend=pub.loc[z].trend,pub_no_reserve=pub.loc[z].without_reserve_return,pub_careful=pub.loc[z].careful_return))
    O=pd.DataFrame(O).round(2); print(O.to_string()); O.to_csv(OUT+'frontier_traced.csv',index=False)
