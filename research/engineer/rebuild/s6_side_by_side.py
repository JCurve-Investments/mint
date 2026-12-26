"""Run after the blind stage: the published program beside mine on the shock days."""
import sys; sys.path.insert(0,'/home/user/mint/research/round4/final/code'); sys.path.insert(0,'/home/user/mint/research/engineer/rebuild')
from types import SimpleNamespace as NS
import eng, cand, numpy as np, pandas as pd, ledger as L
M=eng.world(); I=cand.allin(M); W=L.world()
Bs=eng.v2(M,I['l']); mine=L.simulate(W,5)
st=pd.date_range('2020-01-15','2024-06-20',freq='33D'); rows=[]
for s in st:
    d=eng.DAYS.get_loc(s); Q=NS(**vars(M)); i=24*d+1
    Q.p=M.p.copy(); Q.p[i:]*=.5; Q.L=M.L.copy(); Q.H=M.H.copy(); Q.L[i:]*=.5; Q.H[i:]*=.5; Q.L[i-1]=min(Q.p[i-1],Q.p[i]); Q.H[i-1]=max(Q.p[i-1],Q.p[i])
    Q.g=M.g.copy(); Q.g[eng.DAYS[d]:]*=.85; Q.kd=M.kd.copy(); Q.kd[d]=-.5; I2=cand.allin(Q)
    R=eng.v2(Q,I2['l'],phi=.5,evK=1/3,ev=24*d+2)
    j=W['days'].get_loc(s)*24; P=W['P'].copy(); P[j+1:]*=.5; g=W['gold'].copy(); g[g.index>=s]*=.85
    S=L.simulate(W,5,P=P,gold=g,hit=j+1,cut_k=.5,fail=1,i1=j+48)
    a=R.iloc[[d,d+1,d+2]]; rows.append((s,100*(a.E.iloc[2]/a.E.iloc[0]*Bs.E.iloc[d]/Bs.E.iloc[d+2]-1),100*(S['E'][j+48]/S['E'][j]*mine['E'][j]/mine['E'][j+48]-1),R.closed.iloc[d+2]-R.closed.iloc[d]))
T=pd.DataFrame(rows,columns=['s','th','me','cl']); T['gap']=T.th-T.me; print(T.sort_values('gap').round(2).head(12)); print(T.mean(numeric_only=True))
s=T.sort_values('gap').s.iloc[0]; d=eng.DAYS.get_loc(s); 
s=pd.Timestamp('2020-11-07'); d=eng.DAYS.get_loc(s); Q=NS(**vars(M)); i=24*d+1
Q.p=M.p.copy(); Q.p[i:]*=.5; Q.L=M.L.copy(); Q.H=M.H.copy(); Q.L[i:]*=.5; Q.H[i:]*=.5
Q.g=M.g.copy(); Q.g[eng.DAYS[d]:]*=.85; Q.kd=M.kd.copy(); Q.kd[d]=-.5; I2=cand.allin(Q)
R=eng.v2(Q,I2['l'],phi=.5,evK=1/3,ev=24*d+2); print((R.iloc[[d,d+1,d+2]][['E','T','K','D','cx','ck','q','G','closed']]/R.E.iloc[d]).round(4).to_string())
j=W['days'].get_loc(s)*24; P=W['P'].copy(); P[j+1:]*=.5; g=W['gold'].copy(); g[g.index>=s]*=.85
S=L.simulate(W,5,P=P,gold=g,hit=j+1,cut_k=.5,fail=1,i1=j+48)
print(L.PLACES,'contract');
for t in (j,j+1,j+2,j+6,j+24,j+25,j+48): print(t-j,(S['pl'][t]/S['E'][j]).round(4),round(S['con'][t]/S['E'][j],4),round(S['E'][t]/S['E'][j],4), S['w'][t].round(3), W['P'][t].round(0))
print(I2['l'].wb[4*d:4*d+9], I['l'].wb[4*d:4*d+9])
