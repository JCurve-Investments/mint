import sys,json; sys.path.insert(0,'research/hybrid/engine')
import numpy as np, hybrid as Hy, u3, sim, phase2
res={}
for a,nom in (('btc','HYBF'),('gold','REGIME')):
    Hy.run_asset(a); C=Hy.CTX[a]; D,S,W,R,hv=C['D'],C['S'],C['W'],C['res'],C['hvol']
    i0,i1=phase2.window(D)
    w0,_=Hy.positions(D,S[nom],hv,gate=np.zeros(len(D.days),bool))
    r0=sim.run(D,w0,'closed',band=0.1); m=sim.metrics(D,r0)
    b=u3.paired_boot((R[nom]['net']-r0['net'])[i0:i1]*365,20261221)
    b2=u3.paired_boot((r0['net']-R['QNT']['net'])[i0:i1]*365,20261221)
    res[a]=dict(gate_closed=m, nom_minus_closed=b, closed_minus_qnt=b2)
    print(a,'closed: cagr',m['cagr_pct'],'sh',m['sharpe'],'dd',m['maxdd_pct'],'| intelligence (nom-closed)',round(b['mean'],4),[round(c,4) for c in b['ci90']],'| sizing+brake (closed-QNT)',round(b2['mean'],4),[round(c,4) for c in b2['ci90']])
json.dump(res,open('research/hybrid/engine/out/diag_gate_closed.json','w'),indent=1,default=float)
