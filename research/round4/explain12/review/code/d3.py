"""step list: given order, taken out of the final case, alone on the record, Shapley"""
from itertools import permutations; import numpy as np
VB,VG,REST,V=13.2,5.0,1.45,14.5; ret=lambda b,g:100*np.expm1((REST+b*VB+g*VG-V*V/200)/100)
C,ce=.39,.28; v0=ce**2+.25**2; j=lambda m0,v0,x,v:m0+v0/(v0+v)*(x-m0)
def f(s,off=.27,tau=.25,r=1.66,g=.58):
    v0=ce**2+tau**2; r=r-off*('D' in s); rv=.38**2*(2 if 'H' in s else 1); b=j(C,v0,r,rv) if 'J' in s else r; gv=.19**2*(2 if 'Y' in s else 1); G=j(.13,.05,g,gv) if 'G' in s else g; return ret(b,G)
A='DJHGY'; N=dict(D='selection .27',J='join coins',H='btc half weight',G='join gold funds',Y='gold half weight'); full=set(A); base=f(full); print('start %.2f end %.2f'%(f(set()),base)); s=set(); sh={a:0 for a in A}; P=[p for p in permutations(A) if p.index('J')<p.index('H') and p.index('G')<p.index('Y')]
for p in P:
    s=set()
    for a in p: x=f(s); s=s|{a}; sh[a]+=(f(s)-x)/len(P)
s=set()
for a in A:
    x=f(s); s=s|{a}; print(f"{N[a]:18s} in order {f(s)-x:+.2f} | from final case {base-f(full-({a} if a not in 'JG' else {a,'H' if a=='J' else 'Y'})):+.2f} | alone on the record {f({a})-f(set()):+.2f} | order-free {sh[a]:+.2f}")
for n,k in(('selection .10',dict(off=.10)),('selection .14 (cannot exceed: whole lead over average look-back)',dict(off=.14)),('tau .35',dict(tau=.35))): print(n,'from final %.2f'%f(full,**k),'| without half weight %.2f'%f(full-{'H','Y'},**k))
print('bills 3.0 instead of 1.8 on idle money: +%.2f'%(1.12*.5*(3.0-1.82)))
