"""Switch-off check: past figures against plan, v2 and fulltrend; ledger behaviour; future prices."""
from eng import *; O={}
for fu in(.03,'real'):
    M=world(fu); m,l,e=inputs(M),inputs(M,True),inputs(M,True,True)
    def sh(nm,x): 
        r=ret(x) if hasattr(x,'E') else x; O[f'{nm} | {fu}']=[cagr(r[A:Z]),fall(r[A:Z]),cagr(r[LG:Z]),fall(r[LG:Z])]; q=x[A:Z] if hasattr(x,'E') else None; print(f'{nm:34s} {fu}',np.round(O[f'{nm} | {fu}'],2),'' if q is None else dict(minT=round(100*(q['T']/q.E).min(),1),minK=round(100*(q.K/q.E).min(),1),closed=q.closed.iloc[-1],moves=round((q.moves.iloc[-1]-q.moves.iloc[0])/5.5,1),intr=round(lowf(x),2)))
    def lowf(x): r=ret(x)[A:Z].values; return lowfall(r,np.minimum(x['low'].shift(-1)[A:Z].values-1,0))
    sh('1 original MINT',record(M,m)[0]); sh('2 refined MINT',v2(M,m,crash=0)); sh('2 as written (.168)',v2(M,m,crash=0,lo=.168)); sh('4 GROWTH',v2(M,l,k=.9)); sh('5 full trend+crash',v2(M,l)); sh('5b .30 coins',v2(M,l,S=.30)); sh('5 no crash',v2(M,l,crash=0)); sh('5 no 200',v2(M,m)); sh('6 EVENT',v2(M,e)); sh('6 EVENT no crash',v2(M,e,crash=0)); sh('8',v2(M,l,S=.30,pot=.05,sh=.0025)); sh('8 at .375',v2(M,l,pot=.05,sh=.0025))
    c=fundtrend(M,l); core=.6*c.r+.2*M.res+.1*M.kd; sh('3 CORE',pd.Series(core+.1*M.ir,DAYS)); sh('3b CORE ins',pd.Series(core+.1*M.cat,DAYS))
M=world(); m=inputs(M); Q=NS(**vars(M)); Q.p=M.p.copy(); Q.p[24*2500:]*=1.6; b=inputs(Q,True,True); a=inputs(M,True,True); assert np.array_equal(a.wb[:9999],b.wb[:9999]); O['later prices move earlier sizes']=False; save('s0_check',O)
F=rd(REP+'round4/fulltrend/out/daily.csv'); C=rd(REP+'refine/final/out/candidates_daily.csv'); l=inputs(M,True); c=fundtrend(M,l); core=.6*c.r+.2*M.res+.1*M.kd
for n,x,y in(('full trend + crash, fulltrend team',ret(v2(M,l)),F.iloc[:,0]),('refined MINT, fulltrend team',ret(v2(M,m,crash=0)),F.iloc[:,4]),('original MINT, refine/final',record(M,m)[0],C.iloc[:,0]),('refined GROWTH, refine/final',ret(v2(M,l,k=.9)),C['Refined GROWTH']),('refined CORE with insurance, refine/final',pd.Series(core+.1*M.cat,DAYS),C['Refined CORE']),('refined CORE without, refine/final',pd.Series(core+.1*M.ir,DAYS),C['Refined CORE, no insurance fund'])): x,y=x[A:Z],y[A:Z]; O['link '+n]=[float(np.corrcoef(x,y)[0,1]),cagr(x)-cagr(y),fall(x)-fall(y)]; print(n,np.round(O['link '+n],4))
I0=NS(**vars(M)); I0.ir=M.ir*0; I0.fund=M.fund*0; R=v2(I0,m,crash=0,mult=0.); x=(M.p[24::24]/M.p[:-1:24]-1); print('no costs, no rates: growth',cagr(ret(R)[A:Z]))
save('s0_check',O)
