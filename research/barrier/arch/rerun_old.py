"""six/learner form P and six/c2/learn repair R on the mended Yahoo panel. Their code is read, not edited; old numbers reproduced first."""
import sys; sys.dont_write_bytecode=True; B='/home/user/mint/research/'; sys.path[:0]=[B+'six/learner']
import shares as SH; from shares import *; import re
SRC=open(B+'six/learner/shares.py').read(); i=SRC.index('def yahoo'); YS=SRC[i:SRC.index("if __name__")]
n={}; src=open('b2why.py').read(); a=src.index('RT={'); exec(src[a:src.index('def fix(')],globals())
DROP=('DX-Y.NYB',)
def charge(m,ix,ir,dt):
    """what is taken off the price change: nothing for futures, interest gap for pairs, T-bills for the rest"""
    if m.endswith('=F'): return 0*ir
    if m.endswith('=X'): ra,rb=[rate(RT[CU[z]]).reindex(ix,method='ffill') for z in(m[:3],m[3:6])]; return -(ra-rb).fillna(0).values*dt/365
    return ir
def fee(m): return .2 if m[:5] in('ZT=F','ZF=F') else .4 if m.endswith('=X') or m[:2] in('ZN','ZB') and m.endswith('=F') or m in('6A=F','6B=F','6C=F','6E=F','6J=F','6M=F','6N=F','6S=F') else 1.
def bad(m): return m in DROP or (m.endswith('=X') and (m[:3] not in CU or m[3:6] not in CU))
t=YS.replace('def yahoo','def yahoo2').replace("-1,0]-ir;","-1,0]-charge(m,s.index,ir,dt);").replace("-.0005*np.abs","-.0005*fee(m)*np.abs").replace("        if len(s)<1512: continue","        if len(s)<1512 or bad(m): continue"); assert t.count('charge(m')==1 and t.count('fee(m)')==1 and t.count('bad(m)')==1; exec(t,globals())
Y,K=SH.yahoo(); Y2,K2=yahoo2(); print('markets',len(Y),len(Y2),'dropped',sorted(set(Y)-set(Y2)))
MS=open(B+'six/learner/markets.py').read().split("if __name__")[0]; MS=re.sub(r"B,G,C,Y,K=pickle.load\(.*?\)\); ","",MS); exec(MS,globals())
par={m:i%2 for i,m in enumerate(sorted(Y))}; T=pd.Timestamp; W=T('2010'),T('2025-07-01')
for lab,Q in(('OLD',Y),('MENDED',Y2),('OLD without the dropped',{m:Y[m] for m in Y2})):
    O=play(Q,['A','P'])
    for nm,f in(('all',lambda m:True),('not shares',lambda m:K[m]!='share')): show(score(O,lambda m:par[m]==1 and f(m),*W,252,'Y'),f'{lab} {nm}',1)
FS=open(B+'six/c2/learn/final.py').read(); FS=FS[FS.index('def R('):FS.index("if __name__")]; hs=open(B+'six/c2/learn/h2.py').read(); exec(hs[hs.index('def er('):hs.index('TBL=')],globals()); exec(FS,globals())
rs=open(B+'six/c2/learn/r.py').read(); exec(rs[rs.index('def years'):rs.index('def minuteyears')],globals())
for lab,Q in(('OLD',Y),('MENDED',Y2),('OLD without the dropped',{m:Y[m] for m in Y2})):
    D={m:(x.F-x.C).replace([np.inf,-np.inf],np.nan).dropna() for m,x in Q.items() if K[m]!='share'}; R('2010','2025',list(D),D,lab+' K .314')
    k=own(years(D,252),1980,2009,lab+' to 2009')[('all own past',0)][0]; R('2010','2025',list(D),D,f'{lab} K relearnt {k:.3f}',K=k)
