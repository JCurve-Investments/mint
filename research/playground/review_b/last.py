import sys; sys.path.insert(0,'/home/user/mint/research/playground'); sys.argv=['x','1']; from mix import *; import run as run_
calendar(RD); run_.DT=len(RD); M=NS(**vars(REAL)); M.fund=np.full_like(M.fund,.03); x=dict(mult=1.,late=0,bad=None,ev={},hurt=None); C={k:one2(M,x,'6',o,{}) for k,o in J.items()}; r={k:v[0] for k,v in C.items()}
print('levels',{k:v.shape for k,v in r.items()})
for a0 in('2020-01-01','2015-10-01'):
    on=(RD>=pd.Timestamp(a0))&(RD<=pd.Timestamp('2025-06-26')); a,b,z,f=(y[on] for y in(r['6'],r['F1'],r['nob'],M.ir)); s,wh,q,pa,pf=rivals(a,b,z,f); ix=eng.cb(on.sum(),300,seed=3); e=np.std([cagr(b[i])-cagr(rivals(a[i],b[i],z[i],f[i])[3]) for i in ix])
    print(a0,'F1',round(cagr(b),2),round(float(fall(b)),2),'| whole smaller',round(cagr(wh),2),round(float(fall(wh)),2),'| Bitcoin smaller',round(q,2),round(cagr(pa),2),round(float(fall(pa)),2),'| gain',round(cagr(b)-cagr(pa),2),'err',round(e,2),'| at same fall',round(cagr(b)-cagr(pf),2))
    p=M.p[::24]; m=p[1:]/p[:-1]-1; i0=np.flatnonzero(on)[0]; E=[k for k in winners(C['6'][1],p) if k[0]>=i0]; g=50*C['F1'][1]*m; B=np.array([k[2] for k in E]); O=np.array([g[k[0]:k[1]].sum() for k in E]); t=np.argsort(-B)[:max(len(B)//10,1)]; G=np.random.default_rng(1); bs=[]
    for _ in range(2000): i=G.integers(0,len(B),len(B)); bb,oo=B[i],O[i]; j=np.argsort(-bb)[:max(len(bb)//10,1)]; bs.append(100*oo[j].sum()/bb[j].sum())
    print('  great winners',len(t),'kept each',(100*O[t]/B[t]).round(0),'pooled',round(100*O[t].sum()/B[t].sum(),1),'90% range',np.quantile(bs,[.05,.95]).round(0),'| all winners',round(100*O[B>0].sum()/B[B>0].sum()),'losers',round(100*O[B<0].sum()/B[B<0].sum()),'net',round(100*O.sum()/B.sum()))
